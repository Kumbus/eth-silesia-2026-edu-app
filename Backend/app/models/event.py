from __future__ import annotations

import uuid

from sqlalchemy import Boolean, CheckConstraint, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class Event(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint(
            "follow_up_streak >= 0 AND follow_up_streak <= 2",
            name="chk_events_follow_up_streak_range",
        ),
        CheckConstraint(
            "(is_follow_up AND follow_up_streak >= 1) OR "
            "(NOT is_follow_up AND follow_up_streak = 0)",
            name="chk_events_follow_up_streak_consistency",
        ),
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # Event category examples: crash, pump, news, regulation.
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    topic: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_follow_up: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )
    anchor_event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("events.id", ondelete="SET NULL", name="fk_events_anchor_event_id"),
        nullable=True,
    )
    follow_up_streak: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    def __repr__(self) -> str:
        return f"<Event title={self.title!r} type={self.event_type}>"
