# ERD rationale

## Project context
The application is a **gamified educational platform for learning blockchain/web3**.  
Blockchain behavior is **simulated on the backend**, so the ERD is designed for:
- learning flow
- gamification
- simplified wallet / trading / DeFi simulation
- AI/agent actions

---

## Core modeling decisions

## 1. `actor` as parent for `user` and `agent`
We use a shared `actor` entity because both users and agents can participate in the same blockchain-like economy.

### Why
Both `user` and `agent` may need:
- balances
- actions
- interactions with events / exchanges

### Result
- `actor` = common parent
- `user` and `agent` = specializations

This avoids duplicating balance or transaction-related structures.

---

## 2. Scenario content is split into theory, quiz, and task
Each scenario consists of:
- **theory**: text shown slide by slide
- **quiz**
- **task**: instruction + user input + custom validation

This division is intentional because these parts behave differently in the app.

---

## 3. `theory_slide` and `task_slide` stay separate
There was consideration to merge them into one generic slide table, but final decision was to **keep them separate**.

### Why
Tasks are not just static educational text:
- a task may have **multiple screens**
- a task requires **input from the user**
- validation is handled in frontend/backend logic
- task flow is conceptually different from theory flow

### Conclusion
Keeping separate tables is simpler and clearer for MVP:
- `theory_slide` = passive educational content
- `task_slide` = task-related screens

---

## 4. Task logic is not fully modeled in DB
Tasks are too distinct to encode fully in the schema.

### Why
Different tasks may require very different validation logic, e.g.:
- wallet creation
- transfer simulation
- DEX interaction

Trying to store full task validation structure in DB would overcomplicate the model.

### Conclusion
The database stores:
- task content/screens
- scenario linkage

But actual validation logic lives in:
- frontend
- backend

---

## 5. Scenario flow is partly enforced in application logic
The ERD does not fully model one unified global step flow across theory, quiz, and task.

### Why
For MVP/hackathon simplicity, it is acceptable that application logic knows the sequence, for example:
- theory
- quiz
- task

### Consequence
The model is less flexible, but simpler to implement quickly.

---

## 6. `sort_order` should be used instead of `order`
Ordering columns should be called `sort_order` rather than `order`.

### Why
- clearer meaning
- avoids awkward naming around SQL keyword-like terminology
- better readability

---

## 7. User progress is tracked per scenario
A user needs scenario-specific progress state.

### Why
The platform is built around educational scenarios, so progress must be stored relative to scenario completion.

Typical state includes:
- theory passed
- quiz passed
- task passed
- best quiz score

This supports:
- progress gating
- frontend display of learning path
- reward logic

---

## 8. Join tables need composite keys / uniqueness
Several relationship tables should enforce uniqueness.

### Important examples
- `user_badge (user_id, badge_id)`
- `user_learning_state (user_id, scenario_id)`
- `actor_coin_balance (actor_id, coin_id)`

### Why
Without such constraints, the database could allow duplicates that are invalid from business perspective.

---

## 9. `actor_coin_balance` is modeled separately
Balances are stored in a dedicated relation between actor and coin.

### Why
An actor can hold many coins, and a coin can belong to many actors.

This is a natural many-to-many with an amount attribute:
- `actor`
- `coin`
- `amount`

This supports:
- user wallets
- agent wallets
- future extensibility

---

## 10. Exchange model is intentionally simplified
The exchange/swap model is simplified for MVP.

Current decision:
- `exchange` stores the trade result
- pool can be identified by joining on coin pair
- no `liquidity_pool_id` is required for now

### Why
The current assumption is:
- there is **one pool per coin pair**

So backend can determine the pool using:
- `from_coin_id`
- `to_coin_id`

### Implication
This is acceptable only if the schema enforces:
- one unique pool per pair
- canonical pair order

---

## 11. `liquidity_pool_id` is not needed in `exchange` for current MVP
There was discussion whether `exchange` should reference `liquidity_pool`.

### Final rationale
Not necessary in current scope because:
- there is only one pool per pair
- the correct pool can be found through coins

### When it would become necessary
Only if later the system supports:
- multiple pools for same pair
- multiple fee tiers
- more realistic DEX routing/history

---


## 12. `liquidity_pool` should enforce one pool per pair
Because pool lookup is based on coin pair, the schema should guarantee uniqueness.

### Recommended rule
- canonical ordering: `coin_a_id < coin_b_id`
- unique `(coin_a_id, coin_b_id)`

### Why
This makes pair lookup deterministic and avoids ambiguous joins.

---

## 13. Gamification is modeled explicitly
Gamification is a first-class part of the platform.

### Why
The product includes:
- XP
- levels
- badges

So these need dedicated structures:
- user XP / level
- badge
- user_badge

This supports:
- progression
- rewards
- user motivation

---

## 14. Agent behavior is modeled explicitly
Agents are not just cosmetic entities; they can act in the simulation.

### Why
The platform may include AI/game-like behaviors such as:
- reacting to events
- making decisions
- performing exchanges

So `agent_action` exists to record:
- what the agent decided
- why
- status / execution result
- relation to event or exchange

This supports:
- explainability
- debugging
- gamified AI interactions

---

## Final rationale summary
The ERD is intentionally designed for:
- **fast MVP delivery**
- **clear separation of educational flow and simulation**
- **simple but extensible blockchain/game mechanics**

Main principles:
- keep user and agent under shared `actor`
- keep theory and task separate
- let frontend/backend handle complex task validation
- use simplified DEX assumptions
- encode progress and gamification explicitly
- prioritize clarity and hackathon speed over maximum normalization/flexibility