# Event-Agent Eval Pipeline

This document describes the offline eval pipeline for the remote-main `Backend/`
event-agent architecture. It does not redefine live runtime behavior and it does
not add REST endpoints. The production surface remains the background loop plus
the websocket event feed described in `docs/event_agent_flow.md`.

## Scope

- Canonical eval code lives in `Backend/app/evals/pipeline.py`.
- Runtime prompt rendering still comes from `Backend/app/prompts/agent_loop/*.json`.
- Runtime event continuity, prompt sections, persona resolution, and decision
  validation are reused by the eval pipeline where practical.
- Generated artifacts are written under `Backend/eval_runs/` and are ignored by
  git. They are run outputs, not source of truth.

## Running Evals

From `Backend/`:

```bash
python -m app.evals.pipeline run-all --count 10
```

The default provider is `fixture`, which is deterministic and offline. It renders
the same prompt surfaces as runtime, validates the same structured schemas, and
writes JSON artifacts without calling an LLM.

To call an OpenAI-compatible endpoint such as LM Studio:

```bash
LLM_API_KEY=... \
LLM_EVENT_MODEL=... \
LLM_AGENT_MODEL=... \
python -m app.evals.pipeline --provider openai-compatible run-all --count 10
```

Optional endpoint controls:

- `--base-url`, defaults to `LLM_BASE_URL` or `http://127.0.0.1:1234/v1`
- `--api-key`, defaults to `LLM_API_KEY`
- `--event-model`, defaults to `LLM_EVENT_MODEL`
- `--agent-model`, defaults to `LLM_AGENT_MODEL`
- `--timeout-seconds`, defaults to `LLM_TIMEOUT_SECONDS` or `180`

## Stages

The stages are sequential:

1. `events`
2. `agent-action`
3. `personas`

`run-all` executes the stages in order and passes each artifact to the next
stage. Each individual stage can also be run directly.

### `events`

```bash
python -m app.evals.pipeline events --count 10 --seed 20260412
```

This stage:

- plans event continuity with the runtime policy
- renders the event generation prompt
- generates or receives a structured `market_event`
- validates the response with `GeneratedEvent`
- stores prompt snapshots, continuity inputs, topic-target metadata, parsed
  responses, deterministic judge scores, and aggregate results

Continuity policy:

- window size: `3`
- follow-up probability: `0.25`
- anchor distribution: `t_minus_1=0.7`, `t_minus_2=0.2`, `t_minus_3=0.1`
- max consecutive follow-ups: `2`

Topic targeting is eval-only. Runtime renders `topic_target` as `null`; the
eval stage may set a weighted target for standalone samples to improve scenario
coverage.

### `agent-action`

```bash
python -m app.evals.pipeline agent-action --input eval_runs/events/001.json
```

This stage:

- reads the latest `events` artifact unless `--input` is provided
- fans each selected event across synthetic `save`, `risk`, and `balanced`
  profiles
- renders the runtime agent-decision prompt surface
- validates the structured `agent_decision`
- validates executability against synthetic balances, known symbols, routes, and
  available balances
- stores compact sample inputs, prompt snapshots, validation results, judge
  scores, and aggregate results

The synthetic profiles are intentionally not live database state. They are stable
fixtures for regression testing the prompt and decision contract.

### `personas`

```bash
python -m app.evals.pipeline personas --input eval_runs/agent_action/001.json
```

This stage:

- reads the latest `agent_action` artifact unless `--input` is provided
- reuses the saved generation prompt snapshot
- compares saved decisions against the current built-in persona snapshot
- writes persona-alignment scores and aggregate results

## Artifact Layout

Artifacts are numbered per stage:

- `Backend/eval_runs/events/*.json`
- `Backend/eval_runs/agent_action/*.json`
- `Backend/eval_runs/personas/*.json`

Each artifact includes:

- `schema_version`
- `stage`
- `run_id`
- `created_at`
- prompt snapshots
- model/provider metadata
- per-sample inputs, responses, and judgements
- aggregate pass rate and average score

## Design Notes

- Fixture mode is the CI-safe default. It proves prompt rendering, schema shape,
  serialization, continuity planning, routing validation, artifact writing, and
  stage chaining.
- OpenAI-compatible mode is opt-in because it depends on local model state,
  credentials, latency, and generation variability.
- Eval stages do not execute swaps and do not mutate pools or balances.
- Eval artifacts should generally not be committed. Commit source code, tests,
  and docs instead.
