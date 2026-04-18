from datetime import datetime

from fastapi import APIRouter, Query

from app.api.deps import CurrentUserDep, MarketServiceDep
from app.schemas.market import BalanceItem, BalanceTotalOut, CoinOut, ExchangeOut, LiquidityPoolOut, SwapRequest, TransferOut, TransferRequest

router = APIRouter(tags=["market"])


@router.get("/coins", response_model=list[CoinOut], summary="List all coins with current price")
async def list_coins(
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> list[CoinOut]:
    return await service.list_coins()


@router.get("/market/pools", response_model=list[LiquidityPoolOut], summary="List liquidity pools with reserves and price")
async def list_pools(
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> list[LiquidityPoolOut]:
    return await service.list_pools()


@router.post("/exchange", response_model=ExchangeOut, status_code=201, summary="Execute a token swap (AMM)")
async def create_swap(
    body: SwapRequest,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> ExchangeOut:
    return await service.swap(current_user, body)


@router.get("/exchange/history", response_model=list[ExchangeOut], summary="Get authenticated user's trade history")
async def exchange_history(
    current_user: CurrentUserDep,
    service: MarketServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    since: datetime | None = Query(default=None, description="Return only trades after this UTC datetime (ISO 8601)"),
) -> list[ExchangeOut]:
    return await service.get_exchange_history(current_user, page, page_size, since=since)


@router.get("/exchange/history/all", response_model=list[ExchangeOut], summary="Get global trade history (all users)")
async def all_exchange_history(
    current_user: CurrentUserDep,
    service: MarketServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> list[ExchangeOut]:
    return await service.get_all_exchange_history(page, page_size)


@router.post("/transfer", response_model=TransferOut, status_code=200, summary="Transfer tokens to another wallet address")
async def transfer(
    body: TransferRequest,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> TransferOut:
    return await service.transfer(current_user, body)
