# Hackathon Backend

FastAPI · PostgreSQL · Google OAuth · WebSockets · Clean Architecture

## Architecture

```
app/
├── api/
│   └── v1/
│       ├── endpoints/       # Route handlers (thin controllers)
│       │   ├── auth.py      # Register, login, refresh, logout, Google OAuth
│       │   ├── users.py     # /me CRUD
│       │   └── health.py    # Liveness & readiness probes
│       └── websockets/
│           ├── manager.py   # ConnectionManager singleton
│           └── router.py    # Authenticated WS rooms
├── core/
│   ├── security.py          # JWT, bcrypt, token hashing
│   ├── exceptions.py        # Typed HTTP exceptions
│   ├── middleware.py        # Security headers, request ID, process time
│   └── limiter.py           # slowapi Limiter singleton
├── models/                  # SQLAlchemy ORM models
├── schemas/                 # Pydantic v2 I/O schemas
├── repositories/            # Data-access layer (pure DB queries)
├── services/                # Business-logic layer
├── config.py                # pydantic-settings (reads .env)
├── database.py              # Async SQLAlchemy engine + session
└── main.py                  # App factory
```

**Request flow:** Router → Endpoint → Service → Repository → DB

## Quick start

```bash
# 1. Copy and fill in secrets
cp .env.example .env

# 2. Start PostgreSQL
docker compose up -d

# 3. Create virtualenv & install deps
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 4. Run database migrations
alembic upgrade head

# 5. Start the API (auto-reload)
uvicorn app.main:app --reload

# API docs (only in DEBUG=true)  →  http://localhost:8000/docs
```

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | ✅ | 32-byte hex secret — `openssl rand -hex 32` |
| `DATABASE_URL` | ✅ | `postgresql+asyncpg://user:pass@host/db` |
| `GOOGLE_CLIENT_ID` | ✅ | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | ✅ | Google OAuth client secret |
| `GOOGLE_REDIRECT_URI` | ✅ | Callback URL registered in Google Console |
| `ALLOWED_ORIGINS` | — | Comma-separated CORS origins |
| `DEBUG` | — | `true` enables `/docs`, more verbose logs |

## API overview

### Auth
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Password registration |
| `POST` | `/api/v1/auth/login` | Password login → JWT + HttpOnly cookie |
| `POST` | `/api/v1/auth/refresh` | Rotate refresh token |
| `POST` | `/api/v1/auth/logout` | Revoke current device |
| `POST` | `/api/v1/auth/logout-all` | Revoke all devices |
| `GET` | `/api/v1/auth/google` | Redirect to Google consent |
| `GET` | `/api/v1/auth/google/callback` | OAuth callback |
| `POST` | `/api/v1/auth/google/token` | Frontend ID-token exchange |

### Users
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/users/me` | Current user profile |
| `PATCH` | `/api/v1/users/me` | Update profile |
| `DELETE` | `/api/v1/users/me` | Deactivate account |

### WebSocket
```
ws://localhost:8000/api/v1/ws/room/{room_id}?token=<access_token>
```
Broadcasts JSON messages to all authenticated room members.  
Emits `presence` events on join/leave.

## Security features

- **JWT access tokens** (15 min) + **opaque refresh tokens** stored as SHA-256 hashes
- **Token rotation** on every refresh — old token revoked immediately
- **HttpOnly + SameSite cookies** for refresh tokens
- **CSRF state validation** in OAuth callback
- **Constant-time password comparison** (prevents timing attacks)
- **Rate limiting** on all auth endpoints (10 req/min)
- **OWASP security headers** on every response
- **CORS** strict allowlist
- **Password complexity** enforced at schema level
- **GDPR** — `accepted_terms_at` timestamp + account deactivation endpoint

## Running tests

```bash
pip install -r requirements.txt pytest pytest-asyncio httpx
# Requires a running test database: hackathon_test
pytest --cov=app tests/
```

## Migrations

```bash
# Generate a new migration after model changes
alembic revision --autogenerate -m "describe change"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```
