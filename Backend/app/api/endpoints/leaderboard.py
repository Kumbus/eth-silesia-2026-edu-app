from fastapi import APIRouter, Query, Request

from app.api.deps import CurrentUserDep, LeaderboardServiceDep
from app.config import settings
from app.core.limiter import limiter
from app.schemas.leaderboard import TradingRankItem, XPRankItem

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("/xp", response_model=list[XPRankItem], summary="Users ranked by XP")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def xp_ranking(
    request: Request,
    current_user: CurrentUserDep,
    service: LeaderboardServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[XPRankItem]:
    return await service.get_xp_ranking(page, page_size)


@router.get("/trading", response_model=list[TradingRankItem], summary="Users ranked by portfolio value (USDC)")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def trading_ranking(
    request: Request,
    current_user: CurrentUserDep,
    service: LeaderboardServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[TradingRankItem]:
    return await service.get_trading_ranking(page, page_size)
