from fastapi import APIRouter, Query

from app.api.deps import CurrentUserDep, LeaderboardServiceDep
from app.schemas.leaderboard import TradingRankItem, XPRankItem

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("/xp", response_model=list[XPRankItem], summary="Users ranked by XP")
async def xp_ranking(
    current_user: CurrentUserDep,
    service: LeaderboardServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[XPRankItem]:
    return await service.get_xp_ranking(page, page_size)


@router.get("/trading", response_model=list[TradingRankItem], summary="Users ranked by portfolio value (USDC)")
async def trading_ranking(
    current_user: CurrentUserDep,
    service: LeaderboardServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[TradingRankItem]:
    return await service.get_trading_ranking(page, page_size)
