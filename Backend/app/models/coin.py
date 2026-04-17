from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDPrimaryKey


class Coin(UUIDPrimaryKey, Base):
    __tablename__ = "coins"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    icon_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)

    actor_balances: Mapped[list[ActorCoinBalance]] = relationship(  # type: ignore[name-defined]
        "ActorCoinBalance", back_populates="coin"
    )
    liquidity_pools_a: Mapped[list[LiquidityPool]] = relationship(
        "LiquidityPool",
        foreign_keys="LiquidityPool.coin_a_id",
        back_populates="coin_a",
    )
    liquidity_pools_b: Mapped[list[LiquidityPool]] = relationship(
        "LiquidityPool",
        foreign_keys="LiquidityPool.coin_b_id",
        back_populates="coin_b",
    )

    def __repr__(self) -> str:
        return f"<Coin symbol={self.symbol}>"


class LiquidityPool(UUIDPrimaryKey, Base):
    __tablename__ = "liquidity_pools"

    __table_args__ = (
        UniqueConstraint("coin_a_id", "coin_b_id", name="uq_pool_pair"),
    )

    coin_a_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("coins.id"), nullable=False
    )
    coin_b_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("coins.id"), nullable=False
    )
    reserve_a: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False)
    reserve_b: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False)
    fee_pct: Mapped[Decimal] = mapped_column(Numeric(10, 6), nullable=False, default=Decimal("0.003"))

    coin_a: Mapped[Coin] = relationship("Coin", foreign_keys=[coin_a_id], back_populates="liquidity_pools_a")
    coin_b: Mapped[Coin] = relationship("Coin", foreign_keys=[coin_b_id], back_populates="liquidity_pools_b")

    def __repr__(self) -> str:
        return f"<LiquidityPool {self.coin_a_id}/{self.coin_b_id}>"
