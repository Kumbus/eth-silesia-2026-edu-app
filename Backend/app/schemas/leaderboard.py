import uuid
from decimal import Decimal

from pydantic import BaseModel


class XPRankItem(BaseModel):
    rank: int
    user_id: uuid.UUID
    full_name: str | None
    avatar_url: str | None
    xp: float
    level: int

    model_config = {"from_attributes": True}


class TradingRankItem(BaseModel):
    rank: int
    user_id: uuid.UUID
    full_name: str | None
    avatar_url: str | None
    portfolio_value_usdc: Decimal
