import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter


class GeneratedEvent(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    content: str = Field(min_length=20, max_length=500)

    model_config = {"extra": "forbid"}


class HoldDecision(BaseModel):
    decision_type: Literal["hold"]
    reason: str = Field(min_length=5, max_length=1000)

    model_config = {"extra": "forbid"}


class SwapDecision(BaseModel):
    decision_type: Literal["swap"]
    from_symbol: str = Field(min_length=2, max_length=10)
    to_symbol: str = Field(min_length=2, max_length=10)
    amount: Decimal = Field(gt=0)
    reason: str = Field(min_length=5, max_length=1000)

    model_config = {"extra": "forbid"}


AgentDecision = Annotated[HoldDecision | SwapDecision, Field(discriminator="decision_type")]

GENERATED_EVENT_SCHEMA = GeneratedEvent.model_json_schema()
AGENT_DECISION_ADAPTER = TypeAdapter(AgentDecision)
AGENT_DECISION_SCHEMA = AGENT_DECISION_ADAPTER.json_schema()


def validate_generated_event(payload: object) -> GeneratedEvent:
    return GeneratedEvent.model_validate(payload)


def validate_agent_decision(payload: object) -> AgentDecision:
    return AGENT_DECISION_ADAPTER.validate_python(payload)


class EventLoopEventOut(BaseModel):
    id: uuid.UUID
    title: str
    content: str
    event_type: str
    severity: float
    status: str
    is_follow_up: bool
    anchor_event_id: uuid.UUID | None
    follow_up_streak: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AgentLoopActionOut(BaseModel):
    agent_id: uuid.UUID
    agent_key: str
    agent_name: str
    decision_type: str
    status: str
    reason: str
    exchange_id: uuid.UUID | None = None
    error: str | None = None


class AgentLoopRoundOut(BaseModel):
    event: EventLoopEventOut
    agent_actions: list[AgentLoopActionOut]
