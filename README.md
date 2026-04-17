# ETH Silesia 2026

A crypto and DeFi education app. Three services, one command:

| Service | Tech | Port |
|---|---|---|
| `db` | PostgreSQL 17 | 5432 |
| `backend` | Python 3.14 / FastAPI | 8000 |
| `frontend` | Next.js 16 | 3000 |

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
   - If empty — runs `seed.py`, which inserts fixture data with fixed UUIDs:
     - 3 learning scenarios with theory slides, quiz questions and task slides
     - 3 coins (ETH, USDC, DAI)
     - 2 badges
     - 2 dev users + 1 AI agent
     - Liquidity pools, balances, exchanges, events and agent actions
   - FastAPI listens on port 8000
   - API docs available at `http://localhost:8000/docs`

4. **`frontend` starts** — Next.js dev server with hot reload on port 3000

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

Docker Compose has sensible defaults built into `docker-compose.yml`. Override them by creating a `.env` file in the project root:

```env
POSTGRES_DB=hackathon_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_PORT=5432

SECRET_KEY=change-me-in-production
DEBUG=false
ENVIRONMENT=development
ALLOWED_ORIGINS=http://localhost:3000

BACKEND_PORT=8000
FRONTEND_PORT=3000
```

---

## Project structure

```
docker-compose.yml     # orchestrator
Backend/
  Dockerfile           # Python 3.14 image
  app/
    main.py            # lifespan: create_all + seed
    seed.py            # fixture data (UUID-based, idempotent)
    models/            # SQLAlchemy ORM — single source of truth for the schema
    api/               # FastAPI endpoints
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
