from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey


class Agent(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "agents"

    agent_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    strategy_type: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g. 'aggressive'|'conservative'|'balanced'
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # actor_id links this agent to its Actor record for balance/exchange tracking
    actor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("actors.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    actor: Mapped[Actor] = relationship("Actor")  # type: ignore[name-defined]
    actions: Mapped[list[AgentAction]] = relationship(
        "AgentAction", back_populates="agent", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Agent key={self.agent_key}>"


class AgentAction(UUIDPrimaryKey, TimestampMixin, Base):
    __tablename__ = "agent_actions"

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("events.id", ondelete="SET NULL"), nullable=True
    )
    exchange_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("exchanges.id", ondelete="SET NULL"), nullable=True
    )
    decision_type: Mapped[str] = mapped_column(String(50), nullable=False)  # 'buy'|'sell'|'hold'
    reason: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # 'pending'|'executed'|'failed'

    agent: Mapped[Agent] = relationship("Agent", back_populates="actions")
