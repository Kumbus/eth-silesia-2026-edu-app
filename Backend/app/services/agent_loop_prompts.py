from __future__ import annotations

import json
from typing import Any

from app.services.prompt_service import PromptService

EVENT_PROMPT_PATH = "agent_loop/event_generation.json"
AGENT_DECISION_PROMPT_PATH = "agent_loop/agent_decision.json"


def render_event_messages(
    *,
    prompt_service: PromptService,
    continuity: dict[str, Any],
    recent_events: list[dict[str, Any]],
    anchor_event: dict[str, Any] | None,
    topic_target: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    prompt = prompt_service.load_json(EVENT_PROMPT_PATH)
    user_template = str(prompt["user_template"]).strip()
    return [
        {
            "role": "system",
            "content": str(prompt["system"]).strip(),
        },
        {
            "role": "user",
            "content": _render_template(
                user_template,
                continuity_json=_dump_json(continuity),
                topic_target_json=_dump_json(topic_target),
                recent_events_json=_dump_json(recent_events),
                anchor_event_json=_dump_json(anchor_event),
            ),
        },
    ]


def render_agent_decision_messages(
    *,
    prompt_service: PromptService,
    agent_persona: str,
    prompt_payload: dict[str, Any],
) -> list[dict[str, str]]:
    prompt = prompt_service.load_json(AGENT_DECISION_PROMPT_PATH)
    system_template = str(prompt["system_template"]).strip()
    user_template = str(prompt["user_template"]).strip()

    return [
        {
            "role": "system",
            "content": _render_template(
                system_template,
                agent_persona=agent_persona.strip(),
            ),
        },
        {
            "role": "user",
            "content": _render_template(
                user_template,
                market_event_json=_dump_json(prompt_payload["market_event"]),
                portfolio_json=_dump_json(prompt_payload["portfolio"]),
                self_history_json=_dump_json(prompt_payload["self_history"]),
                trade_routes_json=_dump_json(prompt_payload["trade_routes"]),
                market_activity_json=_dump_json(prompt_payload["market_activity"]),
                market_state_json=_dump_json(prompt_payload["market_state"]),
            ),
        },
    ]


def _dump_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=True, default=str, separators=(",", ":"))


def _render_template(template: str, **values: str) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered
