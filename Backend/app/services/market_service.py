import uuid
from collections import deque
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.game import xp_to_level
from app.models.actor import Exchange
from app.models.coin import Coin
from app.models.user import User
from app.repositories.badge_repository import BadgeRepository
from app.repositories.market_repository import (
    ActorRepository,
    CoinRepository,
    ExchangeRepository,
    LiquidityPoolRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.market import BalanceItem, CoinOut, CoinRef, ExchangeOut, LiquidityPoolOut, SwapRequest, TransferOut, TransferRequest
from app.services.badge_service import BadgeService

_TRADE_XP_REWARD = 10.0


def _build_price_map(pools: list) -> dict:
    """Compute USD (USDC) price for each coin using pool reserves.
    Returns a dict mapping coin_id → Decimal price in USDC.
    USDC itself is always 1.0; other coins are priced via direct USDC pools.
    """
    price_map: dict = {}
    usdc_id = None

    # First pass: identify USDC id
    for pool in pools:
        if pool.coin_b.symbol.upper() == "USDC":
            usdc_id = pool.coin_b_id
        elif pool.coin_a.symbol.upper() == "USDC":
            usdc_id = pool.coin_a_id
        if usdc_id:
            break

    if usdc_id:
        price_map[usdc_id] = Decimal("1")

    for pool in pools:
        if pool.coin_b_id == usdc_id and pool.reserve_a > 0:
            price_map[pool.coin_a_id] = pool.reserve_b / pool.reserve_a
        elif pool.coin_a_id == usdc_id and pool.reserve_b > 0:
            price_map[pool.coin_b_id] = pool.reserve_a / pool.reserve_b

    return price_map


def _amm_out(
    amount_in: Decimal,
    reserve_in: Decimal,
    reserve_out: Decimal,
    fee_pct: Decimal,
) -> tuple[Decimal, Decimal]:
    """Constant-product AMM formula. Returns (amount_out, fee)."""
    fee = amount_in * fee_pct
    amount_in_net = amount_in - fee
    amount_out = (reserve_out * amount_in_net / (reserve_in + amount_in_net)).quantize(
        Decimal("0.00000001")
    )
    return amount_out, fee


def _find_route(
    pools: list,
    from_id: uuid.UUID,
    to_id: uuid.UUID,
) -> list | None:
    """BFS over liquidity pool graph. Returns ordered list of pools to traverse, or None."""
    graph: dict[uuid.UUID, list] = {}
    for pool in pools:
        graph.setdefault(pool.coin_a_id, []).append(pool)
        graph.setdefault(pool.coin_b_id, []).append(pool)

    queue: deque = deque([(from_id, [])])
    visited: set[uuid.UUID] = {from_id}

    while queue:
        current, path = queue.popleft()
        for pool in graph.get(current, []):
            next_coin = pool.coin_b_id if pool.coin_a_id == current else pool.coin_a_id
            new_path = path + [pool]
            if next_coin == to_id:
                return new_path
            if next_coin not in visited:
                visited.add(next_coin)
                queue.append((next_coin, new_path))

    return None


def _simulate_route(
    route: list,
    from_coin: Coin,
    amount_in: Decimal,
    *,
    mutate_pools: bool,
) -> tuple[Decimal, Decimal, list[CoinRef]]:
    current_amount = amount_in
    current_coin_id = from_coin.id
    total_fee = Decimal("0")
    route_coins: list[CoinRef] = [
        CoinRef(id=from_coin.id, symbol=from_coin.symbol, name=from_coin.name)
    ]

    for pool in route:
        if pool.coin_a_id == current_coin_id:
            reserve_in, reserve_out = pool.reserve_a, pool.reserve_b
            next_coin_id = pool.coin_b_id
            next_coin_obj = pool.coin_b
            updates = ("reserve_a", "reserve_b")
        else:
            reserve_in, reserve_out = pool.reserve_b, pool.reserve_a
            next_coin_id = pool.coin_a_id
            next_coin_obj = pool.coin_a
            updates = ("reserve_b", "reserve_a")

        amount_out, fee = _amm_out(current_amount, reserve_in, reserve_out, pool.fee_pct)
        total_fee += fee

        if mutate_pools:
            setattr(pool, updates[0], getattr(pool, updates[0]) + current_amount)
            setattr(pool, updates[1], getattr(pool, updates[1]) - amount_out)

        current_amount = amount_out
        current_coin_id = next_coin_id
        route_coins.append(
            CoinRef(id=next_coin_obj.id, symbol=next_coin_obj.symbol, name=next_coin_obj.name)
        )

    return current_amount, total_fee, route_coins


class MarketService:
    def __init__(
        self,
        coin_repo: CoinRepository,
        pool_repo: LiquidityPoolRepository,
        actor_repo: ActorRepository,
        exchange_repo: ExchangeRepository,
        badge_repo: BadgeRepository,
        user_repo: UserRepository,
        badge_service: BadgeService | None = None,
    ) -> None:
        self._coin_repo = coin_repo
        self._pool_repo = pool_repo
        self._actor_repo = actor_repo
        self._exchange_repo = exchange_repo
        self._badge_repo = badge_repo
        self._user_repo = user_repo
        self._badge_service = badge_service

    async def list_coins(self) -> list[CoinOut]:
        coins = await self._coin_repo.get_all()
        pools = await self._pool_repo.get_all_with_coins()

        # Build price map: coin_id → price (reserve_b / reserve_a for coin_a)
        price_map: dict = {}
        for pool in pools:
            if pool.reserve_a > 0:
                price_map[pool.coin_a_id] = pool.reserve_b / pool.reserve_a
            if pool.reserve_b > 0:
                price_map[pool.coin_b_id] = pool.reserve_a / pool.reserve_b

        return [
            CoinOut(
                id=coin.id,
                name=coin.name,
                symbol=coin.symbol,
                icon_url=coin.icon_url,
                price=price_map.get(coin.id),
            )
            for coin in coins
        ]

    async def list_pools(self) -> list[LiquidityPoolOut]:
        pools = await self._pool_repo.get_all_with_coins()
        result = []
        for pool in pools:
            price = pool.reserve_b / pool.reserve_a if pool.reserve_a > 0 else Decimal("0")
            result.append(
                LiquidityPoolOut(
                    id=pool.id,
                    coin_a=CoinRef(id=pool.coin_a.id, symbol=pool.coin_a.symbol, name=pool.coin_a.name),
                    coin_b=CoinRef(id=pool.coin_b.id, symbol=pool.coin_b.symbol, name=pool.coin_b.name),
                    reserve_a=pool.reserve_a,
                    reserve_b=pool.reserve_b,
                    price=price,
                    fee_pct=pool.fee_pct,
                )
            )
        return result

    async def get_user_balance(self, user: User) -> list[BalanceItem]:
        if not user.actor_id:
            return []
        balances = await self._actor_repo.get_all_balances(user.actor_id)
        pools = await self._pool_repo.get_all_with_coins()
        price_map = _build_price_map(pools)
        return [
            BalanceItem(
                coin_id=b.coin_id,
                symbol=b.coin.symbol,
                name=b.coin.name,
                amount=b.amount,
                usd_value=(b.amount * price_map[b.coin_id]).quantize(Decimal("0.01")) if b.coin_id in price_map else None,
            )
            for b in balances
            if b.amount > 0
        ]

    async def get_user_balance_usd_total(self, user: User) -> Decimal:
        """Returns the total portfolio value in USD across all coins."""
        balance_items = await self.get_user_balance(user)
        return sum(
            (item.usd_value for item in balance_items if item.usd_value is not None),
            Decimal("0"),
        )

    async def swap(self, user: User, request: SwapRequest) -> ExchangeOut:
        if not user.actor_id:
            raise BadRequestError("User has no trading account. Please contact support.")

        return await self.swap_actor(user.actor_id, request, reward_user=user)

    async def swap_actor(
        self,
        actor_id: uuid.UUID,
        request: SwapRequest,
        reward_user: User | None = None,
    ) -> ExchangeOut:

        # Validate coins exist
        from_coin = await self._coin_repo.get_by_id(request.from_coin_id)
        to_coin = await self._coin_repo.get_by_id(request.to_coin_id)
        if not from_coin:
            raise NotFoundError("Source coin not found")
        if not to_coin:
            raise NotFoundError("Destination coin not found")
        if from_coin.id == to_coin.id:
            raise BadRequestError("Cannot swap a coin for itself")

        # Find route (direct or multi-hop) via BFS on pool graph
        pools = await self._pool_repo.get_all_with_coins()
        route = _find_route(pools, from_coin.id, to_coin.id)
        if not route:
            raise NotFoundError("No route found for this swap")

        quoted_amount_out, _, _ = _simulate_route(
            route,
            from_coin,
            request.from_amount,
            mutate_pools=False,
        )

        locked_pools = await self._pool_repo.get_by_ids_for_update([pool.id for pool in route])
        locked_pools_by_id = {pool.id: pool for pool in locked_pools}
        locked_route = [locked_pools_by_id[pool.id] for pool in route]

        locked_balances = await self._actor_repo.get_balances_for_update_many(
            [
                (actor_id, from_coin.id),
                (actor_id, to_coin.id),
            ]
        )
        balances_by_key = {
            (balance.actor_id, balance.coin_id): balance
            for balance in locked_balances
        }
        from_balance = balances_by_key[(actor_id, from_coin.id)]
        to_balance = balances_by_key[(actor_id, to_coin.id)]

        if from_balance.amount < request.from_amount:
            raise BadRequestError("Insufficient balance")

        amount_out, total_fee, route_coins = _simulate_route(
            locked_route,
            from_coin,
            request.from_amount,
            mutate_pools=True,
        )
        if request.min_to_amount is not None and amount_out < request.min_to_amount:
            raise BadRequestError("Slippage exceeded the accepted minimum output")

        slippage = (amount_out - quoted_amount_out).quantize(Decimal("0.00000001"))

        # Update actor balances (only from and to — intermediates stay in pools)
        from_balance.amount -= request.from_amount
        if from_balance.amount < 0:
            raise BadRequestError("Insufficient balance")

        to_balance.amount += amount_out

        # Record exchange
        exchange = Exchange(
            actor_id=actor_id,
            from_coin_id=from_coin.id,
            to_coin_id=to_coin.id,
            from_amount=request.from_amount,
            to_amount=amount_out,
            slippage=slippage,
            fee_amount=total_fee,
            xp_gained=0.0,
        )
        exchange = await self._exchange_repo.create_exchange(exchange)

        xp_gained = 0.0
        if reward_user is not None:
            # Award XP only for human users, never for autonomous agents.
            xp_gained = _TRADE_XP_REWARD
            reward_user.xp += xp_gained

            if self._badge_service:
                # Trigger milestone checks (USD, TX, All coins, XP)
                total_usd = await self.get_user_balance_usd_total(reward_user)
                tx_count = await self._exchange_repo.get_count_by_actor(reward_user.actor_id)
                balances = await self._actor_repo.get_all_balances(reward_user.actor_id)
                all_coins = await self._coin_repo.get_all()
                owned_coin_count = sum(1 for b in balances if b.amount > 0)

                await self._badge_service.trigger_milestones_check(
                    reward_user,
                    total_usd=total_usd,
                    tx_count=tx_count,
                    owned_coin_count=owned_coin_count,
                    total_coin_count=len(all_coins),
                )

            reward_user.level = xp_to_level(reward_user.xp)
            exchange.xp_gained = xp_gained
        await self._actor_repo.db.flush()

        return ExchangeOut(
            id=exchange.id,
            from_coin=CoinRef(id=from_coin.id, symbol=from_coin.symbol, name=from_coin.name),
            to_coin=CoinRef(id=to_coin.id, symbol=to_coin.symbol, name=to_coin.name),
            from_amount=exchange.from_amount,
            to_amount=exchange.to_amount,
            slippage=exchange.slippage,
            fee_amount=exchange.fee_amount,
            xp_gained=xp_gained,
            created_at=exchange.created_at,
            route=route_coins,
        )

    async def get_exchange_history(self, user: User, page: int, page_size: int, since: datetime | None = None) -> list[ExchangeOut]:
        if not user.actor_id:
            return []
        offset = (page - 1) * page_size
        exchanges = await self._exchange_repo.get_by_actor(user.actor_id, offset=offset, limit=page_size, since=since)
        return [
            ExchangeOut(
                id=ex.id,
                from_coin=CoinRef(id=ex.from_coin.id, symbol=ex.from_coin.symbol, name=ex.from_coin.name),
                to_coin=CoinRef(id=ex.to_coin.id, symbol=ex.to_coin.symbol, name=ex.to_coin.name),
                from_amount=ex.from_amount,
                to_amount=ex.to_amount,
                slippage=ex.slippage,
                fee_amount=ex.fee_amount,
                xp_gained=ex.xp_gained,
                created_at=ex.created_at,
            )
            for ex in exchanges
        ]

    async def get_all_exchange_history(self, page: int, page_size: int) -> list[ExchangeOut]:
        offset = (page - 1) * page_size
        exchanges = await self._exchange_repo.get_all(offset=offset, limit=page_size)
        return [
            ExchangeOut(
                id=ex.id,
                actor_id=ex.actor_id,
                from_coin=CoinRef(id=ex.from_coin.id, symbol=ex.from_coin.symbol, name=ex.from_coin.name),
                to_coin=CoinRef(id=ex.to_coin.id, symbol=ex.to_coin.symbol, name=ex.to_coin.name),
                from_amount=ex.from_amount,
                to_amount=ex.to_amount,
                slippage=ex.slippage,
                fee_amount=ex.fee_amount,
                created_at=ex.created_at,
            )
            for ex in exchanges
        ]

    async def transfer(
        self, sender: User, request: TransferRequest
    ) -> TransferOut:
        if not sender.actor_id:
            raise BadRequestError("User has no trading account.")
        if sender.wallet_address == request.to_wallet_address:
            raise BadRequestError("Cannot transfer to your own wallet.")

        coin = await self._coin_repo.get_by_id(request.coin_id)
        if not coin:
            raise NotFoundError("Coin not found")

        recipient = await self._user_repo.get_by_wallet_address(request.to_wallet_address)
        if not recipient or not recipient.actor_id:
            raise NotFoundError("Recipient wallet address not found")

        locked_balances = await self._actor_repo.get_balances_for_update_many(
            [
                (sender.actor_id, coin.id),
                (recipient.actor_id, coin.id),
            ]
        )
        balances_by_key = {
            (balance.actor_id, balance.coin_id): balance
            for balance in locked_balances
        }
        from_balance = balances_by_key[(sender.actor_id, coin.id)]
        to_balance = balances_by_key[(recipient.actor_id, coin.id)]

        if from_balance.amount < request.amount:
            raise BadRequestError("Insufficient balance")

        from_balance.amount -= request.amount
        if from_balance.amount < 0:
            raise BadRequestError("Insufficient balance")

        to_balance.amount += request.amount

        # Trigger milestone checks for the sender
        if self._badge_service:
            total_usd = await self.get_user_balance_usd_total(sender)
            tx_count = await self._exchange_repo.get_count_by_actor(sender.actor_id)
            await self._badge_service.trigger_milestones_check(
                sender, total_usd=total_usd, tx_count=tx_count
            )

        return TransferOut(
            coin=CoinRef(id=coin.id, symbol=coin.symbol, name=coin.name),
            amount=request.amount,
            to_wallet_address=request.to_wallet_address,
        )

    async def reward_tokens(
        self, user: User, coin_id: uuid.UUID, amount: Decimal
    ) -> None:
        """Award tokens directly to a user's wallet (system reward)."""
        if not user.actor_id:
            return
        result = await self._actor_repo.db.execute(
            select(Coin).where(Coin.id == coin_id)
        )
        coin = result.scalar_one_or_none()
        if not coin:
            return
        balances = await self._actor_repo.get_balances_for_update_many(
            [(user.actor_id, coin.id)]
        )
        balance = balances[0]
        balance.amount += amount
