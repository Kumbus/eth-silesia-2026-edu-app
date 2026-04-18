import unittest
import uuid

from app.services.event_continuity import EventContinuityRecord
from app.services.event_topics import (
    EVENT_TOPIC_BASE_PRIORS,
    EVENT_TOPIC_DESCRIPTIONS,
    TARGETABLE_EVENT_TOPICS,
    build_topic_target_payload,
    select_event_topic_target,
)


class SequenceRandom:
    def __init__(self, values: list[float]) -> None:
        self._values = list(values)

    def random(self) -> float:
        if not self._values:
            raise AssertionError("SequenceRandom ran out of values")
        return self._values.pop(0)


class EventTopicTests(unittest.TestCase):
    def test_topic_policy_covers_all_targetable_topics(self) -> None:
        self.assertEqual(20, len(TARGETABLE_EVENT_TOPICS))
        self.assertNotIn("other", TARGETABLE_EVENT_TOPICS)
        self.assertIn("disasters_and_infrastructure_shocks", TARGETABLE_EVENT_TOPICS)
        self.assertEqual(set(TARGETABLE_EVENT_TOPICS), set(EVENT_TOPIC_DESCRIPTIONS))
        self.assertEqual(set(TARGETABLE_EVENT_TOPICS), set(EVENT_TOPIC_BASE_PRIORS))
        self.assertTrue(all(weight > 0 for weight in EVENT_TOPIC_BASE_PRIORS.values()))
        self.assertIn(
            "physical infrastructure disruptions affecting crypto infrastructure",
            EVENT_TOPIC_DESCRIPTIONS["disasters_and_infrastructure_shocks"],
        )

    def test_build_topic_target_payload_includes_bucket_and_description(self) -> None:
        payload = build_topic_target_payload("disasters_and_infrastructure_shocks")

        self.assertEqual("disasters_and_infrastructure_shocks", payload["bucket"])
        self.assertIn("power-grid failures", payload["description"])

    def test_weighted_selection_is_deterministic_with_sequence_rng(self) -> None:
        payload = select_event_topic_target([], rng=SequenceRandom([0.0]))

        self.assertEqual("security_breach_or_exploit", payload["bucket"])

    def test_recent_and_overused_topics_are_penalized_not_forbidden(self) -> None:
        seen_id = uuid.UUID("b0000000-0000-0000-0000-000000000001")
        recent_events = [
            EventContinuityRecord(
                ref_id=seen_id,
                title="Bridge incident",
                content="A bridge incident disrupted transfers.",
                is_follow_up=False,
                anchor_ref=None,
                follow_up_streak=0,
                topic="security_breach_or_exploit",
            )
        ]

        first_payload = select_event_topic_target(recent_events, rng=SequenceRandom([0.0]))
        last_payload = select_event_topic_target(recent_events, rng=SequenceRandom([0.999]))

        self.assertEqual("security_breach_or_exploit", first_payload["bucket"])
        self.assertEqual("disasters_and_infrastructure_shocks", last_payload["bucket"])


if __name__ == "__main__":
    unittest.main()
