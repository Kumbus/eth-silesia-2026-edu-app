from fastapi import APIRouter, Request

from app.api.deps import BadgeServiceDep, CurrentUserDep, MarketServiceDep, UserServiceDep
from app.config import settings
from app.core.limiter import limiter
from app.schemas.badge import UserBadgeOut
from app.schemas.market import BalanceItem, BalanceTotalOut
from app.schemas.user import UserPrivate, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserPrivate)
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_me(request: Request, current_user: CurrentUserDep) -> UserPrivate:
    return current_user  # type: ignore[return-value]


@router.patch("/me", response_model=UserPrivate)
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def update_me(
    request: Request,
    data: UserUpdate,
    current_user: CurrentUserDep,
    user_service: UserServiceDep,
) -> UserPrivate:
    return await user_service.update(current_user, data)  # type: ignore[return-value]


@router.delete("/me", status_code=204)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def deactivate_me(
    request: Request,
    current_user: CurrentUserDep,
    user_service: UserServiceDep,
) -> None:
    await user_service.deactivate(current_user)


@router.get("/me/badges", response_model=list[UserBadgeOut], summary="Get authenticated user's earned badges")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_my_badges(
    request: Request,
    current_user: CurrentUserDep,
    badge_service: BadgeServiceDep,
) -> list[UserBadgeOut]:
    user_badges = await badge_service.get_user_badges(current_user.id)
    return [
        UserBadgeOut(
            id=ub.badge.id,
            badge_key=ub.badge.badge_key,
            name=ub.badge.name,
            content=ub.badge.content,
            xp=ub.badge.xp,
            icon_url=ub.badge.icon_url,
            earned_at=ub.earned_at,
        )
        for ub in user_badges
    ]


@router.get("/me/balance", response_model=list[BalanceItem], summary="Get authenticated user's coin balances with USD value")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_my_balance(
    request: Request,
    current_user: CurrentUserDep,
    market_service: MarketServiceDep,
) -> list[BalanceItem]:
    return await market_service.get_user_balance(current_user)


@router.get("/me/balance/usd-total", response_model=BalanceTotalOut, summary="Get total portfolio value in USD")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_my_balance_usd_total(
    request: Request,
    current_user: CurrentUserDep,
    market_service: MarketServiceDep,
) -> BalanceTotalOut:
    total = await market_service.get_user_balance_usd_total(current_user)
    return BalanceTotalOut(total_usd=total)
