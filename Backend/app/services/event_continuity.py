from __future__ import annotations

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from app.models.event import Event

EVENT_CONTINUITY_WINDOW_SIZE = 3
EVENT_FOLLOW_UP_PROBABILITY = 0.25
EVENT_ANCHOR_WEIGHTS = (0.70, 0.20, 0.10)
EVENT_MAX_CONSECUTIVE_FOLLOW_UPS = 2


@dataclass(frozen=True)
class EventContinuityRecord:
    ref_id: uuid.UUID
    title: str
    content: str
    is_follow_up: bool
    anchor_ref: uuid.UUID | None
    follow_up_streak: int
    topic: str | None = None


@dataclass(frozen=True)
class EventContinuityPlan:
    recent_ref_ids: tuple[uuid.UUID, ...]
    follow_up_selected: bool
    anchor_ref: uuid.UUID | None
    follow_up_streak_before: int
    follow_up_streak_after: int

    def to_prompt_payload(self) -> dict[str, Any]:
        return {
            "follow_up_selected": self.follow_up_selected,
            "anchor_event_ref": str(self.anchor_ref) if self.anchor_ref is not None else None,
        }


def plan_event_continuity(
    *,
    recent_events: Sequence[EventContinuityRecord],
    rng: Any,
) -> EventContinuityPlan:
    window = list(recent_events)[-EVENT_CONTINUITY_WINDOW_SIZE:]
    recent_ref_ids = tuple(event.ref_id for event in window)
    previous_streak = window[-1].follow_up_streak if window else 0

    if not window or previous_streak >= EVENT_MAX_CONSECUTIVE_FOLLOW_UPS:
        return EventContinuityPlan(
            recent_ref_ids=recent_ref_ids,
            follow_up_selected=False,
            anchor_ref=None,
            follow_up_streak_before=previous_streak,
            follow_up_streak_after=0,
        )

    if float(rng.random()) >= EVENT_FOLLOW_UP_PROBABILITY:
        return EventContinuityPlan(
            recent_ref_ids=recent_ref_ids,
            follow_up_selected=False,
            anchor_ref=None,
            follow_up_streak_before=previous_streak,
            follow_up_streak_after=0,
        )

    anchor_event = _choose_anchor_event(window=window, rng=rng)
    return EventContinuityPlan(
        recent_ref_ids=recent_ref_ids,
        follow_up_selected=True,
        anchor_ref=anchor_event.ref_id,
        follow_up_streak_before=previous_streak,
        follow_up_streak_after=previous_streak + 1 if previous_streak else 1,
    )


def event_to_continuity_record(event: Event) -> EventContinuityRecord:
    return EventContinuityRecord(
        ref_id=event.id,
        title=event.title,
        content=event.content,
        is_follow_up=event.is_follow_up,
        anchor_ref=event.anchor_event_id,
        follow_up_streak=event.follow_up_streak,
        topic=event.topic,
    )


def serialize_recent_events_for_prompt(
    recent_events: Sequence[EventContinuityRecord],
) -> list[dict[str, str]]:
    return [
        {
            "event_ref": str(event.ref_id),
            "title": event.title,
            "content": event.content,
        }
        for event in list(recent_events)[-EVENT_CONTINUITY_WINDOW_SIZE:]
    ]


def resolve_anchor_event(
    *,
    recent_events: Sequence[EventContinuityRecord],
    anchor_ref: uuid.UUID | None,
) -> dict[str, str] | None:
    if anchor_ref is None:
        return None

    for event in recent_events:
        if event.ref_id == anchor_ref:
            return {
                "event_ref": str(event.ref_id),
                "title": event.title,
                "content": event.content,
            }

    return None


def _choose_anchor_event(
    *,
    window: Sequence[EventContinuityRecord],
    rng: Any,
) -> EventContinuityRecord:
    weighted_candidates: list[tuple[EventContinuityRecord, float]] = []
    for event, weight in zip(reversed(window), EVENT_ANCHOR_WEIGHTS, strict=False):
        weighted_candidates.append((event, weight))

    total_weight = sum(weight for _, weight in weighted_candidates)
    threshold = float(rng.random()) * total_weight
    cumulative = 0.0

    for event, weight in weighted_candidates:
        cumulative += weight
        if threshold <= cumulative:
            return event

    return weighted_candidates[-1][0]
