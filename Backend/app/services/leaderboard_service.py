from decimal import Decimal

from app.repositories.leaderboard_repository import LeaderboardRepository
from app.schemas.leaderboard import TradingRankItem, XPRankItem


class LeaderboardService:
    def __init__(self, repo: LeaderboardRepository) -> None:
        self._repo = repo

    async def get_xp_ranking(self, page: int, page_size: int) -> list[XPRankItem]:
        offset = (page - 1) * page_size
        users = await self._repo.get_xp_ranking(offset=offset, limit=page_size)
        return [
            XPRankItem(
                rank=offset + i + 1,
                user_id=user.id,
                full_name=user.full_name,
                avatar_url=user.avatar_url,
                xp=user.xp,
                level=user.level,
            )
            for i, user in enumerate(users)
        ]

    async def get_trading_ranking(self, page: int, page_size: int) -> list[TradingRankItem]:
        offset = (page - 1) * page_size
        rows = await self._repo.get_trading_ranking(offset=offset, limit=page_size)
        return [
            TradingRankItem(
                rank=offset + i + 1,
                user_id=row.User.id,
                full_name=row.User.full_name,
                avatar_url=row.User.avatar_url,
                portfolio_value_usdc=Decimal(str(row.portfolio_value)),
            )
            for i, row in enumerate(rows)
        ]
