import unittest
import uuid
from datetime import UTC, datetime
from typing import Any

from app.models.event import Event
from app.schemas.agent_loop import GeneratedEvent
from app.services.agent_loop_service import AgentLoopService


class SequenceRandom:
    def __init__(self, values: list[float]) -> None:
        self._values = list(values)

    def random(self) -> float:
        if not self._values:
            raise AssertionError("SequenceRandom ran out of values")
        return self._values.pop(0)


class FakeEventRepository:
    def __init__(self, recent_events: list[Event] | None = None) -> None:
        self._recent_events = list(recent_events or [])
        self.created: list[Event] = []

    async def get_recent(self, limit: int = 5) -> list[Event]:
        return self._recent_events[:limit]

    async def create(self, event: Event) -> Event:
        event.id = uuid.UUID(f"00000000-0000-4000-8000-{len(self.created) + 1:012d}")
        event.created_at = datetime(2026, 4, 17, 12, 0, tzinfo=UTC)
        event.updated_at = event.created_at
        self.created.append(event)
        return event


class FakeAgentRepository:
    async def get_all_with_actor(self) -> list[Any]:
        return []


class FakeLLMService:
    def __init__(self) -> None:
        self.generate_event_calls: list[dict[str, Any]] = []

    async def generate_event(
        self,
        *,
        continuity: dict[str, Any],
        recent_events: list[dict[str, Any]],
        anchor_event: dict[str, Any] | None,
        topic_target: dict[str, Any] | None = None,
    ) -> GeneratedEvent:
        self.generate_event_calls.append(
            {
                "continuity": continuity,
                "recent_events": recent_events,
                "anchor_event": anchor_event,
                "topic_target": topic_target,
            }
        )
        return GeneratedEvent(
            title="Generated market event",
            content="A concrete crypto-relevant catalyst changes how agents interpret the market.",
        )


class AgentLoopTopicTargetingTests(unittest.IsolatedAsyncioTestCase):
    async def test_standalone_generation_passes_and_stores_topic_target(self) -> None:
        event_repo = FakeEventRepository()
        llm_service = FakeLLMService()
        service = _service(
            event_repo=event_repo,
            llm_service=llm_service,
            event_continuity_rng=SequenceRandom([]),
            event_topic_rng=SequenceRandom([0.0]),
        )

        result = await service.run_round()

        topic_target = llm_service.generate_event_calls[0]["topic_target"]
        self.assertIsNotNone(topic_target)
        self.assertEqual("security_breach_or_exploit", topic_target["bucket"])
        self.assertEqual("security_breach_or_exploit", event_repo.created[0].topic)
        self.assertNotIn("topic", result.event.model_dump())

    async def test_follow_up_generation_has_no_target_and_inherits_anchor_topic(self) -> None:
        first_event = _event(
            event_id=uuid.UUID("00000000-0000-4000-8000-000000000001"),
            title="Initial wallet event",
            topic="wallets_and_identity",
        )
        second_event = _event(
            event_id=uuid.UUID("00000000-0000-4000-8000-000000000002"),
            title="Second wallet event",
            topic="wallets_and_identity",
        )
        event_repo = FakeEventRepository(recent_events=[second_event, first_event])
        llm_service = FakeLLMService()
        service = _service(
            event_repo=event_repo,
            llm_service=llm_service,
            event_continuity_rng=SequenceRandom([0.0, 0.0]),
            event_topic_rng=SequenceRandom([]),
        )

        await service.run_round()

        self.assertIsNone(llm_service.generate_event_calls[0]["topic_target"])
        anchor_event = llm_service.generate_event_calls[0]["anchor_event"]
        self.assertEqual(str(second_event.id), anchor_event["event_ref"])
        self.assertEqual("wallets_and_identity", event_repo.created[0].topic)


def _service(
    *,
    event_repo: FakeEventRepository,
    llm_service: FakeLLMService,
    event_continuity_rng: SequenceRandom,
    event_topic_rng: SequenceRandom,
) -> AgentLoopService:
    return AgentLoopService(
        event_repo=event_repo,  # type: ignore[arg-type]
        agent_repo=FakeAgentRepository(),  # type: ignore[arg-type]
        agent_action_repo=object(),  # type: ignore[arg-type]
        coin_repo=object(),  # type: ignore[arg-type]
        pool_repo=object(),  # type: ignore[arg-type]
        actor_repo=object(),  # type: ignore[arg-type]
        exchange_repo=object(),  # type: ignore[arg-type]
        market_service=object(),  # type: ignore[arg-type]
        llm_service=llm_service,  # type: ignore[arg-type]
        event_continuity_rng=event_continuity_rng,  # type: ignore[arg-type]
        event_topic_rng=event_topic_rng,  # type: ignore[arg-type]
    )


def _event(*, event_id: uuid.UUID, title: str, topic: str) -> Event:
    event = Event(
        id=event_id,
        title=title,
        content="A previous crypto market event.",
        event_type="news",
        severity=5.0,
        status="active",
        topic=topic,
        is_follow_up=False,
        anchor_event_id=None,
        follow_up_streak=0,
    )
    event.created_at = datetime(2026, 4, 17, 11, 0, tzinfo=UTC)
    event.updated_at = event.created_at
    return event


if __name__ == "__main__":
    unittest.main()
