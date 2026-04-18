from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import Float, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class Actor(UUIDPrimaryKey, Base):
    __tablename__ = "actors"

    actor_type: Mapped[str] = mapped_column(String(50), nullable=False)  # 'user' | 'agent'
    icon_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)

    balances: Mapped[list[ActorCoinBalance]] = relationship(
        "ActorCoinBalance", back_populates="actor", cascade="all, delete-orphan"
    )
    exchanges: Mapped[list[Exchange]] = relationship(
        "Exchange", back_populates="actor"
    )

    def __repr__(self) -> str:
        return f"<Actor id={self.id} type={self.actor_type}>"


class ActorCoinBalance(Base):
    __tablename__ = "actor_coin_balances"

    actor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("actors.id", ondelete="CASCADE"),
        primary_key=True,
    )
    coin_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("coins.id", ondelete="CASCADE"),
        primary_key=True,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False, default=Decimal("0"))

    actor: Mapped[Actor] = relationship("Actor", back_populates="balances")
    coin: Mapped[Coin] = relationship("Coin", back_populates="actor_balances")  # type: ignore[name-defined]


class Exchange(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "exchanges"

    actor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("actors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    from_coin_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("coins.id"),
        nullable=False,
    )
    to_coin_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("coins.id"),
        nullable=False,
    )
    from_amount: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False)
    to_amount: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False)
    slippage: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False, default=Decimal("0"))
    fee_amount: Mapped[Decimal] = mapped_column(Numeric(28, 8), nullable=False)
    xp_gained: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    actor: Mapped[Actor] = relationship("Actor", back_populates="exchanges")
    from_coin: Mapped[Coin] = relationship("Coin", foreign_keys=[from_coin_id])  # type: ignore[name-defined]
    to_coin: Mapped[Coin] = relationship("Coin", foreign_keys=[to_coin_id])  # type: ignore[name-defined]
