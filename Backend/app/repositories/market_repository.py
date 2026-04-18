import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.actor import Actor, ActorCoinBalance, Exchange
from app.models.coin import Coin, LiquidityPool
from app.repositories.base import BaseRepository


class CoinRepository(BaseRepository[Coin]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Coin, db)

    async def get_all(self) -> list[Coin]:
        result = await self.db.execute(select(Coin).order_by(Coin.symbol))
        return list(result.scalars().all())

    async def get_by_symbol(self, symbol: str) -> Coin | None:
        result = await self.db.execute(
            select(Coin).where(Coin.symbol == symbol.upper())
        )
        return result.scalar_one_or_none()


class LiquidityPoolRepository(BaseRepository[LiquidityPool]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(LiquidityPool, db)

    async def get_all_with_coins(self) -> list[LiquidityPool]:
        result = await self.db.execute(
            select(LiquidityPool)
            .options(
                selectinload(LiquidityPool.coin_a),
                selectinload(LiquidityPool.coin_b),
            )
        )
        return list(result.scalars().all())

    async def get_pool_for_pair(
        self, coin_a_id: uuid.UUID, coin_b_id: uuid.UUID
    ) -> LiquidityPool | None:
        result = await self.db.execute(
            select(LiquidityPool).where(
                (
                    (LiquidityPool.coin_a_id == coin_a_id) & (LiquidityPool.coin_b_id == coin_b_id)
                ) | (
                    (LiquidityPool.coin_a_id == coin_b_id) & (LiquidityPool.coin_b_id == coin_a_id)
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_by_ids_for_update(
        self,
        pool_ids: list[uuid.UUID],
    ) -> list[LiquidityPool]:
        if not pool_ids:
            return []

        result = await self.db.execute(
            select(LiquidityPool)
            .where(LiquidityPool.id.in_(pool_ids))
            .options(
                selectinload(LiquidityPool.coin_a),
                selectinload(LiquidityPool.coin_b),
            )
            .order_by(LiquidityPool.id)
            .with_for_update()
        )
        return list(result.scalars().all())


class ActorRepository(BaseRepository[Actor]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Actor, db)

    async def create_for_user(self) -> Actor:
        actor = Actor(actor_type="user")
        return await self.create(actor)

    async def get_balance(self, actor_id: uuid.UUID, coin_id: uuid.UUID) -> ActorCoinBalance | None:
        result = await self.db.execute(
            select(ActorCoinBalance).where(
                ActorCoinBalance.actor_id == actor_id,
                ActorCoinBalance.coin_id == coin_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_all_balances(self, actor_id: uuid.UUID) -> list[ActorCoinBalance]:
        result = await self.db.execute(
            select(ActorCoinBalance)
            .where(ActorCoinBalance.actor_id == actor_id)
            .options(selectinload(ActorCoinBalance.coin))
        )
        return list(result.scalars().all())

    async def get_balances_for_update_many(
        self,
        keys: list[tuple[uuid.UUID, uuid.UUID]],
    ) -> list[ActorCoinBalance]:
        if not keys:
            return []

        unique_keys = sorted(set(keys), key=lambda item: (str(item[0]), str(item[1])))
        await self.db.execute(
            insert(ActorCoinBalance)
            .values(
                [
                    {
                        "actor_id": actor_id,
                        "coin_id": coin_id,
                        "amount": Decimal("0"),
                    }
                    for actor_id, coin_id in unique_keys
                ]
            )
            .on_conflict_do_nothing(
                index_elements=[ActorCoinBalance.actor_id, ActorCoinBalance.coin_id]
            )
        )

        result = await self.db.execute(
            select(ActorCoinBalance)
            .where(
                tuple_(ActorCoinBalance.actor_id, ActorCoinBalance.coin_id).in_(unique_keys)
            )
            .order_by(ActorCoinBalance.actor_id, ActorCoinBalance.coin_id)
            .with_for_update()
        )
        return list(result.scalars().all())

    async def upsert_balance(
        self, actor_id: uuid.UUID, coin_id: uuid.UUID, amount: Decimal
    ) -> ActorCoinBalance:
        balance = await self.get_balance(actor_id, coin_id)
        if balance:
            balance.amount = amount
        else:
            balance = ActorCoinBalance(actor_id=actor_id, coin_id=coin_id, amount=amount)
            self.db.add(balance)
        await self.db.flush()
        return balance


class ExchangeRepository(BaseRepository[Exchange]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Exchange, db)

    async def get_by_actor(
        self, actor_id: uuid.UUID, offset: int = 0, limit: int = 20, since: datetime | None = None
    ) -> list[Exchange]:
        stmt = (
            select(Exchange)
            .where(Exchange.actor_id == actor_id)
            .options(
                selectinload(Exchange.from_coin),
                selectinload(Exchange.to_coin),
            )
            .order_by(Exchange.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        if since is not None:
            stmt = stmt.where(Exchange.created_at >= since)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_exchange(self, exchange: Exchange) -> Exchange:
        return await self.create(exchange)

    async def get_all(self, offset: int = 0, limit: int = 50) -> list[Exchange]:
        result = await self.db.execute(
            select(Exchange)
            .options(
                selectinload(Exchange.from_coin),
                selectinload(Exchange.to_coin),
            )
            .order_by(Exchange.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_recent_for_actor(
        self, actor_id: uuid.UUID, limit: int = 5
    ) -> list[Exchange]:
        result = await self.db.execute(
            select(Exchange)
            .where(Exchange.actor_id == actor_id)
            .options(
                selectinload(Exchange.from_coin),
                selectinload(Exchange.to_coin),
            )
            .order_by(Exchange.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
