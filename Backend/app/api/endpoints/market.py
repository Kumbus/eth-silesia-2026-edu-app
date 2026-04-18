from datetime import datetime

from fastapi import APIRouter, Query, Request

from app.api.deps import CurrentUserDep, MarketServiceDep
from app.config import settings
from app.core.audit import AuditAction, audit_log
from app.core.limiter import limiter
from app.schemas.market import BalanceItem, BalanceTotalOut, CoinOut, ExchangeOut, LiquidityPoolOut, SwapRequest, TransferOut, TransferRequest

router = APIRouter(tags=["market"])


@router.get("/coins", response_model=list[CoinOut], summary="List all coins with current price")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def list_coins(
    request: Request,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> list[CoinOut]:
    return await service.list_coins()


@router.get("/market/pools", response_model=list[LiquidityPoolOut], summary="List liquidity pools with reserves and price")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def list_pools(
    request: Request,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> list[LiquidityPoolOut]:
    return await service.list_pools()


@router.post("/exchange", response_model=ExchangeOut, status_code=201, summary="Execute a token swap (AMM)")
@limiter.limit(settings.RATE_LIMIT_FINANCIAL)
async def create_swap(
    request: Request,
    body: SwapRequest,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> ExchangeOut:
    result = await service.swap(current_user, body)
    audit_log(
        AuditAction.SWAP_EXECUTED,
        user_id=str(current_user.id),
        request=request,
        details={"from_coin": str(body.from_coin_id), "to_coin": str(body.to_coin_id), "amount": str(body.from_amount)},
    )
    return result


@router.get("/exchange/history", response_model=list[ExchangeOut], summary="Get authenticated user's trade history")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def exchange_history(
    request: Request,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    since: datetime | None = Query(default=None, description="Return only trades after this UTC datetime (ISO 8601)"),
) -> list[ExchangeOut]:
    return await service.get_exchange_history(current_user, page, page_size, since=since)


@router.get("/exchange/history/all", response_model=list[ExchangeOut], summary="Get global trade history (all users)")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def all_exchange_history(
    request: Request,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> list[ExchangeOut]:
    return await service.get_all_exchange_history(page, page_size)


@router.post("/transfer", response_model=TransferOut, status_code=200, summary="Transfer tokens to another wallet address")
@limiter.limit(settings.RATE_LIMIT_FINANCIAL)
async def transfer(
    request: Request,
    body: TransferRequest,
    current_user: CurrentUserDep,
    service: MarketServiceDep,
) -> TransferOut:
    result = await service.transfer(current_user, body)
    audit_log(
        AuditAction.TRANSFER_EXECUTED,
        user_id=str(current_user.id),
        request=request,
        details={"to_wallet": body.to_wallet_address, "coin": str(body.coin_id), "amount": str(body.amount)},
    )
    return result
