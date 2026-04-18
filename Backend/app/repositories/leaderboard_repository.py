import uuid
from decimal import Decimal

from sqlalchemy import desc, func, literal, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.actor import ActorCoinBalance
from app.models.coin import Coin, LiquidityPool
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
        """Returns list of (user, portfolio_value_usdc) tuples.
        Converts all non-USDC coin balances to USD using current pool reserve prices.
        """
        usdc_id_subq = (
            select(Coin.id)
            .where(func.upper(Coin.symbol) == "USDC")
            .scalar_subquery()
        )

        # Coins that are coin_a in a pool where coin_b is USDC: price = reserve_b / reserve_a
        price_from_a = select(
            LiquidityPool.coin_a_id.label("coin_id"),
            (LiquidityPool.reserve_b / LiquidityPool.reserve_a).label("usdc_price"),
        ).where(
            LiquidityPool.coin_b_id == usdc_id_subq,
            LiquidityPool.reserve_a > 0,
        )

        # Coins that are coin_b in a pool where coin_a is USDC: price = reserve_a / reserve_b
        price_from_b = select(
            LiquidityPool.coin_b_id.label("coin_id"),
            (LiquidityPool.reserve_a / LiquidityPool.reserve_b).label("usdc_price"),
        ).where(
            LiquidityPool.coin_a_id == usdc_id_subq,
            LiquidityPool.reserve_b > 0,
        )

        # USDC itself always has price 1
        price_usdc = select(
            Coin.id.label("coin_id"),
            literal(Decimal("1")).label("usdc_price"),
        ).where(Coin.id == usdc_id_subq)

        coin_prices = union_all(price_from_a, price_from_b, price_usdc).subquery()

        # Sum all coin balances converted to USD per actor
        portfolio_subq = (
            select(
                ActorCoinBalance.actor_id,
                func.sum(ActorCoinBalance.amount * coin_prices.c.usdc_price).label("portfolio_value"),
            )
            .join(coin_prices, ActorCoinBalance.coin_id == coin_prices.c.coin_id)
            .group_by(ActorCoinBalance.actor_id)
            .subquery()
        )

        result = await self.db.execute(
            select(User, func.coalesce(portfolio_subq.c.portfolio_value, Decimal("0")).label("portfolio_value"))
            .outerjoin(portfolio_subq, User.actor_id == portfolio_subq.c.actor_id)
            .where(User.is_active == True)  # noqa: E712
            .order_by(desc("portfolio_value"))
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())

    async def get_all_user_portfolio_values(self) -> dict[uuid.UUID, Decimal]:
        """Returns a dict of user_id → portfolio_value_usdc for all active users."""
        usdc_id_subq = (
            select(Coin.id)
            .where(func.upper(Coin.symbol) == "USDC")
            .scalar_subquery()
        )

        price_from_a = select(
            LiquidityPool.coin_a_id.label("coin_id"),
            (LiquidityPool.reserve_b / LiquidityPool.reserve_a).label("usdc_price"),
        ).where(
            LiquidityPool.coin_b_id == usdc_id_subq,
            LiquidityPool.reserve_a > 0,
        )

        price_from_b = select(
            LiquidityPool.coin_b_id.label("coin_id"),
            (LiquidityPool.reserve_a / LiquidityPool.reserve_b).label("usdc_price"),
        ).where(
            LiquidityPool.coin_a_id == usdc_id_subq,
            LiquidityPool.reserve_b > 0,
        )

        price_usdc = select(
            Coin.id.label("coin_id"),
            literal(Decimal("1")).label("usdc_price"),
        ).where(Coin.id == usdc_id_subq)

        coin_prices = union_all(price_from_a, price_from_b, price_usdc).subquery()

        portfolio_subq = (
            select(
                ActorCoinBalance.actor_id,
                func.sum(ActorCoinBalance.amount * coin_prices.c.usdc_price).label("portfolio_value"),
            )
            .join(coin_prices, ActorCoinBalance.coin_id == coin_prices.c.coin_id)
            .group_by(ActorCoinBalance.actor_id)
            .subquery()
        )

        result = await self.db.execute(
            select(User.id, func.coalesce(portfolio_subq.c.portfolio_value, Decimal("0")).label("portfolio_value"))
            .outerjoin(portfolio_subq, User.actor_id == portfolio_subq.c.actor_id)
            .where(User.is_active == True)  # noqa: E712
        )
        return {row.id: Decimal(str(row.portfolio_value)) for row in result.all()}
