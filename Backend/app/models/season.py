from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class Season(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "seasons"

    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Set to True for the currently active season (only one at a time)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # XP rewards for top 3
    xp_reward_1st: Mapped[float] = mapped_column(Float, nullable=False, default=1000.0)
    xp_reward_2nd: Mapped[float] = mapped_column(Float, nullable=False, default=500.0)
    xp_reward_3rd: Mapped[float] = mapped_column(Float, nullable=False, default=250.0)

    # Badge awarded to 1st place on finalization
    badge_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("badges.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Filled when the season is finalized
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    badge: Mapped[Badge | None] = relationship("Badge", foreign_keys=[badge_id])  # type: ignore[name-defined]
    snapshots: Mapped[list[SeasonUserSnapshot]] = relationship(
        "SeasonUserSnapshot", back_populates="season", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Season id={self.id} is_current={self.is_current}>"


class SeasonUserSnapshot(Base):
    """Portfolio snapshot per user per season. snapshot_type is 'start' (taken when season begins)
    or 'end' (taken at finalization). The gain = end - start."""

    __tablename__ = "season_user_snapshots"

    season_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("seasons.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    snapshot_type: Mapped[str] = mapped_column(String(10), nullable=False, primary_key=True)
    portfolio_usdc: Mapped[Decimal] = mapped_column(
        Numeric(28, 8), nullable=False, default=Decimal("0")
    )

    season: Mapped[Season] = relationship("Season", back_populates="snapshots")
