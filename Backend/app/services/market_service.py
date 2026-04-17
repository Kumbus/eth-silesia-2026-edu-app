import uuid
from collections import deque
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

_TRADE_XP_REWARD = 10.0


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


class MarketService:
    def __init__(
        self,
        coin_repo: CoinRepository,
        pool_repo: LiquidityPoolRepository,
        actor_repo: ActorRepository,
        exchange_repo: ExchangeRepository,
        badge_repo: BadgeRepository,
        user_repo: UserRepository,
    ) -> None:
        self._coin_repo = coin_repo
        self._pool_repo = pool_repo
        self._actor_repo = actor_repo
        self._exchange_repo = exchange_repo
        self._badge_repo = badge_repo
        self._user_repo = user_repo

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
        return [
            BalanceItem(
                coin_id=b.coin_id,
                symbol=b.coin.symbol,
                name=b.coin.name,
                amount=b.amount,
            )
            for b in balances
            if b.amount > 0
        ]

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

        # Check user has enough balance upfront
        from_balance = await self._actor_repo.get_balance(actor_id, from_coin.id)
        if not from_balance or from_balance.amount < request.from_amount:
            raise BadRequestError("Insufficient balance")

        # Execute route hop by hop
        current_amount = request.from_amount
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
            else:
                reserve_in, reserve_out = pool.reserve_b, pool.reserve_a
                next_coin_id = pool.coin_a_id
                next_coin_obj = pool.coin_a

            amount_out, fee = _amm_out(current_amount, reserve_in, reserve_out, pool.fee_pct)
            total_fee += fee

            # Update pool reserves
            if pool.coin_a_id == current_coin_id:
                pool.reserve_a += current_amount
                pool.reserve_b -= amount_out
            else:
                pool.reserve_b += current_amount
                pool.reserve_a -= amount_out

            current_amount = amount_out
            current_coin_id = next_coin_id
            route_coins.append(
                CoinRef(id=next_coin_obj.id, symbol=next_coin_obj.symbol, name=next_coin_obj.name)
            )

        amount_out = current_amount

        # Update actor balances (only from and to — intermediates stay in pools)
        new_from = from_balance.amount - request.from_amount
        await self._actor_repo.upsert_balance(actor_id, from_coin.id, new_from)

        to_balance = await self._actor_repo.get_balance(actor_id, to_coin.id)
        new_to = (to_balance.amount if to_balance else Decimal("0")) + amount_out
        await self._actor_repo.upsert_balance(actor_id, to_coin.id, new_to)

        # Record exchange
        exchange = Exchange(
            actor_id=actor_id,
            from_coin_id=from_coin.id,
            to_coin_id=to_coin.id,
            from_amount=request.from_amount,
            to_amount=amount_out,
            fee_amount=total_fee,
        )
        exchange = await self._exchange_repo.create_exchange(exchange)

        xp_gained = 0.0
        if reward_user is not None:
            # Award XP only for human users, never for autonomous agents.
            xp_gained = _TRADE_XP_REWARD
            reward_user.xp += xp_gained

            first_trade_badge = await self._badge_repo.get_by_key("first_trade")
            if first_trade_badge:
                already_has = await self._badge_repo.user_has_badge(
                    reward_user.id, first_trade_badge.id
                )
                if not already_has:
                    await self._badge_repo.award_badge(reward_user.id, first_trade_badge.id)
                    reward_user.xp += first_trade_badge.xp
                    xp_gained += first_trade_badge.xp

            reward_user.level = xp_to_level(reward_user.xp)
        await self._actor_repo.db.flush()

        return ExchangeOut(
            id=exchange.id,
            from_coin=CoinRef(id=from_coin.id, symbol=from_coin.symbol, name=from_coin.name),
            to_coin=CoinRef(id=to_coin.id, symbol=to_coin.symbol, name=to_coin.name),
            from_amount=exchange.from_amount,
            to_amount=exchange.to_amount,
            fee_amount=exchange.fee_amount,
            xp_gained=xp_gained,
            created_at=exchange.created_at,
            route=route_coins,
        )

    async def get_exchange_history(self, user: User, page: int, page_size: int) -> list[ExchangeOut]:
        if not user.actor_id:
            return []
        offset = (page - 1) * page_size
        exchanges = await self._exchange_repo.get_by_actor(user.actor_id, offset=offset, limit=page_size)
        return [
            ExchangeOut(
                id=ex.id,
                from_coin=CoinRef(id=ex.from_coin.id, symbol=ex.from_coin.symbol, name=ex.from_coin.name),
                to_coin=CoinRef(id=ex.to_coin.id, symbol=ex.to_coin.symbol, name=ex.to_coin.name),
                from_amount=ex.from_amount,
                to_amount=ex.to_amount,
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

        from_balance = await self._actor_repo.get_balance(sender.actor_id, coin.id)
        if not from_balance or from_balance.amount < request.amount:
            raise BadRequestError("Insufficient balance")

        await self._actor_repo.upsert_balance(sender.actor_id, coin.id, from_balance.amount - request.amount)

        to_balance = await self._actor_repo.get_balance(recipient.actor_id, coin.id)
        new_to = (to_balance.amount if to_balance else Decimal("0")) + request.amount
        await self._actor_repo.upsert_balance(recipient.actor_id, coin.id, new_to)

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
        balance = await self._actor_repo.get_balance(user.actor_id, coin.id)
        new_amount = (balance.amount if balance else Decimal("0")) + amount
        await self._actor_repo.upsert_balance(user.actor_id, coin.id, new_amount)
