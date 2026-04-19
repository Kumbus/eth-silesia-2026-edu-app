# Blockchain Learning App — API Reference

All endpoints (except `/api/auth/*` and `/api/health/*`) require authentication via `Authorization: Bearer <access_token>`.

WebSocket channels that require auth accept JWT as a query parameter: `?token=<access_token>`.

---

## Health

### Liveness Probe
```
GET /api/health
```
- No auth required
- Returns `200`:
```json
{ "message": "OK" }
```

---

### Readiness Probe (DB)
```
GET /api/health/db
```
- No auth required
- Returns `200`:
```json
{ "message": "Database OK" }
```

---

## Authentication

### Login (OAuth redirect)
```
GET /api/auth/{provider}
```
Redirects to the OAuth provider consent screen. Sets an `oauth_state` HttpOnly cookie for CSRF protection.

- `provider` — `google` | `facebook`
- No auth required
- Returns: `302 Redirect` to provider

---

### OAuth Callback
```
GET /api/auth/{provider}/callback
```
Handles the authorization code returned by the provider. Creates a user account on first login.

- No auth required
- Sets `refresh_token` HttpOnly cookie (path: `/api/auth`)
- Returns `200`:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 900
}
```

---

### ID Token (Frontend SDK flow)
```
POST /api/auth/{provider}/token
```
For providers where the frontend obtains an ID token directly (e.g. Google Sign-In SDK).

- No auth required
- Body:
```json
{ "id_token": "eyJ..." }
```
- Returns: same as callback

---

### Refresh Token
```
POST /api/auth/refresh
```
Rotate refresh token. Accepts token from cookie or request body.

- No auth required
- Body (optional if cookie present):
```json
{ "refresh_token": "..." }
```
- Returns: new `TokenResponse`

---

### Logout
```
POST /api/auth/logout
```
Revokes the current refresh token.

- Auth: `Bearer <access_token>`
- Body (optional if cookie present):
```json
{ "refresh_token": "..." }
```
- Returns `200`:
```json
{ "message": "Logged out successfully" }
```

---

### Logout All Devices
```
POST /api/auth/logout-all
```
Revokes all refresh tokens for the authenticated user.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
{ "message": "Logged out from all devices" }
```

---

## User Profile

### Get My Profile
```
GET /api/users/me
```
Returns full user profile including gaming stats.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "Jan Kowalski",
  "avatar_url": "https://...",
  "wallet_address": "0x...",
  "xp": 1200,
  "level": 4,
  "is_active": true,
  "is_verified": true,
  "created_at": "2026-04-09T12:00:00Z"
}
```

---

### Update My Profile
```
PATCH /api/users/me
```
- Auth: `Bearer <access_token>`
- Body:
```json
{
  "full_name": "Jan Kowalski",
  "avatar_url": "https://...",
  "wallet_address": "0x..."
}
```
- Returns `200`: updated profile
- Note: `xp` and `level` are read-only — earned through gameplay

---

### Delete My Account
```
DELETE /api/users/me
```
Soft-deactivates the account (`is_active = false`).

- Auth: `Bearer <access_token>`
- Returns `204 No Content`

---

### Get My Badges
```
GET /api/users/me/badges
```
- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "badge_key": "first_trade",
    "name": "Pierwszy Trade",
    "content": "Wykonałeś swój pierwszy swap!",
    "xp": 100,
    "icon_url": "https://...",
    "earned_at": "2026-04-09T12:00:00Z"
  }
]
```

---

### Get My Coin Balance
```
GET /api/users/me/balance
```
Returns all coins with non-zero balance. `usd_value` is computed from current pool reserves (coins without a direct USDC pool path return `null`).

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "coin_id": "uuid",
    "symbol": "ETH",
    "name": "Ethereum",
    "amount": "2.500000",
    "usd_value": "7500.00"
  }
]
```

---

### Get Total Portfolio Value (USD)
```
GET /api/users/me/balance/usd-total
```
Sums `usd_value` of all held coins.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
{ "total_usd": "7620.50" }
```

---

## Badges

### List All Badges
```
GET /api/badges
```
All available badges (including unearned — for display as goals).

- Auth: `Bearer <access_token>`
- Returns `200`: array of badge objects

---

## Learning Map (Scenarios)

All scenario endpoints include the authenticated user's progress in responses.

### List Scenarios
```
GET /api/scenarios
```
- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "slug": "intro-to-blockchain",
    "title": "Intro to Blockchain",
    "order": 1,
    "is_locked": false,
    "progress": {
      "theory_passed": true,
      "quiz_passed": false,
      "task_passed": false,
      "best_quiz_score": 60
    }
  }
]
```

---

### Get Scenario Detail
```
GET /api/scenarios/{slug}
```
- Auth: `Bearer <access_token>`
- Returns `200`: single scenario with full `progress` object

---

### Get Theory Slides
```
GET /api/scenarios/{slug}/theory
```
- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "order": 1,
    "title": "Co to jest blockchain?",
    "content": "Blockchain to..."
  }
]
```

---

### Complete Theory
```
POST /api/scenarios/{slug}/theory/complete
```
Marks `theory_passed = true` for the authenticated user.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
{ "message": "Theory marked as completed" }
```

---

### Get Quiz
```
GET /api/scenarios/{slug}/quiz
```
Questions with shuffled answers. `is_correct` is hidden.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "content": "Co to jest genesis block?",
    "order": 1,
    "answers": [
      { "id": "uuid", "content": "Pierwszy blok w łańcuchu", "order": 1 },
      { "id": "uuid", "content": "Ostatni blok w łańcuchu", "order": 2 }
    ]
  }
]
```

---

### Submit Quiz
```
POST /api/scenarios/{slug}/quiz/submit
```
Updates `user_learning_state`: `quiz_passed`, `best_quiz_score`.

- Auth: `Bearer <access_token>`
- Body:
```json
{
  "answers": [
    { "question_id": "uuid", "answer_id": "uuid" }
  ]
}
```
- Returns `200`:
```json
{
  "score": 80,
  "passed": true,
  "best_score": 80,
  "correct_answers": { "question_uuid": "answer_uuid" }
}
```

---

### Get Task Slides
```
GET /api/scenarios/{slug}/task
```
- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "order": 1,
    "title": "Wykonaj swap ETH → USDC",
    "content": "Przejdź do giełdy i..."
  }
]
```

---

### Complete Task
```
POST /api/scenarios/{slug}/task/complete
```
Marks `task_passed = true`. Grants XP, token reward (credited to the user's wallet), and the badge configured on the scenario (if any — idempotent, won't double-award).

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
{
  "message": "Task completed",
  "xp_gained": 150,
  "badges_earned": ["wallet-rookie"]
}
```

Badges per scenario:
| Scenario slug | Badge key |
|---|---|
| `intro` | `wallet-rookie` (+50 XP) |
| `defi` | `dex-explorer` (+100 XP) |
| `transfers` | — |

---

## Market

### List Coins
```
GET /api/coins
```
Current price is computed dynamically from `liquidity_pool.reserve_b / reserve_a`.

- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "name": "Ethereum",
    "symbol": "ETH",
    "icon_url": "https://...",
    "price": "1823.45"
  }
]
```

---

### List Liquidity Pools
```
GET /api/market/pools
```
- Auth: `Bearer <access_token>`
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "coin_a": { "symbol": "ETH" },
    "coin_b": { "symbol": "USDC" },
    "reserve_a": "100.000000",
    "reserve_b": "182345.000000",
    "price": "1823.45",
    "fee_pct": "0.003"
  }
]
```

---

### Create Swap (Trade)
```
POST /api/exchange
```
Executes an AMM swap (`x * y = k`) with BFS multi-hop routing. Updates pool reserves. Awards 10 XP to the user; first ever swap also awards the `wallet-rookie` badge (+50 XP).

- Auth: `Bearer <access_token>`
- Body:
```json
{
  "from_coin_id": "uuid",
  "to_coin_id": "uuid",
  "from_amount": "1.5",
  "min_to_amount": "2700.00"
}
```
`min_to_amount` is optional — if provided and `to_amount < min_to_amount` the request is rejected (slippage guard).

- Returns `201`:
```json
{
  "id": "uuid",
  "from_coin": { "id": "uuid", "symbol": "ETH", "name": "Ethereum" },
  "to_coin": { "id": "uuid", "symbol": "USDC", "name": "USD Coin" },
  "from_amount": "1.500000",
  "to_amount": "2729.670000",
  "slippage": "0.00000100",
  "fee_amount": "0.004500",
  "xp_gained": 10.0,
  "created_at": "2026-04-09T12:00:00Z",
  "route": [
    { "id": "uuid", "symbol": "ETH", "name": "Ethereum" },
    { "id": "uuid", "symbol": "USDC", "name": "USD Coin" }
  ]
}
```

---

### Exchange History (My Trades)
```
GET /api/exchange/history
```
- Auth: `Bearer <access_token>`
- Query params:
  - `page=1`, `page_size=20`
  - `since` — ISO 8601 datetime (UTC); returns only trades at or after this timestamp (e.g. `2026-04-16T00:00:00Z`)
- Returns `200`: paginated array of exchange objects (current user only), including `xp_gained` per trade

---

### Exchange History (All Trades)
```
GET /api/exchange/history/all
```
Returns the global trade history across all actors (users + agents), sorted by date descending.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=50` (max `200`)
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "actor_id": "uuid",
    "from_coin": { "id": "uuid", "symbol": "ETH", "name": "Ethereum" },
    "to_coin": { "id": "uuid", "symbol": "USDC", "name": "USD Coin" },
    "from_amount": "1.500000",
    "to_amount": "2729.670000",
    "slippage": "0.00000100",
    "fee_amount": "0.004500",
    "xp_gained": 0.0,
    "created_at": "2026-04-09T12:00:00Z",
    "route": []
  }
]
```

---

### Transfer Tokens
```
POST /api/transfer
```
Transfers tokens from the authenticated user's wallet to another user by wallet address.

- Auth: `Bearer <access_token>`
- Body:
```json
{
  "to_wallet_address": "0xABC...",
  "coin_id": "uuid",
  "amount": "1.0"
}
```
- Returns `200`:
```json
{
  "coin": { "id": "uuid", "symbol": "ETH", "name": "Ethereum" },
  "amount": "1.000000",
  "to_wallet_address": "0xABC..."
}
```

---

## Leaderboard

### XP Ranking
```
GET /api/leaderboard/xp
```
- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=20`
- Returns `200`:
```json
[
  { "rank": 1, "user_id": "uuid", "full_name": "Jan K.", "avatar_url": "...", "xp": 4200, "level": 7 }
]
```

---

### Trading Ranking
```
GET /api/leaderboard/trading
```
Ranked by total portfolio value in USD. All coins are converted to USD using current pool reserve prices (coins with no USDC path are excluded). This reflects the true multi-asset portfolio value, not only the USDC balance.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=20`
- Returns `200`:
```json
[
  { "rank": 1, "user_id": "uuid", "full_name": "Jan K.", "avatar_url": "...", "portfolio_value_usdc": "15230.50" }
]
```

---

## Seasons

### List All Seasons
```
GET /api/seasons/
```
Returns all seasons (current + past), ordered by `starts_at` descending.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=20` (max `100`)
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "starts_at": "2026-03-01T06:00:00Z",
    "ends_at": "2026-04-01T06:00:00Z",
    "is_current": false,
    "xp_reward_1st": 1000.0,
    "xp_reward_2nd": 500.0,
    "xp_reward_3rd": 250.0,
    "badge_id": "uuid | null",
    "finalized_at": "2026-04-01T06:00:00Z"
  }
]
```

---

### Get Current Season
```
GET /api/seasons/current
```
Returns the active season with a live gain ranking computed from current portfolio values vs start-of-season snapshots.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=50` (max `200`)
- Returns `200`:
```json
{
  "id": "uuid",
  "starts_at": "2026-04-01T06:00:00Z",
  "ends_at": "2026-05-01T18:00:00Z",
  "is_current": true,
  "xp_reward_1st": 1000.0,
  "xp_reward_2nd": 500.0,
  "xp_reward_3rd": 250.0,
  "badge_id": "uuid | null",
  "finalized_at": null,
  "ranking": [
    {
      "rank": 1,
      "user_id": "uuid",
      "full_name": "Jan K.",
      "avatar_url": "...",
      "portfolio_value_usdc": "15230.50",
      "portfolio_snapshot_usdc": "10000.00",
      "portfolio_gain_usdc": "5230.50"
    }
  ]
}
```

---

### Get Season by ID
```
GET /api/seasons/{season_id}
```
Full detail for any season (current or past) with paginated ranking.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=50` (max `200`)
- Returns `200`: same shape as current season response
- Returns `404` if season not found

---

## Events

### List Events
```
GET /api/events
```
Returns LLM-generated market events, ordered by `created_at` descending.

- Auth: `Bearer <access_token>`
- Query params: `page=1`, `page_size=20` (max `100`)
- Returns `200`:
```json
[
  {
    "id": "uuid",
    "title": "Flash Crash na ETH",
    "content": "Duży portfel sprzedał 10 000 ETH w ciągu 5 minut...",
    "event_type": "crash",
    "severity": 8.0,
    "status": "active",
    "is_follow_up": false,
    "anchor_event_id": null,
    "follow_up_streak": 0,
    "created_at": "2026-04-09T14:32:00Z"
  }
]
```

---

## WebSockets

All WebSocket connections require a valid JWT passed as a query parameter: `?token=<access_token>`.

### Chat Room
```
WS /api/ws/room/{room_id}?token=<access_token>
```
Authenticated chat room with presence tracking.

**Incoming messages (client → server):**
```json
{ "type": "message", "content": "Hello!" }
```

**Outgoing events (server → client):**
```json
{ "type": "presence", "event": "joined", "user_id": "uuid" }
{ "type": "presence", "event": "left", "user_id": "uuid" }
{ "type": "message", "room": "room_id", "user_id": "uuid", "content": "Hello!" }
```

---

### Market Ticker
```
WS /api/ws/market?token=<access_token>
```
Pushed on every liquidity pool change (after any swap — by user or agent).

**Message format:**
```json
{
  "type": "price_update",
  "coin_id": "uuid",
  "symbol": "ETH",
  "price": "1891.20",
  "change_pct": "3.71"
}
```

---

### Event Feed
```
WS /api/ws/events?token=<access_token>
```
Pushed when the backend LLM generates a new market event.

**Message format:**
```json
{
  "type": "market_event",
  "id": "uuid",
  "title": "Flash Crash na ETH",
  "content": "Duży portfel sprzedał 10 000 ETH w ciągu 5 minut, powodując gwałtowny spadek ceny.",
  "event_type": "crash",
  "severity": 8,
  "status": "active",
  "created_at": "2026-04-09T14:32:00Z"
}
```

---

### Portfolio Updates
```
WS /api/ws/portfolio?token=<access_token>
```
Pushed to the authenticated user when coin prices change, updating the value of their holdings.

**Message format:**
```json
{
  "type": "portfolio_update",
  "balances": [
    { "coin_id": "uuid", "symbol": "ETH", "amount": "2.5", "value_usdc": "4728.00" }
  ],
  "total_value_usdc": "5230.50"
}
```

---

## Error Responses

All errors follow a consistent format:

```json
{
  "detail": "Human-readable error message"
}
```

| Status | Meaning |
|--------|---------|
| `400` | Bad Request — invalid input |
| `401` | Unauthorized — missing or invalid token |
| `403` | Forbidden — insufficient permissions |
| `404` | Not Found |
| `409` | Conflict — e.g. duplicate resource |
| `429` | Too Many Requests — rate limit exceeded |
| `500` | Internal Server Error |
