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
    usd_value: Decimal | None = None

    model_config = {"from_attributes": True}


class SwapRequest(BaseModel):
    from_coin_id: uuid.UUID
    to_coin_id: uuid.UUID
    from_amount: Decimal = Field(gt=0, max_digits=20, decimal_places=8)
    min_to_amount: Decimal | None = Field(default=None, gt=0, max_digits=20, decimal_places=8)


class ExchangeOut(BaseModel):
    id: uuid.UUID
    actor_id: uuid.UUID | None = None
    from_coin: CoinRef
    to_coin: CoinRef
    from_amount: Decimal
    to_amount: Decimal
    slippage: Decimal = Decimal("0")
    fee_amount: Decimal
    xp_gained: float = 0.0
    created_at: datetime
    route: list[CoinRef] = []  # full path: [from, ...intermediates..., to]

    model_config = {"from_attributes": True}


class TransferRequest(BaseModel):
    to_wallet_address: str = Field(min_length=1, max_length=255, pattern=r"^[a-zA-Z0-9_\-\.]+$")
    coin_id: uuid.UUID
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=8)


class TransferOut(BaseModel):
    coin: CoinRef
    amount: Decimal
    to_wallet_address: str


class BalanceTotalOut(BaseModel):
    total_usd: Decimal
