from decimal import Decimal

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.actor import ActorCoinBalance
from app.models.coin import Coin
from app.models.user import User


class LeaderboardRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_xp_ranking(self, offset: int = 0, limit: int = 20) -> list[User]:
        result = await self.db.execute(
            select(User)
            .where(User.is_active == True)  # noqa: E712
            .order_by(desc(User.xp))
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_trading_ranking(self, offset: int = 0, limit: int = 20) -> list[tuple]:
        """Returns list of (user, portfolio_value_usdc) tuples."""
        usdc_subq = (
            select(Coin.id)
            .where(func.upper(Coin.symbol) == "USDC")
            .scalar_subquery()
        )

        # Sum USDC balances per actor (approximation — does not convert non-USDC coins)
        balance_subq = (
            select(
                ActorCoinBalance.actor_id,
                func.coalesce(func.sum(ActorCoinBalance.amount), Decimal("0")).label("total"),
            )
            .where(ActorCoinBalance.coin_id == usdc_subq)
            .group_by(ActorCoinBalance.actor_id)
            .subquery()
        )

        result = await self.db.execute(
            select(User, func.coalesce(balance_subq.c.total, Decimal("0")).label("portfolio_value"))
            .outerjoin(balance_subq, User.actor_id == balance_subq.c.actor_id)
            .where(User.is_active == True)  # noqa: E712
            .order_by(desc("portfolio_value"))
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())
