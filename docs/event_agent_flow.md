# Events and Agents Loop

## Goal

The events and agents loop makes the DEX simulation feel alive.

An event is only a short news-like description, for example:
- `War begins in Eastern Europe`

It does **not** directly change liquidity pools or prices.

Agents and users interpret the event themselves.

---

## LLM integration

The backend talks to an LLM provider over an OpenAI-compatible REST API.

Current target runtime is LM Studio, but the backend naming stays generic so the provider can be swapped later.

Current backend assumptions:

- base URL: `http://127.0.0.1:1234/v1`
- event generator model and agent model can be configured separately
- if no model is configured, the backend asks LM Studio for the loaded model list and uses the first one
- structured responses are enforced with JSON Schema

Relevant backend config:

- `LLM_BASE_URL`
- `LLM_API_KEY`
- `LLM_EVENT_MODEL`
- `LLM_AGENT_MODEL`
- `LLM_TIMEOUT_SECONDS`
- `LLM_PROMPTS_DIR`
- `AGENT_LOOP_ENABLED`
- `AGENT_LOOP_INTERVAL_SECONDS`

Prompt files live in:

- `Backend/app/prompts/agent_loop/`
- example files: `event_generation.json`, `agent_decision.json`

---

## Core idea

- Event = narrative input only
- Each agent has its own persona in `agent.system_prompt`
- Agent can only:
  - `hold`
  - `swap`
- Backend validates every decision
- Backend performs all swap math and balance updates
- Agents are processed sequentially
- Agent order should **not always be fixed**
- Agent order should be **shuffled or rotated per round**
- Prefer **deterministic shuffle** using round or `event.id` as seed

The LLM decides **intent**.  
The backend executes **rules**.

---

## Event response

### Example
```json
{
  "title": "War begins in Eastern Europe",
  "content": "Global uncertainty rises as markets react to escalating conflict."
}
````

### JSON Schema

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["title", "content"],
  "properties": {
    "title": {
      "type": "string",
      "minLength": 5,
      "maxLength": 120
    },
    "content": {
      "type": "string",
      "minLength": 20,
      "maxLength": 500
    }
  }
}
```

---

## Agent decision response

The LLM returns either `hold` or `swap`.

### Hold example

```json
{
  "decision_type": "hold",
  "reason": "I prefer to stay defensive during uncertainty."
}
```

### Swap example

```json
{
  "decision_type": "swap",
  "from_symbol": "ETH",
  "to_symbol": "USDC",
  "amount": 1.5,
  "reason": "I expect investors to reduce risk."
}
```

### JSON Schema

```json
{
  "oneOf": [
    {
      "type": "object",
      "additionalProperties": false,
      "required": ["decision_type", "reason"],
      "properties": {
        "decision_type": {
          "const": "hold"
        },
        "reason": {
          "type": "string",
          "minLength": 5,
          "maxLength": 300
        }
      }
    },
    {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "decision_type",
        "from_symbol",
        "to_symbol",
        "amount",
        "reason"
      ],
      "properties": {
        "decision_type": {
          "const": "swap"
        },
        "from_symbol": {
          "type": "string",
          "minLength": 2,
          "maxLength": 10
        },
        "to_symbol": {
          "type": "string",
          "minLength": 2,
          "maxLength": 10
        },
        "amount": {
          "type": "number",
          "exclusiveMinimum": 0
        },
        "reason": {
          "type": "string",
          "minLength": 5,
          "maxLength": 300
        }
      }
    }
  ]
}
```

---

## Loop

### 1. Generate event

The backend asks the LLM to generate:

* `title`
* `content`

The event is saved in the `event` table.

Implementation note:

- provider client: `Backend/app/services/llm_service.py`
- round orchestrator: `Backend/app/services/agent_loop_service.py`
- prompt files: `Backend/app/prompts/agent_loop/*.json`
- background loop starts with the backend app and runs periodically

### 2. Build agent context

For each agent, the backend loads:

* agent persona
* latest event
* current balances
* available swap pairs
* recent trades

### 3. Determine agent order

Agents are still processed sequentially, but the order should change between rounds.

Recommended approach:

* shuffle or rotate order once per round
* use deterministic seed based on `event.id` or round number

This avoids bias where the same agent always acts first on the unchanged market state.

### 4. Ask agent for decision

The LLM returns JSON matching the agent decision schema.

Each agent receives:

* its `system_prompt`
* current event
* current balances
* direct swap pairs from liquidity pools
* recent trades for that agent

### 5. Validate decision

Backend checks:

* correct JSON shape
* coins exist
* pair exists
* enough balance
* `from_symbol != to_symbol`
* `amount > 0`

If invalid:

* no swap is executed
* save `agent_action` with status `rejected`

### 6. Execute swap

If valid:

* backend calculates swap output and fee
* updates balances
* updates pool reserves
* inserts `exchange`
* inserts `agent_action` with status `executed`

For `hold`:

* save `agent_action`
* no `exchange`

Implementation note:

* the LLM never touches balances or reserves directly
* backend executes swaps through the same market logic used by users
* agent swaps do **not** grant user XP or badges

### 7. Continue with next agent

Agents are processed one by one in the selected round order.

This means later agents see the market after earlier agents already acted.

---

## Why shuffled sequential order

Fixed order introduces structural bias:

* earlier agents always act on older market state
* later agents always react to updated pools

Shuffled or rotated sequential order keeps implementation simple while making the simulation fairer and easier to replay.

---
