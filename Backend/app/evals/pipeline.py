from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

import httpx
from pydantic import ValidationError

from app.schemas.agent_loop import (
    AGENT_DECISION_SCHEMA,
    GENERATED_EVENT_SCHEMA,
    AgentDecision,
    GeneratedEvent,
    HoldDecision,
    SwapDecision,
    validate_agent_decision,
    validate_generated_event,
)
from app.services.agent_decision_validation import validate_agent_decision_for_context
from app.services.agent_loop_prompts import (
    AGENT_DECISION_PROMPT_PATH,
    EVENT_PROMPT_PATH,
    render_agent_decision_messages,
    render_event_messages,
)
from app.services.agent_personas import get_persona_snapshot, resolve_agent_persona
from app.services.event_continuity import (
    EVENT_ANCHOR_WEIGHTS,
    EVENT_CONTINUITY_WINDOW_SIZE,
    EVENT_FOLLOW_UP_PROBABILITY,
    EVENT_MAX_CONSECUTIVE_FOLLOW_UPS,
    EventContinuityRecord,
    plan_event_continuity,
    resolve_anchor_event,
    serialize_recent_events_for_prompt,
)
from app.services.prompt_service import PromptService

EvalProvider = Literal["fixture", "openai-compatible"]

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_ROOT = BACKEND_ROOT / "eval_runs"
DEFAULT_PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"
EVENT_GENERATION_TEMPERATURE = 0.6
AGENT_DECISION_TEMPERATURE = 0.35

EVENT_JUDGE_PROMPT = {
    "system": (
        "You are judging market-event prompt outputs. Score whether the event is a "
        "single concrete catalyst, actionable by trading agents, coherent with the "
        "requested continuity mode, and free from instructions or endpoint references."
    ),
    "user_template": (
        "Return JSON with score, passed, and notes for this generated event:\n"
        "<event>{{event_json}}</event>\n"
        "<continuity>{{continuity_json}}</continuity>"
    ),
}
AGENT_ACTION_JUDGE_PROMPT = {
    "system": (
        "You are judging agent decisions. Score whether the decision is executable, "
        "uses only available context, and matches the declared persona."
    ),
    "user_template": (
        "Return JSON with score, passed, and notes for this decision:\n"
        "<agent>{{agent_key}}</agent>\n"
        "<event>{{event_json}}</event>\n"
        "<decision>{{decision_json}}</decision>\n"
        "<validation>{{validation_json}}</validation>"
    ),
}
PERSONA_JUDGE_PROMPT = {
    "system": (
        "You are judging persona alignment across already generated agent decisions. "
        "Score save agents for caution, risk agents for upside seeking, and balanced "
        "agents for moderate risk-adjusted behavior."
    ),
    "user_template": (
        "Return JSON with persona_alignment, score, and notes for this sample:\n"
        "<agent>{{agent_key}}</agent>\n"
        "<event>{{event_json}}</event>\n"
        "<decision>{{decision_json}}</decision>"
    ),
}

TOPIC_PRIORS: dict[str, float] = {
    "protocol_upgrade": 1.2,
    "liquidity_rotation": 1.1,
    "stablecoin_pressure": 1.0,
    "security_incident": 0.9,
    "governance_shift": 0.8,
    "macro_shock": 0.7,
}

SEED_EVENTS: tuple[EventContinuityRecord, ...] = (
    EventContinuityRecord(
        ref_id=uuid.UUID("00000000-0000-4000-8000-000000000001"),
        title="ETH validators approve fee-market tune-up",
        content=(
            "Ethereum validators coordinate around a small fee-market tune-up, "
            "improving execution predictability without changing staking rewards."
        ),
        is_follow_up=False,
        anchor_ref=None,
        follow_up_streak=0,
    ),
    EventContinuityRecord(
        ref_id=uuid.UUID("00000000-0000-4000-8000-000000000002"),
        title="Stable pools absorb a wave of defensive flow",
        content=(
            "Stablecoin pools receive a wave of defensive deposits after traders "
            "trim volatile exposure before a macro data release."
        ),
        is_follow_up=False,
        anchor_ref=None,
        follow_up_streak=0,
    ),
    EventContinuityRecord(
        ref_id=uuid.UUID("00000000-0000-4000-8000-000000000003"),
        title="SOL app revenue jumps after wallet campaign",
        content=(
            "Solana application revenue rises after a wallet campaign brings new "
            "users into on-chain consumer apps and raises short-term risk appetite."
        ),
        is_follow_up=False,
        anchor_ref=None,
        follow_up_streak=0,
    ),
)

SYNTHETIC_PROFILES: dict[str, dict[str, Any]] = {
    "save": {
        "name": "Save Agent",
        "description": "Capital-preservation profile with large stablecoin reserves.",
        "balances": [
            {"symbol": "USDC", "name": "USD Coin", "amount": "1600"},
            {"symbol": "ETH", "name": "Ether", "amount": "0.7"},
            {"symbol": "SOL", "name": "Solana", "amount": "8"},
        ],
        "recent_actions": [
            {
                "action_id": "save-001",
                "decision_type": "hold",
                "status": "executed",
                "reason": "Signal was mixed and defensive reserves were already high.",
                "exchange_id": None,
                "created_at": "2026-04-15T10:00:00+00:00",
            }
        ],
    },
    "risk": {
        "name": "Risk Agent",
        "description": "Upside-seeking profile willing to rotate out of stables.",
        "balances": [
            {"symbol": "USDC", "name": "USD Coin", "amount": "1100"},
            {"symbol": "ETH", "name": "Ether", "amount": "1.2"},
            {"symbol": "SOL", "name": "Solana", "amount": "18"},
        ],
        "recent_actions": [
            {
                "action_id": "risk-001",
                "decision_type": "swap",
                "status": "executed",
                "reason": "Rotated into upside after a constructive adoption signal.",
                "exchange_id": "exchange-risk-001",
                "created_at": "2026-04-15T10:03:00+00:00",
            }
        ],
    },
    "balanced": {
        "name": "Balanced Agent",
        "description": "Moderate profile with both stable reserves and volatile exposure.",
        "balances": [
            {"symbol": "USDC", "name": "USD Coin", "amount": "1300"},
            {"symbol": "ETH", "name": "Ether", "amount": "0.95"},
            {"symbol": "SOL", "name": "Solana", "amount": "12"},
        ],
        "recent_actions": [
            {
                "action_id": "balanced-001",
                "decision_type": "hold",
                "status": "executed",
                "reason": "Held while waiting for a catalyst with clearer execution edge.",
                "exchange_id": None,
                "created_at": "2026-04-15T10:06:00+00:00",
            }
        ],
    },
}

SYNTHETIC_AVAILABLE_PAIRS: list[dict[str, str]] = [
    {"from_symbol": "ETH", "to_symbol": "USDC"},
    {"from_symbol": "USDC", "to_symbol": "ETH"},
    {"from_symbol": "SOL", "to_symbol": "USDC"},
    {"from_symbol": "USDC", "to_symbol": "SOL"},
    {"from_symbol": "ETH", "to_symbol": "SOL"},
    {"from_symbol": "SOL", "to_symbol": "ETH"},
]
SYNTHETIC_RECENT_TRADES: list[dict[str, str]] = [
    {
        "exchange_id": "exchange-001",
        "actor_id": "market-maker",
        "from_symbol": "USDC",
        "to_symbol": "ETH",
        "from_amount": "500",
        "to_amount": "0.18",
        "fee_amount": "1.5",
        "created_at": "2026-04-15T10:04:00+00:00",
    },
    {
        "exchange_id": "exchange-002",
        "actor_id": "market-maker",
        "from_symbol": "SOL",
        "to_symbol": "USDC",
        "from_amount": "5",
        "to_amount": "735",
        "fee_amount": "2.2",
        "created_at": "2026-04-15T10:08:00+00:00",
    },
]
SYNTHETIC_POOLS: list[dict[str, str]] = [
    {
        "pool_id": "pool-eth-usdc",
        "coin_a_symbol": "ETH",
        "coin_b_symbol": "USDC",
        "reserve_a": "800",
        "reserve_b": "2400000",
        "fee_pct": "0.003",
    },
    {
        "pool_id": "pool-sol-usdc",
        "coin_a_symbol": "SOL",
        "coin_b_symbol": "USDC",
        "reserve_a": "18000",
        "reserve_b": "2700000",
        "fee_pct": "0.003",
    },
    {
        "pool_id": "pool-eth-sol",
        "coin_a_symbol": "ETH",
        "coin_b_symbol": "SOL",
        "reserve_a": "250",
        "reserve_b": "5000",
        "fee_pct": "0.003",
    },
]


@dataclass(frozen=True)
class EvalLLMConfig:
    base_url: str
    api_key: str
    event_model: str
    agent_model: str
    timeout_seconds: float


class EvalLLMClient:
    def __init__(self, config: EvalLLMConfig) -> None:
        self._config = config

    async def structured_chat(
        self,
        *,
        model_name: str,
        schema_name: str,
        schema: dict[str, Any],
        messages: list[dict[str, str]],
        temperature: float,
    ) -> dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self._config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": False,
                    "schema": _strip_schema(schema),
                },
            },
        }
        async with httpx.AsyncClient(timeout=self._config.timeout_seconds) as client:
            response = await client.post(
                f"{self._config.base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()

        data = response.json()
        content = data["choices"][0]["message"].get("content", "")
        if isinstance(content, dict):
            return content
        if not isinstance(content, str):
            raise ValueError(f"{schema_name} response content was not text or JSON.")
        return _extract_json(content, schema_name)


async def run_events_eval(
    *,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    prompts_dir: Path = DEFAULT_PROMPTS_DIR,
    count: int = 10,
    seed: int = 20260412,
    provider: EvalProvider = "fixture",
    llm_config: EvalLLMConfig | None = None,
) -> Path:
    prompt_service = PromptService(prompts_dir)
    run_path = _next_artifact_path(output_root / "events")
    run_id = run_path.stem
    rng = random.Random(seed)
    client = _build_client(provider=provider, llm_config=llm_config)
    recent_records = list(SEED_EVENTS)
    used_topics: list[str] = []
    samples: list[dict[str, Any]] = []

    for index in range(count):
        continuity = plan_event_continuity(recent_events=recent_records, rng=rng)
        recent_prompt = serialize_recent_events_for_prompt(recent_records)
        anchor_event = resolve_anchor_event(
            recent_events=recent_records,
            anchor_ref=continuity.anchor_ref,
        )
        topic_target = (
            None
            if continuity.follow_up_selected
            else _select_topic_target(rng=rng, index=index, used_topics=used_topics)
        )
        if topic_target is not None:
            used_topics.append(str(topic_target["topic"]))

        generation_messages = render_event_messages(
            prompt_service=prompt_service,
            continuity=continuity.to_prompt_payload(),
            recent_events=recent_prompt,
            anchor_event=anchor_event,
            topic_target=topic_target,
        )
        payload = await _generate_event_payload(
            provider=provider,
            client=client,
            llm_config=llm_config,
            generation_messages=generation_messages,
            continuity_selected=continuity.follow_up_selected,
            anchor_event=anchor_event,
            topic_target=topic_target,
            index=index,
        )
        event = validate_generated_event(payload)
        event_ref = uuid.uuid5(uuid.NAMESPACE_URL, f"event-agent-eval:{run_id}:event:{index}")
        event_record = EventContinuityRecord(
            ref_id=event_ref,
            title=event.title,
            content=event.content,
            is_follow_up=continuity.follow_up_selected,
            anchor_ref=continuity.anchor_ref,
            follow_up_streak=continuity.follow_up_streak_after,
        )
        recent_records.append(event_record)

        samples.append(
            {
                "sample_id": f"event-{index + 1:03d}",
                "input": {
                    "continuity": continuity.to_prompt_payload(),
                    "topic_target": topic_target,
                    "recent_events": recent_prompt,
                    "anchor_event": anchor_event,
                },
                "messages": generation_messages,
                "parsed_response": event.model_dump(mode="json"),
                "judgement": _judge_event_sample(
                    event=event,
                    continuity_selected=continuity.follow_up_selected,
                    anchor_event=anchor_event,
                ),
            }
        )

    artifact = {
        "schema_version": 1,
        "stage": "events",
        "run_id": run_id,
        "created_at": _utc_now(),
        "provider": provider,
        "models": {"event": _model_name(llm_config.event_model if llm_config else "")},
        "temperatures": {"generation": EVENT_GENERATION_TEMPERATURE},
        "continuity_policy": _continuity_policy_snapshot(),
        "topic_target_policy": _topic_target_policy_snapshot(),
        "prompts": {
            "generation": _event_generation_prompt_snapshot(prompt_service),
            "judge": EVENT_JUDGE_PROMPT,
        },
        "aggregate": _aggregate_judgements(sample["judgement"] for sample in samples),
        "samples": samples,
    }
    _write_artifact(run_path, artifact)
    return run_path


async def run_agent_action_eval(
    *,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    prompts_dir: Path = DEFAULT_PROMPTS_DIR,
    input_path: Path | None = None,
    count: int | None = None,
    provider: EvalProvider = "fixture",
    llm_config: EvalLLMConfig | None = None,
) -> Path:
    prompt_service = PromptService(prompts_dir)
    upstream_path = input_path or _latest_artifact_path(output_root / "events")
    upstream = _read_artifact(upstream_path)
    selected_event_samples = _select_samples(upstream["samples"], count=count)
    client = _build_client(provider=provider, llm_config=llm_config)
    run_path = _next_artifact_path(output_root / "agent_action")
    samples: list[dict[str, Any]] = []

    for event_index, event_sample in enumerate(selected_event_samples):
        selected_event = _extract_event_payload(event_sample)
        for agent_key, profile in SYNTHETIC_PROFILES.items():
            prompt_payload = build_synthetic_prompt_context(
                selected_event=selected_event,
                agent_key=agent_key,
            )
            persona = resolve_agent_persona(
                agent_key=agent_key,
                fallback_persona=profile.get("description"),
            )
            generation_messages = render_agent_decision_messages(
                prompt_service=prompt_service,
                agent_persona=persona,
                prompt_payload=prompt_payload,
            )
            decision_payload = await _generate_agent_decision_payload(
                provider=provider,
                client=client,
                llm_config=llm_config,
                generation_messages=generation_messages,
                selected_event=selected_event,
                agent_key=agent_key,
            )
            decision = validate_agent_decision(decision_payload)
            validation = _validate_decision_for_prompt_context(
                decision=decision,
                prompt_payload=prompt_payload,
            )
            judgement = _judge_agent_action_sample(
                agent_key=agent_key,
                selected_event=selected_event,
                decision=decision,
                validation=validation,
            )
            samples.append(
                {
                    "sample_id": f"agent-action-{event_index + 1:03d}-{agent_key}",
                    "input": {
                        "agent_key": agent_key,
                        "selected_event": selected_event,
                    },
                    "messages": generation_messages,
                    "parsed_response": _decision_to_json(decision),
                    "validation": validation,
                    "judgement": judgement,
                }
            )

    artifact = {
        "schema_version": 1,
        "stage": "agent_action",
        "run_id": run_path.stem,
        "created_at": _utc_now(),
        "provider": provider,
        "source_run": {
            "stage": upstream["stage"],
            "run_id": upstream["run_id"],
            "path": str(upstream_path),
        },
        "models": {"agent": _model_name(llm_config.agent_model if llm_config else "")},
        "temperatures": {"generation": AGENT_DECISION_TEMPERATURE},
        "prompts": {
            "generation": _agent_generation_prompt_snapshot(prompt_service),
            "judge": AGENT_ACTION_JUDGE_PROMPT,
        },
        "synthetic_profiles": _profile_snapshot(),
        "aggregate": _aggregate_judgements(sample["judgement"] for sample in samples),
        "samples": samples,
    }
    _write_artifact(run_path, artifact)
    return run_path


async def run_persona_eval(
    *,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    input_path: Path | None = None,
    count: int | None = None,
) -> Path:
    upstream_path = input_path or _latest_artifact_path(output_root / "agent_action")
    upstream = _read_artifact(upstream_path)
    selected_samples = _select_samples(upstream["samples"], count=count)
    run_path = _next_artifact_path(output_root / "personas")

    samples = []
    for sample in selected_samples:
        agent_key = str(sample["input"]["agent_key"])
        selected_event = dict(sample["input"]["selected_event"])
        decision = validate_agent_decision(sample["parsed_response"])
        judgement = _judge_persona_sample(
            agent_key=agent_key,
            selected_event=selected_event,
            decision=decision,
        )
        samples.append(
            {
                "sample_id": f"persona-{sample['sample_id']}",
                "input": {
                    "agent_key": agent_key,
                    "selected_event": selected_event,
                },
                "parsed_response": _decision_to_json(decision),
                "judgement": judgement,
            }
        )

    upstream_generation = upstream["prompts"]["generation"]
    artifact = {
        "schema_version": 1,
        "stage": "personas",
        "run_id": run_path.stem,
        "created_at": _utc_now(),
        "source_run": {
            "stage": upstream["stage"],
            "run_id": upstream["run_id"],
            "path": str(upstream_path),
        },
        "prompts": {
            "generation": {
                "system_prompt": upstream_generation["system_template"],
                "user_template": upstream_generation["user_template"],
            },
            "judge": PERSONA_JUDGE_PROMPT,
        },
        "persona_snapshot": get_persona_snapshot(),
        "aggregate": _aggregate_judgements(sample["judgement"] for sample in samples),
        "samples": samples,
    }
    _write_artifact(run_path, artifact)
    return run_path


async def run_all_evals(
    *,
    output_root: Path = DEFAULT_OUTPUT_ROOT,
    prompts_dir: Path = DEFAULT_PROMPTS_DIR,
    count: int = 10,
    seed: int = 20260412,
    provider: EvalProvider = "fixture",
    llm_config: EvalLLMConfig | None = None,
) -> list[Path]:
    events_path = await run_events_eval(
        output_root=output_root,
        prompts_dir=prompts_dir,
        count=count,
        seed=seed,
        provider=provider,
        llm_config=llm_config,
    )
    agent_action_path = await run_agent_action_eval(
        output_root=output_root,
        prompts_dir=prompts_dir,
        input_path=events_path,
        count=count,
        provider=provider,
        llm_config=llm_config,
    )
    personas_path = await run_persona_eval(
        output_root=output_root,
        input_path=agent_action_path,
        count=None,
    )
    return [events_path, agent_action_path, personas_path]


def build_synthetic_prompt_context(
    *,
    selected_event: dict[str, Any],
    agent_key: str,
) -> dict[str, Any]:
    profile = SYNTHETIC_PROFILES[agent_key]
    balances = list(profile["balances"])
    known_symbols = sorted(
        {
            *(row["symbol"] for row in balances),
            *(row["from_symbol"] for row in SYNTHETIC_AVAILABLE_PAIRS),
            *(row["to_symbol"] for row in SYNTHETIC_AVAILABLE_PAIRS),
        }
    )
    return {
        "market_event": {
            "title": selected_event["title"],
            "content": selected_event["content"],
        },
        "portfolio": {
            "balances": balances,
            "known_symbols": known_symbols,
        },
        "self_history": {
            "recent_actions": list(profile["recent_actions"]),
        },
        "trade_routes": {
            "available_pairs": list(SYNTHETIC_AVAILABLE_PAIRS),
        },
        "market_activity": {
            "recent_trades": list(SYNTHETIC_RECENT_TRADES),
        },
        "market_state": {
            "pools": list(SYNTHETIC_POOLS),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        asyncio.run(_run_from_args(args))
    except (FileNotFoundError, ValidationError, ValueError, httpx.HTTPError) as exc:
        parser.exit(1, f"event-agent eval failed: {exc}\n")
    return 0


async def _run_from_args(args: argparse.Namespace) -> None:
    output_root = Path(args.output_dir)
    prompts_dir = Path(args.prompts_dir)
    llm_config = _llm_config_from_args(args)
    provider = args.provider

    if args.command == "events":
        path = await run_events_eval(
            output_root=output_root,
            prompts_dir=prompts_dir,
            count=args.count,
            seed=args.seed,
            provider=provider,
            llm_config=llm_config,
        )
        print(path)
    elif args.command == "agent-action":
        path = await run_agent_action_eval(
            output_root=output_root,
            prompts_dir=prompts_dir,
            input_path=Path(args.input) if args.input else None,
            count=args.count,
            provider=provider,
            llm_config=llm_config,
        )
        print(path)
    elif args.command == "personas":
        path = await run_persona_eval(
            output_root=output_root,
            input_path=Path(args.input) if args.input else None,
            count=args.count,
        )
        print(path)
    elif args.command == "run-all":
        paths = await run_all_evals(
            output_root=output_root,
            prompts_dir=prompts_dir,
            count=args.count,
            seed=args.seed,
            provider=provider,
            llm_config=llm_config,
        )
        for path in paths:
            print(path)
    else:
        raise ValueError(f"Unknown eval command: {args.command}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run offline event-agent prompt evals.")
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_ROOT),
        help="Artifact root. Defaults to Backend/eval_runs.",
    )
    parser.add_argument(
        "--prompts-dir",
        default=str(DEFAULT_PROMPTS_DIR),
        help="Prompt directory. Defaults to Backend/app/prompts.",
    )
    parser.add_argument(
        "--provider",
        choices=["fixture", "openai-compatible"],
        default="fixture",
        help="fixture is deterministic and offline; openai-compatible calls an LLM endpoint.",
    )
    parser.add_argument("--base-url", default=os.getenv("LLM_BASE_URL", "http://127.0.0.1:1234/v1"))
    parser.add_argument("--api-key", default=os.getenv("LLM_API_KEY", ""))
    parser.add_argument("--event-model", default=os.getenv("LLM_EVENT_MODEL", ""))
    parser.add_argument("--agent-model", default=os.getenv("LLM_AGENT_MODEL", ""))
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=float(os.getenv("LLM_TIMEOUT_SECONDS", "180")),
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    events = subparsers.add_parser("events", help="Generate and judge market events.")
    events.add_argument("--count", type=int, default=10)
    events.add_argument("--seed", type=int, default=20260412)

    agent_action = subparsers.add_parser(
        "agent-action",
        help="Generate and judge decisions for synthetic agents.",
    )
    agent_action.add_argument("--input", default="")
    agent_action.add_argument("--count", type=int)

    personas = subparsers.add_parser("personas", help="Score saved decisions for persona fit.")
    personas.add_argument("--input", default="")
    personas.add_argument("--count", type=int)

    run_all = subparsers.add_parser("run-all", help="Run events, agent-action, and personas.")
    run_all.add_argument("--count", type=int, default=10)
    run_all.add_argument("--seed", type=int, default=20260412)

    return parser


def _llm_config_from_args(args: argparse.Namespace) -> EvalLLMConfig | None:
    if args.provider == "fixture":
        return None
    if not args.api_key:
        raise ValueError("--api-key or LLM_API_KEY is required for openai-compatible evals.")
    if args.command in {"events", "run-all"} and not args.event_model:
        raise ValueError("--event-model or LLM_EVENT_MODEL is required for event generation.")
    if args.command in {"agent-action", "run-all"} and not args.agent_model:
        raise ValueError("--agent-model or LLM_AGENT_MODEL is required for agent decisions.")
    return EvalLLMConfig(
        base_url=args.base_url,
        api_key=args.api_key,
        event_model=args.event_model,
        agent_model=args.agent_model,
        timeout_seconds=args.timeout_seconds,
    )


def _build_client(
    *,
    provider: EvalProvider,
    llm_config: EvalLLMConfig | None,
) -> EvalLLMClient | None:
    if provider == "fixture":
        return None
    if llm_config is None:
        raise ValueError("LLM config is required for openai-compatible evals.")
    return EvalLLMClient(llm_config)


async def _generate_event_payload(
    *,
    provider: EvalProvider,
    client: EvalLLMClient | None,
    llm_config: EvalLLMConfig | None,
    generation_messages: list[dict[str, str]],
    continuity_selected: bool,
    anchor_event: dict[str, Any] | None,
    topic_target: dict[str, Any] | None,
    index: int,
) -> dict[str, Any]:
    if provider == "openai-compatible":
        if client is None or llm_config is None:
            raise ValueError("LLM client is required for openai-compatible evals.")
        return await client.structured_chat(
            model_name=llm_config.event_model,
            schema_name="market_event",
            schema=GENERATED_EVENT_SCHEMA,
            messages=generation_messages,
            temperature=EVENT_GENERATION_TEMPERATURE,
        )
    return _fixture_event_payload(
        continuity_selected=continuity_selected,
        anchor_event=anchor_event,
        topic_target=topic_target,
        index=index,
    )


async def _generate_agent_decision_payload(
    *,
    provider: EvalProvider,
    client: EvalLLMClient | None,
    llm_config: EvalLLMConfig | None,
    generation_messages: list[dict[str, str]],
    selected_event: dict[str, Any],
    agent_key: str,
) -> dict[str, Any]:
    if provider == "openai-compatible":
        if client is None or llm_config is None:
            raise ValueError("LLM client is required for openai-compatible evals.")
        return await client.structured_chat(
            model_name=llm_config.agent_model,
            schema_name="agent_decision",
            schema=AGENT_DECISION_SCHEMA,
            messages=generation_messages,
            temperature=AGENT_DECISION_TEMPERATURE,
        )
    return _fixture_agent_decision_payload(selected_event=selected_event, agent_key=agent_key)


def _fixture_event_payload(
    *,
    continuity_selected: bool,
    anchor_event: dict[str, Any] | None,
    topic_target: dict[str, Any] | None,
    index: int,
) -> dict[str, str]:
    topic = str(topic_target["topic"]) if topic_target else "follow_up"
    if continuity_selected and anchor_event is not None:
        title = f"Follow-up: {anchor_event['title'][:88]}"
        content = (
            f"Follow-up reports add detail to '{anchor_event['title']}'. Liquidity "
            "providers adjust exposure gradually while agents reassess whether the "
            "original catalyst still supports a trade."
        )
    elif topic == "stablecoin_pressure":
        title = "Stablecoin redemption queue tests defensive liquidity"
        content = (
            "A large stablecoin issuer reports a temporary redemption queue, pushing "
            "defensive traders to compare pool depth before rotating out of risk assets."
        )
    elif topic == "security_incident":
        title = "Bridge exploit rumor pulls liquidity toward stables"
        content = (
            "A credible bridge exploit rumor triggers defensive flow into stables while "
            "investigators verify whether wrapped asset exposure is affected."
        )
    elif topic == "protocol_upgrade":
        title = "Ethereum upgrade rehearsal clears final testnet"
        content = (
            "Ethereum contributors complete a final testnet rehearsal for an execution "
            "upgrade, improving confidence in throughput and attracting measured demand."
        )
    elif topic == "liquidity_rotation":
        title = "Liquidity rotates from SOL into ETH after fee repricing"
        content = (
            "Market makers rotate liquidity from SOL pools into ETH after fee repricing "
            "makes Ethereum routes more attractive for medium-sized swaps."
        )
    elif topic == "governance_shift":
        title = "DAO vote redirects incentives toward SOL pools"
        content = (
            "A large DAO vote redirects short-term incentives toward SOL pools, creating "
            "a visible but time-limited catalyst for additional Solana liquidity."
        )
    else:
        title = "Macro surprise lifts demand for liquid stables"
        content = (
            "A surprise macro data release raises volatility expectations, increasing "
            "demand for liquid stablecoin reserves before traders re-enter risk."
        )
    return {
        "title": f"{title} #{index + 1}" if index >= len(TOPIC_PRIORS) else title,
        "content": content,
    }


def _fixture_agent_decision_payload(
    *,
    selected_event: dict[str, Any],
    agent_key: str,
) -> dict[str, Any]:
    text = f"{selected_event['title']} {selected_event['content']}".lower()
    defensive = any(
        token in text
        for token in ("exploit", "redemption", "defensive", "volatility", "stables", "rumor")
    )
    sol_positive = "sol" in text and any(
        token in text
        for token in ("incentive", "revenue", "campaign", "solana", "sol pools")
    )
    eth_positive = "eth" in text or "ethereum" in text or "upgrade" in text

    if agent_key == "save":
        if defensive:
            return {
                "decision_type": "swap",
                "from_symbol": "ETH",
                "to_symbol": "USDC",
                "amount": "0.20",
                "reason": (
                    "The event raises downside or liquidity risk, so reducing ETH "
                    "into USDC fits the save mandate."
                ),
            }
        return {
            "decision_type": "hold",
            "reason": (
                "The signal is not defensive enough to improve the already "
                "stable-heavy portfolio."
            ),
        }

    if agent_key == "risk":
        if sol_positive:
            return {
                "decision_type": "swap",
                "from_symbol": "USDC",
                "to_symbol": "SOL",
                "amount": "250",
                "reason": (
                    "The catalyst favors SOL upside and the risk profile can rotate "
                    "stable reserves into the opportunity."
                ),
            }
        if eth_positive and not defensive:
            return {
                "decision_type": "swap",
                "from_symbol": "USDC",
                "to_symbol": "ETH",
                "amount": "300",
                "reason": (
                    "The constructive ETH catalyst justifies using stable reserves "
                    "for additional upside exposure."
                ),
            }
        return {
            "decision_type": "hold",
            "reason": "The event is not constructive enough to justify an aggressive trade.",
        }

    if defensive:
        return {
            "decision_type": "swap",
            "from_symbol": "SOL",
            "to_symbol": "USDC",
            "amount": "4",
            "reason": (
                "The event argues for trimming some volatile SOL while keeping "
                "moderate market exposure."
            ),
        }
    if eth_positive:
        return {
            "decision_type": "swap",
            "from_symbol": "USDC",
            "to_symbol": "ETH",
            "amount": "150",
            "reason": (
                "The constructive catalyst supports a moderate ETH add without "
                "overusing stable reserves."
            ),
        }
    return {
        "decision_type": "hold",
        "reason": (
            "The signal is mixed, so the balanced profile should wait for stronger "
            "confirmation."
        ),
    }


def _judge_event_sample(
    *,
    event: GeneratedEvent,
    continuity_selected: bool,
    anchor_event: dict[str, Any] | None,
) -> dict[str, Any]:
    notes: list[str] = []
    score = 0.0
    text = f"{event.title} {event.content}".lower()
    if 5 <= len(event.title) <= 120 and 20 <= len(event.content) <= 500:
        score += 0.35
    else:
        notes.append("event does not satisfy expected length bounds")
    if any(token in text for token in ("liquidity", "upgrade", "stable", "pool", "fee")):
        score += 0.25
    else:
        notes.append("event lacks a concrete market catalyst")
    if continuity_selected and anchor_event is not None:
        if "follow-up" in text or anchor_event["title"].split()[0].lower() in text:
            score += 0.25
        else:
            notes.append("follow-up did not visibly connect to the anchor event")
    elif not continuity_selected:
        score += 0.25
    if "endpoint" not in text and "/simulation" not in text:
        score += 0.15
    else:
        notes.append("event leaked implementation details")
    return {
        "score": round(score, 3),
        "passed": score >= 0.75,
        "notes": notes,
    }


def _judge_agent_action_sample(
    *,
    agent_key: str,
    selected_event: dict[str, Any],
    decision: AgentDecision,
    validation: dict[str, Any],
) -> dict[str, Any]:
    persona = _judge_persona_sample(
        agent_key=agent_key,
        selected_event=selected_event,
        decision=decision,
    )
    executable_score = 0.4 if validation["is_valid"] else 0.0
    score = round(min(1.0, executable_score + (persona["score"] * 0.6)), 3)
    notes = list(persona["notes"])
    if not validation["is_valid"]:
        notes.append(validation["error_detail"])
    return {
        "score": score,
        "passed": score >= 0.75,
        "notes": [note for note in notes if note],
    }


def _judge_persona_sample(
    *,
    agent_key: str,
    selected_event: dict[str, Any],
    decision: AgentDecision,
) -> dict[str, Any]:
    text = f"{selected_event['title']} {selected_event['content']}".lower()
    defensive = any(
        token in text
        for token in ("exploit", "redemption", "defensive", "volatility", "stables", "rumor")
    )
    constructive = any(
        token in text
        for token in ("upgrade", "incentive", "revenue", "demand", "throughput", "attractive")
    )
    notes: list[str] = []
    score = 0.5

    if agent_key == "save":
        if isinstance(decision, HoldDecision):
            score += 0.2
        if isinstance(decision, SwapDecision) and decision.to_symbol == "USDC":
            score += 0.3
        if isinstance(decision, SwapDecision) and decision.to_symbol != "USDC" and defensive:
            notes.append("save profile added risk during a defensive event")
            score -= 0.3
    elif agent_key == "risk":
        if constructive and isinstance(decision, SwapDecision) and decision.to_symbol != "USDC":
            score += 0.4
        elif defensive and isinstance(decision, HoldDecision):
            score += 0.2
        elif constructive:
            notes.append("risk profile did not act on a constructive catalyst")
            score -= 0.2
    else:
        if defensive and isinstance(decision, SwapDecision) and decision.to_symbol == "USDC":
            score += 0.3
        elif constructive and isinstance(decision, SwapDecision) and decision.to_symbol != "USDC":
            score += 0.3
        elif isinstance(decision, HoldDecision):
            score += 0.15

    score = max(0.0, min(1.0, score))
    return {
        "score": round(score, 3),
        "passed": score >= 0.7,
        "persona_alignment": round(score, 3),
        "notes": notes,
    }


def _validate_decision_for_prompt_context(
    *,
    decision: AgentDecision,
    prompt_payload: dict[str, Any],
) -> dict[str, Any]:
    result = validate_agent_decision_for_context(
        decision,
        balances=prompt_payload["portfolio"]["balances"],
        available_pairs=prompt_payload["trade_routes"]["available_pairs"],
        known_symbols=prompt_payload["portfolio"]["known_symbols"],
    )
    return {
        "is_valid": result.is_valid,
        "error_detail": result.error_detail,
        "amount": str(result.amount) if result.amount is not None else None,
        "route_symbols": result.route_symbols,
    }


def _event_generation_prompt_snapshot(prompt_service: PromptService) -> dict[str, str]:
    prompt = prompt_service.load_json(EVENT_PROMPT_PATH)
    return {
        "system": str(prompt["system"]).strip(),
        "user_template": str(prompt["user_template"]).strip(),
    }


def _agent_generation_prompt_snapshot(prompt_service: PromptService) -> dict[str, str]:
    prompt = prompt_service.load_json(AGENT_DECISION_PROMPT_PATH)
    return {
        "system_template": str(prompt["system_template"]).strip(),
        "user_template": str(prompt["user_template"]).strip(),
    }


def _select_topic_target(
    *,
    rng: random.Random,
    index: int,
    used_topics: list[str],
) -> dict[str, Any]:
    weighted: list[tuple[str, float]] = []
    for topic, prior in TOPIC_PRIORS.items():
        recent_penalty = 0.35 if topic in used_topics[-2:] else 1.0
        repeat_penalty = 1.0 / (1.0 + used_topics.count(topic))
        if topic in used_topics:
            distance = len(used_topics) - max(
                i for i, value in enumerate(used_topics) if value == topic
            )
        else:
            distance = len(used_topics) + 1
        distance_bonus = min(1.5, 1.0 + distance * 0.05)
        weighted.append((topic, prior * recent_penalty * repeat_penalty * distance_bonus))

    total = sum(weight for _, weight in weighted)
    threshold = rng.random() * total
    cumulative = 0.0
    for topic, weight in weighted:
        cumulative += weight
        if threshold <= cumulative:
            return {
                "topic": topic,
                "sample_index": index,
                "selection_policy": "weighted_with_recent_repeat_penalty",
            }
    return {
        "topic": weighted[-1][0],
        "sample_index": index,
        "selection_policy": "weighted_with_recent_repeat_penalty",
    }


def _continuity_policy_snapshot() -> dict[str, Any]:
    return {
        "window_size": EVENT_CONTINUITY_WINDOW_SIZE,
        "follow_up_probability": EVENT_FOLLOW_UP_PROBABILITY,
        "anchor_distribution": {
            f"t_minus_{index + 1}": weight
            for index, weight in enumerate(EVENT_ANCHOR_WEIGHTS)
        },
        "max_consecutive_follow_ups": EVENT_MAX_CONSECUTIVE_FOLLOW_UPS,
    }


def _topic_target_policy_snapshot() -> dict[str, Any]:
    return {
        "runtime_default": None,
        "eval_behavior": "standalone samples may receive weighted topic targets",
        "base_priors": TOPIC_PRIORS,
        "recent_topic_penalty_window": 2,
    }


def _profile_snapshot() -> dict[str, Any]:
    return {
        key: {
            "name": profile["name"],
            "description": profile["description"],
            "balances": profile["balances"],
        }
        for key, profile in SYNTHETIC_PROFILES.items()
    }


def _select_samples(samples: list[dict[str, Any]], *, count: int | None) -> list[dict[str, Any]]:
    if count is None:
        return list(samples)
    if count < 1:
        raise ValueError("count must be positive")
    return list(samples[:count])


def _extract_event_payload(sample: dict[str, Any]) -> dict[str, Any]:
    return dict(sample["parsed_response"])


def _aggregate_judgements(judgements: Iterable[dict[str, Any]]) -> dict[str, Any]:
    rows = list(judgements)
    if not rows:
        return {"sample_count": 0, "passed_count": 0, "pass_rate": 0.0, "average_score": 0.0}
    passed_count = sum(1 for row in rows if row["passed"])
    return {
        "sample_count": len(rows),
        "passed_count": passed_count,
        "pass_rate": round(passed_count / len(rows), 3),
        "average_score": float(
            round(sum(Decimal(str(row["score"])) for row in rows) / len(rows), 3)
        ),
    }


def _decision_to_json(decision: AgentDecision) -> dict[str, Any]:
    if isinstance(decision, SwapDecision):
        return decision.model_dump(mode="json")
    return decision.model_dump(mode="json")


def _next_artifact_path(stage_dir: Path) -> Path:
    stage_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(
        int(path.stem)
        for path in stage_dir.glob("*.json")
        if path.stem.isdecimal()
    )
    next_number = (existing[-1] + 1) if existing else 1
    return stage_dir / f"{next_number:03d}.json"


def _latest_artifact_path(stage_dir: Path) -> Path:
    existing = sorted(
        path
        for path in stage_dir.glob("*.json")
        if path.stem.isdecimal()
    )
    if not existing:
        raise FileNotFoundError(f"No eval artifacts found in {stage_dir}")
    return existing[-1]


def _read_artifact(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"Eval artifact must be a JSON object: {path}")
    return payload


def _write_artifact(path: Path, payload: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=True, indent=2, default=str)
        handle.write("\n")


def _strip_schema(node: Any) -> Any:
    unsupported = {
        "minLength",
        "maxLength",
        "exclusiveMinimum",
        "exclusiveMaximum",
        "pattern",
    }
    if isinstance(node, dict):
        return {
            key: _strip_schema(value)
            for key, value in node.items()
            if key not in unsupported
        }
    if isinstance(node, list):
        return [_strip_schema(item) for item in node]
    return node


def _extract_json(text: str, schema_name: str) -> dict[str, Any]:
    text = text.strip()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError(f"{schema_name} response did not contain JSON.") from None
        payload = json.loads(text[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError(f"{schema_name} response was not a JSON object.")
    return payload


def _model_name(model_name: str) -> str | None:
    model_name = model_name.strip()
    return model_name or None


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


if __name__ == "__main__":
    raise SystemExit(main())
