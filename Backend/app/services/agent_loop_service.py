import random
from typing import Any

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.websockets.manager import manager
from app.core.exceptions import BadRequestError, NotFoundError, ServiceUnavailableError
from app.models.agent import Agent, AgentAction
from app.models.event import Event
from app.repositories.agent_repository import (
    AgentActionRepository,
    AgentRepository,
    EventRepository,
)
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
from app.services.agent_decision_validation import validate_agent_decision_for_context
from app.services.agent_personas import resolve_agent_persona
from app.services.agent_prompt_context import (
    build_agent_prompt_context,
    build_available_pairs_from_pools,
)
from app.services.event_continuity import (
    EventContinuityPlan,
    EventContinuityRecord,
    event_to_continuity_record,
    plan_event_continuity,
    resolve_anchor_event,
    serialize_recent_events_for_prompt,
)
from app.services.event_topics import select_event_topic_target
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
        event_continuity_rng: random.Random | None = None,
        event_topic_rng: random.Random | None = None,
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
        self._event_continuity_rng = event_continuity_rng or random.Random()
        self._event_topic_rng = event_topic_rng or random.Random()

    async def run_round(self) -> AgentLoopRoundOut:
        recent_events = await self._load_recent_events_for_generation()
        continuity_plan = plan_event_continuity(
            recent_events=recent_events,
            rng=self._event_continuity_rng,
        )
        topic_target = None
        if not continuity_plan.follow_up_selected:
            topic_target = select_event_topic_target(
                recent_events=recent_events,
                rng=self._event_topic_rng,
            )
        anchor_event = resolve_anchor_event(
            recent_events=recent_events,
            anchor_ref=continuity_plan.anchor_ref,
        )
        generated_event = await self._llm_service.generate_event(
            continuity=continuity_plan.to_prompt_payload(),
            recent_events=serialize_recent_events_for_prompt(recent_events),
            anchor_event=anchor_event,
            topic_target=topic_target,
        )
        event = await self._create_event(
            generated_event,
            continuity_plan,
            topic=_resolve_generated_event_topic(
                topic_target=topic_target,
                continuity_plan=continuity_plan,
                recent_events=recent_events,
            ),
        )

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

    async def _create_event(
        self,
        generated_event: GeneratedEvent,
        continuity_plan: EventContinuityPlan,
        topic: str | None = None,
    ) -> Event:
        event = Event(
            title=generated_event.title,
            content=generated_event.content,
            event_type="news",
            severity=5.0,
            status="active",
            topic=topic,
            is_follow_up=continuity_plan.follow_up_selected,
            anchor_event_id=continuity_plan.anchor_ref,
            follow_up_streak=continuity_plan.follow_up_streak_after,
        )
        return await self._event_repo.create(event)

    async def _run_agent_turn(self, *, agent: Agent, event: Event) -> AgentLoopActionOut:
        try:
            prompt_payload = await self._build_agent_context(agent=agent, event=event)
            decision = await self._llm_service.ask_agent_decision(
                agent_persona=resolve_agent_persona(
                    agent_key=agent.agent_key,
                    fallback_persona=agent.system_prompt,
                ),
                prompt_payload=prompt_payload,
            )
        except (ServiceUnavailableError, ValidationError, ValueError) as exc:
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

        return await self._execute_swap_decision(
            agent=agent,
            event=event,
            decision=decision,
            prompt_payload=prompt_payload,
        )

    async def _execute_swap_decision(
        self,
        *,
        agent: Agent,
        event: Event,
        decision: AgentDecision,
        prompt_payload: dict[str, Any],
    ) -> AgentLoopActionOut:
        if not isinstance(decision, SwapDecision):
            raise BadRequestError("Unsupported agent decision type")

        validation = validate_agent_decision_for_context(
            decision,
            balances=prompt_payload["portfolio"]["balances"],
            available_pairs=prompt_payload["trade_routes"]["available_pairs"],
            known_symbols=prompt_payload["portfolio"]["known_symbols"],
        )
        if not validation.is_valid:
            return await self._record_rejected_action(
                agent=agent,
                event=event,
                decision=decision,
                error=validation.error_detail or "Invalid swap decision.",
            )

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
                    from_amount=validation.amount or decision.amount,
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
        recent_actions = await self._agent_action_repo.get_recent_executed_for_agent(
            agent.id,
            limit=5,
        )
        pools = await self._pool_repo.get_all_with_coins()
        available_pairs = build_available_pairs_from_pools(pools)
        recent_trades = await self._exchange_repo.get_all(limit=5)

        return build_agent_prompt_context(
            event=event,
            balances=balances,
            recent_actions=recent_actions,
            available_pairs=available_pairs,
            recent_trades=recent_trades,
            pools=pools,
        )

    async def _load_recent_events_for_generation(self) -> list[EventContinuityRecord]:
        recent_events = await self._event_repo.get_recent(limit=3)
        return [
            event_to_continuity_record(event)
            for event in reversed(recent_events)
        ]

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


def _resolve_generated_event_topic(
    *,
    topic_target: dict[str, Any] | None,
    continuity_plan: EventContinuityPlan,
    recent_events: list[EventContinuityRecord],
) -> str | None:
    if topic_target is not None:
        bucket = topic_target.get("bucket")
        return bucket if isinstance(bucket, str) else None

    if continuity_plan.anchor_ref is None:
        return None

    for event in recent_events:
        if event.ref_id == continuity_plan.anchor_ref:
            return event.topic

    return None
