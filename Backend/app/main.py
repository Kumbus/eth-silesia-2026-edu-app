import asyncio
import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy import text

from app.api.router import api_router
from app.config import settings
from app.core.limiter import limiter
from app.core.middleware import (
    ProcessTimeMiddleware,
    RequestIDMiddleware,
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:  # noqa: ARG001
    from app.database import AsyncSessionLocal, engine
    from app.models import Base  # noqa: F401 — side-effect registers all models
    from app.seed import seed_if_empty
    from app.services.agent_loop_service import create_agent_loop_service
    from app.services.schema_migrations import ensure_agent_loop_schema, ensure_login_streak_schema
    from app.repositories.badge_repository import BadgeRepository
    from app.repositories.leaderboard_repository import LeaderboardRepository
    from app.repositories.season_repository import SeasonRepository
    from app.services.season_service import SeasonService

    # Wait for PostgreSQL to be ready
    for attempt in range(1, 11):
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            logger.info("Database connection established")
            break
        except Exception as exc:
            if attempt == 10:
                raise RuntimeError("Database unavailable after 10 attempts") from exc
            logger.warning("Database not ready (attempt %d/10): %s", attempt, exc)
            await asyncio.sleep(3)

    # Create all tables (idempotent — safe on every restart)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await ensure_agent_loop_schema(conn)
        await ensure_login_streak_schema(conn)
    logger.info("Database schema ready")

    # Seed reference and dev data if the database is empty
    await seed_if_empty()

    background_task: asyncio.Task[None] | None = None
    if settings.AGENT_LOOP_ENABLED:
        async def agent_loop_worker() -> None:
            while True:
                try:
                    async with AsyncSessionLocal() as session:
                        service = create_agent_loop_service(session)
                        result = await service.run_round()
                        await session.commit()
                        logger.info(
                            "Agent loop round completed for event %s with %d actions",
                            result.event.id,
                            len(result.agent_actions),
                        )
                except asyncio.CancelledError:
                    raise
                except Exception:
                    logger.exception("Background agent loop round failed")

                await asyncio.sleep(settings.AGENT_LOOP_INTERVAL_SECONDS)

        background_task = asyncio.create_task(agent_loop_worker())
        logger.info(
            "Background agent loop started with interval %.1f seconds",
            settings.AGENT_LOOP_INTERVAL_SECONDS,
        )

    async def season_worker() -> None:
        while True:
            try:
                async with AsyncSessionLocal() as session:
                    service = SeasonService(
                        season_repo=SeasonRepository(session),
                        leaderboard_repo=LeaderboardRepository(session),
                        badge_repo=BadgeRepository(session),
                    )
                    await service.ensure_current_season()
                    await session.commit()
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Season worker failed")
            await asyncio.sleep(settings.SEASON_WORKER_INTERVAL_SECONDS)

    season_task = asyncio.create_task(season_worker())
    logger.info("Season worker started (interval %.1f seconds)", settings.SEASON_WORKER_INTERVAL_SECONDS)

    yield

    if background_task is not None:
        background_task.cancel()
        try:
            await background_task
        except asyncio.CancelledError:
            logger.info("Background agent loop stopped")

    season_task.cancel()
    try:
        await season_task
    except asyncio.CancelledError:
        logger.info("Season worker stopped")

    await engine.dispose()
    logger.info("Database connection pool closed")


def create_app() -> FastAPI:
    # ── Production safety checks ─────────────────────────────────────────
    if settings.ENVIRONMENT != "development":
        for origin in settings.ALLOWED_ORIGINS:
            if not origin.startswith("https://"):
                logger.warning("Non-HTTPS origin in production: %s", origin)
        if not settings.FRONTEND_URL.startswith("https://"):
            logger.warning("FRONTEND_URL should use HTTPS in production: %s", settings.FRONTEND_URL)

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        swagger_ui_parameters={"persistAuthorization": True},
        lifespan=lifespan,
    )

    # ── State ────────────────────────────────────────────────────────────
    app.state.limiter = limiter

    # ── Middleware (last added = first executed) ──────────────────────────
    app.add_middleware(ProcessTimeMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(SlowAPIMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID", "X-Process-Time"],
    )

    # ── Exception handlers ───────────────────────────────────────────────
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request, exc):
        from fastapi.responses import JSONResponse
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    # ── Routers ──────────────────────────────────────────────────────────
    app.include_router(api_router, prefix="/api")

    return app


app = create_app()
