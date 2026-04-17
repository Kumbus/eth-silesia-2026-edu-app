import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy import text

from app.api.router import api_router
from app.config import settings
from app.core.limiter import limiter
from app.core.middleware import ProcessTimeMiddleware, RequestIDMiddleware, SecurityHeadersMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # noqa: ARG001
    from app.database import engine
    from app.models import Base  # noqa: F401 — side-effect registers all models
    from app.seed import seed_if_empty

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
    logger.info("Database schema ready")

    # Seed reference and dev data if the database is empty
    await seed_if_empty()

    yield

    await engine.dispose()
    logger.info("Database connection pool closed")


def create_app() -> FastAPI:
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

    # ── Routers ──────────────────────────────────────────────────────────
    app.include_router(api_router, prefix="/api")

    return app


app = create_app()
