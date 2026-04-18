import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class SeasonRankItem(BaseModel):
    rank: int
    user_id: uuid.UUID
    full_name: str | None
    avatar_url: str | None
    # For current season: live portfolio value. For past: end-of-season value.
    portfolio_value_usdc: Decimal
    portfolio_snapshot_usdc: Decimal
    portfolio_gain_usdc: Decimal


class SeasonBase(BaseModel):
    id: uuid.UUID
    starts_at: datetime
    ends_at: datetime
    is_current: bool
    xp_reward_1st: float
    xp_reward_2nd: float
    xp_reward_3rd: float
    badge_id: uuid.UUID | None
    finalized_at: datetime | None

    model_config = {"from_attributes": True}


class SeasonSummary(SeasonBase):
    """Lightweight season row — used in the list endpoint."""


class SeasonDetailOut(SeasonBase):
    """Full season with paginated ranking — used for current and individual season endpoints."""

    ranking: list[SeasonRankItem]
