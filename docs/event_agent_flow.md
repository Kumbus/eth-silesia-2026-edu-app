# Runtime Event-Agent Background Flow

This document describes the live backend flow behind the automatic event-agent loop in `Backend/app/services/agent_loop_service.py`.

The loop is started from `Backend/app/main.py` when `AGENT_LOOP_ENABLED=true`. It runs one round, commits the database transaction, sleeps for `AGENT_LOOP_INTERVAL_SECONDS`, and repeats.

No REST round-control endpoints are exposed. The public event feed remains the existing websocket:

- `WS /api/ws/events?token=<access_token>`

## Scope and Source of Truth

- Code under `Backend/app/` is canonical.
- Prompt text lives in `Backend/app/prompts/agent_loop/`.
- `docs/` and `db/init/*.sql` are reference documentation; SQLAlchemy models and `Backend/app/seed.py` define runtime schema and seed behavior.
- A runtime round is one persisted `events` row plus persisted `agent_actions` rows linked to that event.

## Responsibility Split

The LLM is responsible for:

- generating one event payload that fits the `GeneratedEvent` schema
- generating one agent action payload that fits the `AgentDecision` schema

The backend is responsible for:

- planning event continuity
- assembling prompts
- enforcing structured JSON output
- resolving personas
- determining agent order
- validating decisions
- routing swaps through available pairs
- running AMM math through `MarketService.swap_actor`
- persisting `events`, `exchanges`, and `agent_actions`
- updating balances and liquidity pools
- broadcasting each generated event through the websocket event feed

The event itself is narrative input only. It does not change balances, pools, or prices directly. Only validated agent swaps mutate market state.

## What One Runtime Round Does

### 1. Load Recent Events and Plan Continuity

The runtime loads the latest 3 persisted events, converts them to chronological prompt records, and plans continuity with:

- continuity window size: `3`
- follow-up probability: `0.25`
- anchor weights:
  - `t-1`: `0.70`
  - `t-2`: `0.20`
  - `t-3`: `0.10`
- maximum consecutive follow-ups: `2`

If there is no recent history, the next event is forced standalone. If the previous event already ended a streak of 2 follow-ups, the next event is also forced standalone.

The continuity metadata passed to the event prompt is either:

```json
{"follow_up_selected": false, "anchor_event_ref": null}
```

or:

```json
{"follow_up_selected": true, "anchor_event_ref": "event-uuid"}
```

### 2. Generate and Persist the Event

`LLMService.generate_event()` renders:

- the system prompt from `Backend/app/prompts/agent_loop/event_generation.json`
- the user template from the same file
- serialized `continuity`, `topic_target`, `recent_events`, and `anchor_event` sections

Runtime passes a weighted `topic_target` for standalone events and `null` for follow-up events.

The LLM request uses OpenAI-compatible chat completions with JSON schema output:

- schema name: `market_event`
- schema: `GeneratedEvent`
- temperature: `0.6`

The persisted `events` row stores:

- `title`
- `content`
- `event_type`
- `severity`
- `status`
- `topic`
- `is_follow_up`
- `anchor_event_id`
- `follow_up_streak`

After persistence, the event is broadcast on `WS /api/ws/events`.

### 3. Load Agents and Determine Order

All agents are loaded from the `agents` table and shuffled with:

```python
random.Random(event.id.int).shuffle(agents)
```

The order changes from round to round, is deterministic for a given event id, and later agents see market state after earlier agents have already acted.

### 4. Build Per-Agent Context

For each agent, the backend loads:

- current balances from `actor_coin_balances`
- recent executed actions for the same agent:
  - only `hold` and `swap`
  - only status `executed`
  - limit `5`
- all available directed trade routes derived from liquidity pools
- recent global trades from `exchanges`
- current pool reserves and fees

The prompt payload is serialized into these sections:

- `market_event`
- `portfolio`
- `self_history`
- `trade_routes`
- `market_activity`
- `market_state`

### 5. Resolve Persona and Generate One Decision

Persona text is resolved in this order:

1. built-in persona for `save`, `risk`, or `balanced`
2. fallback to `agent.system_prompt`
3. fail the agent turn if no persona is available

`LLMService.ask_agent_decision()` renders:

- the agent system prompt template with the resolved persona
- the tagged user context sections

The LLM request uses:

- schema name: `agent_decision`
- schema: `HoldDecision | SwapDecision`
- temperature: `0.35`

The runtime expects exactly one structured decision:

- `hold`
- `swap`

### 6. Validate and Execute the Decision

For `hold`:

- persist `agent_actions` with `decision_type='hold'`
- persist `status='executed'`
- do not create an exchange

For `swap`, the backend validates:

- `amount > 0`
- `from_symbol != to_symbol`
- both symbols are known in the current prompt context
- a direct or multi-hop route exists in `trade_routes.available_pairs`
- the agent has sufficient balance

Invalid swaps are persisted as rejected actions and do not mutate balances, pools, or exchanges.

Valid swaps are executed through `MarketService.swap_actor()`, which locks balances and pools, applies AMM math, updates reserves and balances, and inserts the `exchange` row. The resulting `agent_action` is persisted as `status='executed'` with the new `exchange_id`.

If context loading, persona resolution, LLM generation, parsing, validation, or persistence fails for one agent, the runtime persists a failed action and continues with the remaining agents.

## Round Logic Summary

- A round is sequential, not parallel.
- Agent order is deterministically shuffled from `event.id`.
- The event does not change market state by itself.
- Only validated swaps mutate balances and pools.
- Later agents see the updated state created by earlier executed swaps in the same round.
- Follow-up continuity affects event generation, but not market state directly.
- The runtime uses existing websocket delivery and does not expose new round-control REST endpoints.
