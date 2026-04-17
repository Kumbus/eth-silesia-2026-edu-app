from __future__ import annotations

import asyncio
import json
from pathlib import Path

from app.evals.pipeline import (
    build_synthetic_prompt_context,
    run_agent_action_eval,
    run_all_evals,
    run_events_eval,
)


def test_events_eval_writes_prompt_and_policy_artifact(tmp_path: Path) -> None:
    artifact_path = asyncio.run(run_events_eval(output_root=tmp_path, count=4, seed=20260412))

    artifact = _read_json(artifact_path)
    assert artifact["stage"] == "events"
    assert artifact["provider"] == "fixture"
    assert artifact["continuity_policy"] == {
        "window_size": 3,
        "follow_up_probability": 0.25,
        "anchor_distribution": {
            "t_minus_1": 0.7,
            "t_minus_2": 0.2,
            "t_minus_3": 0.1,
        },
        "max_consecutive_follow_ups": 2,
    }
    assert "<continuity>" in artifact["prompts"]["generation"]["user_template"]
    assert len(artifact["samples"]) == 4
    assert artifact["aggregate"]["sample_count"] == 4
    assert artifact["aggregate"]["passed_count"] >= 1


def test_agent_action_eval_renders_compact_samples_and_validation(tmp_path: Path) -> None:
    events_path = asyncio.run(run_events_eval(output_root=tmp_path, count=2, seed=7))
    artifact_path = asyncio.run(
        run_agent_action_eval(output_root=tmp_path, input_path=events_path, count=2)
    )

    artifact = _read_json(artifact_path)
    assert artifact["stage"] == "agent_action"
    assert artifact["source_run"]["run_id"] == "001"
    assert len(artifact["samples"]) == 6

    sample = artifact["samples"][0]
    assert set(sample["input"]) == {"agent_key", "selected_event"}
    assert sample["validation"]["is_valid"] is True
    rendered_user_message = sample["messages"][1]["content"]
    assert "<market_event>" in rendered_user_message
    assert "<portfolio>" in rendered_user_message
    assert "<trade_routes>" in rendered_user_message


def test_run_all_chains_persona_eval(tmp_path: Path) -> None:
    paths = asyncio.run(run_all_evals(output_root=tmp_path, count=2, seed=11))

    assert [path.parent.name for path in paths] == ["events", "agent_action", "personas"]
    personas = _read_json(paths[-1])
    assert personas["stage"] == "personas"
    assert personas["source_run"]["stage"] == "agent_action"
    assert personas["prompts"]["generation"]["system_prompt"]
    assert personas["aggregate"]["sample_count"] == 6


def test_synthetic_context_matches_runtime_prompt_sections() -> None:
    context = build_synthetic_prompt_context(
        selected_event={
            "title": "Ethereum upgrade rehearsal clears final testnet",
            "content": "Ethereum contributors complete a final upgrade rehearsal.",
        },
        agent_key="balanced",
    )

    assert list(context) == [
        "market_event",
        "portfolio",
        "self_history",
        "trade_routes",
        "market_activity",
        "market_state",
    ]
    assert "ETH" in context["portfolio"]["known_symbols"]
    assert context["trade_routes"]["available_pairs"]


def _read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

