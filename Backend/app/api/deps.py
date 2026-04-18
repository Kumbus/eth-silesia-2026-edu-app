import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import User
from app.repositories.badge_repository import BadgeRepository
from app.repositories.leaderboard_repository import LeaderboardRepository
from app.repositories.market_repository import (
    ActorRepository,
    CoinRepository,
    ExchangeRepository,
    LiquidityPoolRepository,
)
from app.repositories.agent_repository import EventRepository
from app.repositories.oauth_account_repository import OAuthAccountRepository
from app.repositories.scenario_repository import ScenarioRepository
from app.repositories.season_repository import SeasonRepository
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.badge_service import BadgeService
from app.services.leaderboard_service import LeaderboardService
from app.services.market_service import MarketService
from app.services.oauth_service import OAuthService
from app.services.scenario_service import ScenarioService
from app.services.season_service import SeasonService
from app.services.user_service import UserService

# auto_error=False lets us return 401 (not 403) when the header is absent
_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    if not credentials:
        raise UnauthorizedError("Authentication required")

    try:
        payload = decode_access_token(credentials.credentials)
        if payload.get("type") != "access":
            raise UnauthorizedError("Invalid token type")
        raw_sub: str | None = payload.get("sub")
        if not raw_sub:
            raise UnauthorizedError("Malformed token")
        user_id = uuid.UUID(raw_sub)
    except (JWTError, ValueError) as exc:
        raise UnauthorizedError("Invalid or expired token") from exc

    user = await UserRepository(db).get_by_id(user_id)
    if not user or not user.is_active:
        raise UnauthorizedError("User not found or inactive")
    return user


async def get_current_superuser(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_superuser:
        raise ForbiddenError()
    return current_user


# ── Typed dependency aliases ──────────────────────────────────────────────────

DBDep = Annotated[AsyncSession, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]
SuperuserDep = Annotated[User, Depends(get_current_superuser)]


def _get_user_service(db: DBDep) -> UserService:
    return UserService(UserRepository(db))


def _get_auth_service(db: DBDep) -> AuthService:
    return AuthService(UserRepository(db), TokenRepository(db))


def _get_oauth_service(db: DBDep) -> OAuthService:
    return OAuthService(
        user_repo=UserRepository(db),
        oauth_account_repo=OAuthAccountRepository(db),
        auth_service=AuthService(UserRepository(db), TokenRepository(db)),
    )


UserServiceDep = Annotated[UserService, Depends(_get_user_service)]
AuthServiceDep = Annotated[AuthService, Depends(_get_auth_service)]
OAuthServiceDep = Annotated[OAuthService, Depends(_get_oauth_service)]


# ── New domain service factories ──────────────────────────────────────────────

def _get_scenario_service(db: DBDep) -> ScenarioService:
    return ScenarioService(
        scenario_repo=ScenarioRepository(db),
        badge_repo=BadgeRepository(db),
        market_service=_get_market_service(db),
        badge_service=_get_badge_service(db),
    )


def _get_badge_service(db: DBDep) -> BadgeService:
    return BadgeService(BadgeRepository(db))


def _get_market_service(db: DBDep) -> MarketService:
    return MarketService(
        coin_repo=CoinRepository(db),
        pool_repo=LiquidityPoolRepository(db),
        actor_repo=ActorRepository(db),
        exchange_repo=ExchangeRepository(db),
        badge_repo=BadgeRepository(db),
        user_repo=UserRepository(db),
        badge_service=_get_badge_service(db),
    )


def _get_leaderboard_service(db: DBDep) -> LeaderboardService:
    return LeaderboardService(LeaderboardRepository(db))


def _get_season_service(db: DBDep) -> SeasonService:
    return SeasonService(
        season_repo=SeasonRepository(db),
        leaderboard_repo=LeaderboardRepository(db),
        badge_repo=BadgeRepository(db),
    )


ScenarioServiceDep = Annotated[ScenarioService, Depends(_get_scenario_service)]
BadgeServiceDep = Annotated[BadgeService, Depends(_get_badge_service)]
MarketServiceDep = Annotated[MarketService, Depends(_get_market_service)]
LeaderboardServiceDep = Annotated[LeaderboardService, Depends(_get_leaderboard_service)]
SeasonServiceDep = Annotated[SeasonService, Depends(_get_season_service)]


def _get_event_repository(db: DBDep) -> EventRepository:
    return EventRepository(db)


EventRepositoryDep = Annotated[EventRepository, Depends(_get_event_repository)]
