import unittest
import uuid

from app.services.event_continuity import EventContinuityRecord, plan_event_continuity


class SequenceRandom:
    def __init__(self, values: list[float]) -> None:
        self._values = list(values)

    def random(self) -> float:
        if not self._values:
            raise AssertionError("SequenceRandom ran out of values")
        return self._values.pop(0)


class EventContinuityTests(unittest.TestCase):
    def test_no_history_forces_standalone(self) -> None:
        plan = plan_event_continuity(recent_events=[], rng=SequenceRandom([0.0]))

        self.assertFalse(plan.follow_up_selected)
        self.assertIsNone(plan.anchor_ref)
        self.assertEqual(0, plan.follow_up_streak_after)

    def test_follow_up_uses_weighted_anchor_window(self) -> None:
        first_id = uuid.UUID("b0000000-0000-0000-0000-000000000001")
        second_id = uuid.UUID("b0000000-0000-0000-0000-000000000002")
        recent_events = [
            EventContinuityRecord(
                ref_id=first_id,
                title="Exploit disclosure",
                content="A bridge exploit forced a protocol pause.",
                is_follow_up=False,
                anchor_ref=None,
                follow_up_streak=0,
            ),
            EventContinuityRecord(
                ref_id=second_id,
                title="Patch review",
                content="Core contributors started reviewing an emergency patch.",
                is_follow_up=False,
                anchor_ref=None,
                follow_up_streak=0,
            ),
        ]

        plan = plan_event_continuity(
            recent_events=recent_events,
            rng=SequenceRandom([0.0, 0.8]),
        )

        self.assertTrue(plan.follow_up_selected)
        self.assertEqual(first_id, plan.anchor_ref)
        self.assertEqual(1, plan.follow_up_streak_after)

    def test_previous_streak_cap_forces_standalone(self) -> None:
        recent_events = [
            EventContinuityRecord(
                ref_id=uuid.UUID("b0000000-0000-0000-0000-000000000001"),
                title="Initial outage",
                content="An exchange reported a wallet outage.",
                is_follow_up=False,
                anchor_ref=None,
                follow_up_streak=0,
            ),
            EventContinuityRecord(
                ref_id=uuid.UUID("b0000000-0000-0000-0000-000000000002"),
                title="Incident response",
                content="The same exchange started an incident review.",
                is_follow_up=True,
                anchor_ref=uuid.UUID("b0000000-0000-0000-0000-000000000001"),
                follow_up_streak=1,
            ),
            EventContinuityRecord(
                ref_id=uuid.UUID("b0000000-0000-0000-0000-000000000003"),
                title="Regulator notice",
                content="A regulator requested additional disclosures from the exchange.",
                is_follow_up=True,
                anchor_ref=uuid.UUID("b0000000-0000-0000-0000-000000000002"),
                follow_up_streak=2,
            ),
        ]

        plan = plan_event_continuity(
            recent_events=recent_events,
            rng=SequenceRandom([0.0]),
        )

        self.assertFalse(plan.follow_up_selected)
        self.assertEqual(2, plan.follow_up_streak_before)
        self.assertEqual(0, plan.follow_up_streak_after)


if __name__ == "__main__":
    unittest.main()
