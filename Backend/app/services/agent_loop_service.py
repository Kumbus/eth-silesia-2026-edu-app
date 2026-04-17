import random
from decimal import Decimal
from typing import Any

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.websockets.manager import manager
from app.core.exceptions import BadRequestError, NotFoundError, ServiceUnavailableError
from app.models.agent import Agent, AgentAction
from app.models.event import Event
from app.repositories.agent_repository import AgentActionRepository, AgentRepository, EventRepository
from app.repositories.badge_repository import BadgeRepository
from app.repositories.market_repository import (
    ActorRepository,
    CoinRepository,
    ExchangeRepository,
    LiquidityPoolRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.agent_loop import (
    AgentDecision,
    AgentLoopActionOut,
    AgentLoopRoundOut,
    EventLoopEventOut,
    GeneratedEvent,
    HoldDecision,
    SwapDecision,
)
from app.schemas.market import SwapRequest
from app.services.llm_service import LLMService
from app.services.market_service import MarketService


class AgentLoopService:
    def __init__(
        self,
        *,
        event_repo: EventRepository,
        agent_repo: AgentRepository,
        agent_action_repo: AgentActionRepository,
        coin_repo: CoinRepository,
        pool_repo: LiquidityPoolRepository,
        actor_repo: ActorRepository,
        exchange_repo: ExchangeRepository,
        market_service: MarketService,
        llm_service: LLMService,
    ) -> None:
        self._event_repo = event_repo
        self._agent_repo = agent_repo
        self._agent_action_repo = agent_action_repo
        self._coin_repo = coin_repo
        self._pool_repo = pool_repo
        self._actor_repo = actor_repo
        self._exchange_repo = exchange_repo
        self._market_service = market_service
        self._llm_service = llm_service

    async def run_round(self) -> AgentLoopRoundOut:
        generated_event = await self._llm_service.generate_event()
        event = await self._create_event(generated_event)

        await manager.broadcast_market_event(
            event_id=event.id,
            title=event.title,
            content=event.content,
            event_type=event.event_type,
            severity=event.severity,
            status=event.status,
            created_at=event.created_at.isoformat(),
        )

        agents = await self._agent_repo.get_all_with_actor()
        ordered_agents = self._shuffle_agents(agents, event.id.int)
        actions: list[AgentLoopActionOut] = []

        for agent in ordered_agents:
            actions.append(await self._run_agent_turn(agent=agent, event=event))

        return AgentLoopRoundOut(
            event=EventLoopEventOut.model_validate(event),
            agent_actions=actions,
        )

    async def _create_event(self, generated_event: GeneratedEvent) -> Event:
        event = Event(
            title=generated_event.title,
            content=generated_event.content,
            event_type="news",
            severity=5.0,
            status="active",
        )
        return await self._event_repo.create(event)

    async def _run_agent_turn(self, *, agent: Agent, event: Event) -> AgentLoopActionOut:
        try:
            decision = await self._llm_service.ask_agent_decision(
                agent_system_prompt=agent.system_prompt,
                context=await self._build_agent_context(agent=agent, event=event),
            )
        except (ServiceUnavailableError, ValidationError) as exc:
            action = await self._agent_action_repo.create(
                AgentAction(
                    agent_id=agent.id,
                    event_id=event.id,
                    decision_type="invalid",
                    reason="The model response could not be parsed into a valid decision.",
                    status="failed",
                )
            )
            return AgentLoopActionOut(
                agent_id=agent.id,
                agent_key=agent.agent_key,
                agent_name=agent.name,
                decision_type=action.decision_type,
                status=action.status,
                reason=action.reason,
                error=str(exc),
            )

        if isinstance(decision, HoldDecision):
            action = await self._agent_action_repo.create(
                AgentAction(
                    agent_id=agent.id,
                    event_id=event.id,
                    decision_type="hold",
                    reason=decision.reason,
                    status="executed",
                )
            )
            return AgentLoopActionOut(
                agent_id=agent.id,
                agent_key=agent.agent_key,
                agent_name=agent.name,
                decision_type=action.decision_type,
                status=action.status,
                reason=action.reason,
            )

        return await self._execute_swap_decision(agent=agent, event=event, decision=decision)

    async def _execute_swap_decision(
        self,
        *,
        agent: Agent,
        event: Event,
        decision: AgentDecision,
    ) -> AgentLoopActionOut:
        if not isinstance(decision, SwapDecision):
            raise BadRequestError("Unsupported agent decision type")

        from_coin = await self._coin_repo.get_by_symbol(decision.from_symbol)
        to_coin = await self._coin_repo.get_by_symbol(decision.to_symbol)
        if not from_coin or not to_coin:
            return await self._record_rejected_action(
                agent=agent,
                event=event,
                decision=decision,
                error="One or more requested symbols do not exist.",
            )

        try:
            exchange = await self._market_service.swap_actor(
                agent.actor_id,
                SwapRequest(
                    from_coin_id=from_coin.id,
                    to_coin_id=to_coin.id,
                    from_amount=Decimal(decision.amount),
                ),
            )
        except (BadRequestError, NotFoundError) as exc:
            return await self._record_rejected_action(
                agent=agent,
                event=event,
                decision=decision,
                error=exc.detail,
            )

        action = await self._agent_action_repo.create(
            AgentAction(
                agent_id=agent.id,
                event_id=event.id,
                exchange_id=exchange.id,
                decision_type="swap",
                reason=decision.reason,
                status="executed",
            )
        )
        return AgentLoopActionOut(
            agent_id=agent.id,
            agent_key=agent.agent_key,
            agent_name=agent.name,
            decision_type=action.decision_type,
            status=action.status,
            reason=action.reason,
            exchange_id=exchange.id,
        )

    async def _record_rejected_action(
        self,
        *,
        agent: Agent,
        event: Event,
        decision: SwapDecision,
        error: str,
    ) -> AgentLoopActionOut:
        action = await self._agent_action_repo.create(
            AgentAction(
                agent_id=agent.id,
                event_id=event.id,
                decision_type="swap",
                reason=decision.reason,
                status="rejected",
            )
        )
        return AgentLoopActionOut(
            agent_id=agent.id,
            agent_key=agent.agent_key,
            agent_name=agent.name,
            decision_type=action.decision_type,
            status=action.status,
            reason=action.reason,
            error=error,
        )

    async def _build_agent_context(self, *, agent: Agent, event: Event) -> dict[str, Any]:
        balances = await self._actor_repo.get_all_balances(agent.actor_id)
        recent_trades = await self._exchange_repo.get_recent_for_actor(agent.actor_id, limit=5)
        pools = await self._pool_repo.get_all_with_coins()
        recent_events = await self._event_repo.get_recent(limit=5)

        # Build price map: symbol → price in terms of its pair (reserve_b / reserve_a)
        # Each pool contributes two prices: coin_a priced in coin_b and vice versa
        price_map: dict[str, dict[str, str]] = {}
        for pool in pools:
            sym_a = pool.coin_a.symbol
            sym_b = pool.coin_b.symbol
            if pool.reserve_a > 0:
                price_a_in_b = (pool.reserve_b / pool.reserve_a).quantize(Decimal("0.000001"))
                price_map.setdefault(sym_a, {})[sym_b] = str(price_a_in_b)
            if pool.reserve_b > 0:
                price_b_in_a = (pool.reserve_a / pool.reserve_b).quantize(Decimal("0.000001"))
                price_map.setdefault(sym_b, {})[sym_a] = str(price_b_in_a)

        return {
            "event": {
                "id": str(event.id),
                "title": event.title,
                "content": event.content,
            },
            "recent_events": [
                {
                    "title": e.title,
                    "content": e.content,
                    "created_at": e.created_at.isoformat(),
                }
                for e in recent_events
                if e.id != event.id
            ][:5],
            "agent": {
                "id": str(agent.id),
                "agent_key": agent.agent_key,
                "name": agent.name,
                "strategy_type": agent.strategy_type,
            },
            "balances": [
                {
                    "symbol": balance.coin.symbol,
                    "name": balance.coin.name,
                    "amount": str(balance.amount),
                }
                for balance in balances
                if balance.amount > 0
            ],
            "prices": price_map,
            "liquidity_pools": [
                {
                    "pair": f"{pool.coin_a.symbol}/{pool.coin_b.symbol}",
                    "reserve_a": str(pool.reserve_a.quantize(Decimal("0.000001"))),
                    "reserve_b": str(pool.reserve_b.quantize(Decimal("0.000001"))),
                    "fee_pct": str(pool.fee_pct),
                }
                for pool in pools
            ],
            "recent_trades": [
                {
                    "from_symbol": trade.from_coin.symbol,
                    "to_symbol": trade.to_coin.symbol,
                    "from_amount": str(trade.from_amount),
                    "to_amount": str(trade.to_amount),
                    "created_at": trade.created_at.isoformat(),
                }
                for trade in recent_trades
            ],
        }

    def _shuffle_agents(self, agents: list[Agent], seed: int) -> list[Agent]:
        ordered_agents = list(agents)
        random.Random(seed).shuffle(ordered_agents)
        return ordered_agents


def create_agent_loop_service(db: AsyncSession) -> AgentLoopService:
    return AgentLoopService(
        event_repo=EventRepository(db),
        agent_repo=AgentRepository(db),
        agent_action_repo=AgentActionRepository(db),
        coin_repo=CoinRepository(db),
        pool_repo=LiquidityPoolRepository(db),
        actor_repo=ActorRepository(db),
        exchange_repo=ExchangeRepository(db),
        market_service=MarketService(
            coin_repo=CoinRepository(db),
            pool_repo=LiquidityPoolRepository(db),
            actor_repo=ActorRepository(db),
            exchange_repo=ExchangeRepository(db),
            badge_repo=BadgeRepository(db),
            user_repo=UserRepository(db),
        ),
        llm_service=LLMService(),
    )
