# ETH Silesia 2026

A crypto and DeFi education app. Three services, one command:

| Service | Tech | Port |
|---|---|---|
| `db` | PostgreSQL 17 | 5432 |
| `backend` | Python 3.14 / FastAPI | 8000 |
| `frontend` | Next.js 16 | 3000 |
| `pgadmin` | pgAdmin 4 | 5050 |

---

## Requirements

- Docker Desktop (with Compose V2)
- Git

---

## First run

```bash
docker compose up --build
```

### What happens step by step:

1. **`db` starts** — Postgres creates an empty database cluster and persists data in the `postgres_data` volume. A healthcheck (`pg_isready`) polls every 5 seconds.

2. **`backend` waits** — `depends_on: db: condition: service_healthy` ensures the backend does not start until Postgres is ready.

3. **`backend` starts** — FastAPI runs a startup sequence (`lifespan`):
   - Verifies database connectivity (retry loop, up to 10 attempts every 3 seconds)
   - Calls `SQLAlchemy create_all()` — creates all tables if they do not exist. **Idempotent** — safe on every restart
   - Checks whether the database is empty (`SELECT 1 FROM scenarios LIMIT 1`)
   - If empty — runs `seed.py`, which inserts canonical fixture data with fixed UUIDs:
     - 3 learning scenarios with theory slides, quiz questions and task slides
     - 4 coins (ETH, USDC, DAI, SOL)
     - 7 badges (wallet-rookie, dex-explorer, transaction milestones, season champion, all-coins trader)
     - Liquidity pools with initial reserves
   - If `ENVIRONMENT != "production"`, also runs `seed_dev.py` which adds:
     - 10 dev users with varied profiles, XP, streaks and badges
     - 10 AI agents with distinct trading personas (save, risk, balanced, fomo, contrarian, hodler, degen, macro, sentinel, momentum)
     - 4 monthly seasons (3 finished + 1 current)
     - ~320 user exchanges and agent actions spread across all seasons
     - ~60 realistic LLM-style market events (Jan–Apr 2026)
     - Portfolio snapshots, agent balances and user learning states
   - Starts a **season worker** that periodically calls `ensure_current_season()` — creates a new season when the current one expires, finalizes the old one (snapshots, XP rewards, badge awards)
   - If `AGENT_LOOP_ENABLED=true`, starts a background loop that periodically:
     - generates a narrative market event through the configured LLM provider
     - asks each configured agent for a `hold` or `swap` decision
     - validates every response against JSON Schema and backend rules
     - executes valid swaps and stores `agent_actions`
   - FastAPI listens on port 8000
   - API docs available at `http://localhost:8000/docs`

4. **`frontend` starts** — waits for `backend` (`depends_on: backend`) and then starts the Next.js dev server with hot reload on port 3000

5. **`pgadmin` starts** — pgAdmin 4 UI available at `http://localhost:5050`

---

## Subsequent runs (without resetting the database)

```bash
docker compose up
```

The backend will run `create_all()` (no-op, tables already exist) and detect that the database is not empty, skipping the seed. Postgres data is untouched.

To rebuild or restart a single service without touching the database:

```bash
docker compose restart backend
docker compose up --build backend
```

---

## Full reset (wipe all data)

```bash
docker compose down -v
docker compose up --build
```

The `-v` flag removes the `postgres_data` volume. The next `up` runs the full startup sequence including the seed.

---

## Environment variables

Copy `.env.example` to `.env` in the project root and fill in the values:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `POSTGRES_DB` | ✅ | Database name |
| `POSTGRES_USER` | ✅ | Database user |
| `POSTGRES_PASSWORD` | ✅ | Database password |
| `SECRET_KEY` | ✅ | JWT signing key — use a long random string in production |
| `ALLOWED_ORIGINS` | ✅ | Comma-separated or JSON array of allowed CORS origins |
| `DEBUG` | — | Enable debug mode (default: `false`) |
| `ENVIRONMENT` | — | Runtime environment name (default: `development`) |
| `LLM_BASE_URL` | — | OpenAI-compatible LLM endpoint. For Docker on Windows/macOS, `http://host.docker.internal:1234/v1` reaches LM Studio running on the host |
| `LLM_API_KEY` | — | Bearer token sent to the LLM API. For LM Studio the default `lm-studio` is enough |
| `LLM_EVENT_MODEL` | — | Model used to generate events. If empty, backend picks the first loaded model returned by `/v1/models` |
| `LLM_AGENT_MODEL` | — | Model used for agent decisions. If empty, backend picks the first loaded model returned by `/v1/models` |
| `LLM_TIMEOUT_SECONDS` | — | Timeout for requests to the LLM provider. For local models a higher value like `180` is recommended |
| `AGENT_LOOP_ENABLED` | — | Enables the background loop that creates events and runs agents |
| `AGENT_LOOP_INTERVAL_SECONDS` | — | Delay between loop rounds |
| `AGENT_LOOP_ROUND_TIMEOUT_SECONDS` | — | Max time for a single loop round (default: `600`) |
| `LLM_MAX_CONCURRENT_REQUESTS` | — | Max parallel LLM requests per round (default: `4`) |
| `SEASON_DURATION_HOURS` | — | Length of one season in hours (default: `730` ≈ 30 days) |
| `SEASON_WORKER_INTERVAL_SECONDS` | — | How often the season worker checks for expired seasons (default: `300`) |
| `ALGORITHM` | — | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | — | Access token TTL (default: `15`) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | — | Refresh token TTL (default: `7`) |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | — | Google OAuth — leave empty to disable |
| `GOOGLE_REDIRECT_URI` | — | Google OAuth redirect URI |
| `FACEBOOK_CLIENT_ID` / `FACEBOOK_CLIENT_SECRET` | — | Facebook OAuth — leave empty to disable |
| `FACEBOOK_REDIRECT_URI` | — | Facebook OAuth redirect URI |
| `RATE_LIMIT_DEFAULT` | — | Global rate limit (default: `100/minute`) |
| `RATE_LIMIT_AUTH` | — | Auth endpoints rate limit (default: `10/minute`) |
| `PGADMIN_EMAIL` / `PGADMIN_PASSWORD` | — | pgAdmin login at `http://localhost:5050` |

---

## Testing with LM Studio

1. Install LM Studio and download at least one instruct/chat model.
2. Load the model in LM Studio.
3. Start the LM Studio API server on port `1234`.
4. Keep `LLM_BASE_URL=http://host.docker.internal:1234/v1` when the backend runs in Docker.
   If you run the backend directly on your host instead of Docker, use `http://127.0.0.1:1234/v1`.
5. Start the stack:

```bash
docker compose up --build
```

6. Watch backend logs. With `AGENT_LOOP_ENABLED=true`, the backend should periodically log completed loop rounds.
7. Verify new rows in:
   - `events`
   - `agent_actions`
   - `exchanges`

Prompt files used by the loop live in:

- `Backend/app/prompts/agent_loop/event_generation.json`
- `Backend/app/prompts/agent_loop/agent_decision.json`

If you want to pause the simulation, set `AGENT_LOOP_ENABLED=false`.

---

## Project structure

```
docker-compose.yml     # orchestrator
Backend/
  Dockerfile           # Python 3.14 image
  app/
    main.py            # lifespan: create_all + seed + season worker + agent loop
    seed.py            # canonical fixture data (coins, scenarios, badges)
    seed_dev.py        # dev fixtures (users, agents, seasons, events, exchanges)
    models/            # SQLAlchemy ORM — single source of truth for the schema
    api/               # FastAPI endpoints + WebSocket channels
    services/          # business logic (auth, market, seasons, agent loop, LLM)
Frontend/
  Dockerfile           # Node 20 image
  src/                 # Next.js 16
db/
  init/
    01_schema.sql      # documentation — schema matching the ORM (not used by Docker)
    02_seed.sql        # documentation — canonical seed data (not used by Docker)
    03_dev_seed.sql    # documentation — dev fixture data (not used by Docker)
```

> **Note:** SQL files in `db/init/` are documentation only. The schema is created by SQLAlchemy (`create_all`) and data is inserted by `Backend/app/seed.py`. No SQL file is mounted into the Postgres container.
