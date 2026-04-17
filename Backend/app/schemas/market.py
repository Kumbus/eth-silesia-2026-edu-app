import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class CoinOut(BaseModel):
    id: uuid.UUID
    name: str
    symbol: str
    icon_url: str | None
    price: Decimal | None = None

    model_config = {"from_attributes": True}


class CoinRef(BaseModel):
    id: uuid.UUID
    symbol: str
    name: str

    model_config = {"from_attributes": True}


class LiquidityPoolOut(BaseModel):
    id: uuid.UUID
    coin_a: CoinRef
    coin_b: CoinRef
    reserve_a: Decimal
    reserve_b: Decimal
    price: Decimal
    fee_pct: Decimal

    model_config = {"from_attributes": True}


class BalanceItem(BaseModel):
    coin_id: uuid.UUID
    symbol: str
    name: str
    amount: Decimal

    model_config = {"from_attributes": True}


class SwapRequest(BaseModel):
    from_coin_id: uuid.UUID
    to_coin_id: uuid.UUID
    from_amount: Decimal = Field(gt=0)


class ExchangeOut(BaseModel):
    id: uuid.UUID
    from_coin: CoinRef
    to_coin: CoinRef
    from_amount: Decimal
    to_amount: Decimal
    fee_amount: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}
