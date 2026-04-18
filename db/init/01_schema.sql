-- =============================================================
-- REFERENCE SCHEMA — mirrors the SQLAlchemy ORM models exactly.
-- This file is for documentation only.
-- The schema is created at runtime by SQLAlchemy (create_all).
-- =============================================================

-- ── actors ───────────────────────────────────────────────────
CREATE TABLE actors (
    id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_type  varchar(50) NOT NULL,
    icon_url    varchar(2048)
);

-- ── coins ────────────────────────────────────────────────────
CREATE TABLE coins (
    id       uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    name     varchar(100) NOT NULL,
    symbol   varchar(20)  NOT NULL UNIQUE,
    icon_url varchar(2048)
);

-- ── scenarios ────────────────────────────────────────────────
CREATE TABLE scenarios (
    id                   uuid           PRIMARY KEY DEFAULT gen_random_uuid(),
    slug                 varchar(100)   NOT NULL UNIQUE,
    title                varchar(255)   NOT NULL,
    "order"              integer        NOT NULL DEFAULT 0,
    xp_reward            float          NOT NULL DEFAULT 150.0,
    token_reward_coin_id uuid           REFERENCES coins(id) ON DELETE SET NULL,
    token_reward_amount  numeric(36,18)
);
CREATE INDEX idx_scenarios_slug ON scenarios (slug);

-- ── badges ───────────────────────────────────────────────────
CREATE TABLE badges (
    id        uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    badge_key varchar(100) NOT NULL UNIQUE,
    name      varchar(255) NOT NULL,
    content   text         NOT NULL,
    xp        float        NOT NULL DEFAULT 0.0,
    icon_url  varchar(2048)
);
CREATE INDEX idx_badges_badge_key ON badges (badge_key);

-- ── users ────────────────────────────────────────────────────
CREATE TABLE users (
    id                uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at        timestamptz  NOT NULL DEFAULT now(),
    updated_at        timestamptz  NOT NULL DEFAULT now(),
    email             varchar(255) NOT NULL UNIQUE,
    full_name         varchar(255),
    avatar_url        varchar(2048),
    is_active         boolean      NOT NULL DEFAULT true,
    is_verified       boolean      NOT NULL DEFAULT false,
    is_superuser      boolean      NOT NULL DEFAULT false,
    accepted_terms_at timestamptz,
    wallet_address    varchar(255) UNIQUE,
    xp                float        NOT NULL DEFAULT 0.0,
    level             integer      NOT NULL DEFAULT 1,
    login_streak      integer      NOT NULL DEFAULT 0,
    last_login_at     timestamptz,
    actor_id          uuid         UNIQUE REFERENCES actors(id) ON DELETE SET NULL
);
CREATE INDEX idx_users_email    ON users (email);
CREATE INDEX idx_users_actor_id ON users (actor_id);

-- ── refresh_tokens ───────────────────────────────────────────
CREATE TABLE refresh_tokens (
    id         uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    user_id    uuid        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash varchar(64) NOT NULL,
    expires_at timestamptz NOT NULL,
    revoked    boolean     NOT NULL DEFAULT false,
    user_agent varchar(512),
    ip_address varchar(45)
);
CREATE INDEX idx_refresh_tokens_user_id    ON refresh_tokens (user_id);
CREATE INDEX idx_refresh_tokens_token_hash ON refresh_tokens (token_hash);

-- ── oauth_accounts ───────────────────────────────────────────
CREATE TABLE oauth_accounts (
    id               uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now(),
    user_id          uuid        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider         varchar(50)  NOT NULL,
    provider_user_id varchar(255) NOT NULL,
    provider_email   varchar(255),
    CONSTRAINT uq_oauth_provider_user UNIQUE (provider, provider_user_id)
);
CREATE INDEX idx_oauth_accounts_user_id ON oauth_accounts (user_id);

-- ── actor_coin_balances ───────────────────────────────────────
CREATE TABLE actor_coin_balances (
    actor_id uuid          NOT NULL REFERENCES actors(id) ON DELETE CASCADE,
    coin_id  uuid          NOT NULL REFERENCES coins(id)  ON DELETE CASCADE,
    amount   numeric(28,8) NOT NULL DEFAULT 0,
    PRIMARY KEY (actor_id, coin_id)
);

-- ── exchanges ────────────────────────────────────────────────
CREATE TABLE exchanges (
    id           uuid          PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id     uuid          NOT NULL REFERENCES actors(id) ON DELETE CASCADE,
    from_coin_id uuid          NOT NULL REFERENCES coins(id),
    to_coin_id   uuid          NOT NULL REFERENCES coins(id),
    from_amount  numeric(28,8) NOT NULL,
    to_amount    numeric(28,8) NOT NULL,
    slippage     numeric(28,8) NOT NULL DEFAULT 0,
    fee_amount   numeric(28,8) NOT NULL,
    created_at   timestamptz   NOT NULL DEFAULT now(),
    updated_at   timestamptz   NOT NULL DEFAULT now()
);
CREATE INDEX idx_exchanges_actor_id ON exchanges (actor_id);

-- ── liquidity_pools ──────────────────────────────────────────
CREATE TABLE liquidity_pools (
    id        uuid           PRIMARY KEY DEFAULT gen_random_uuid(),
    coin_a_id uuid           NOT NULL REFERENCES coins(id),
    coin_b_id uuid           NOT NULL REFERENCES coins(id),
    reserve_a numeric(28,8)  NOT NULL,
    reserve_b numeric(28,8)  NOT NULL,
    fee_pct   numeric(10,6)  NOT NULL DEFAULT 0.003,
    CONSTRAINT uq_pool_pair UNIQUE (coin_a_id, coin_b_id)
);

-- ── theory_slides ────────────────────────────────────────────
CREATE TABLE theory_slides (
    id          uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    scenario_id uuid         NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    title       varchar(255) NOT NULL,
    content     text         NOT NULL,
    "order"     integer      NOT NULL DEFAULT 0
);
CREATE INDEX idx_theory_slides_scenario_id ON theory_slides (scenario_id);

-- ── quiz_questions ───────────────────────────────────────────
CREATE TABLE quiz_questions (
    id          uuid    PRIMARY KEY DEFAULT gen_random_uuid(),
    scenario_id uuid    NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    content     text    NOT NULL,
    "order"     integer NOT NULL DEFAULT 0
);
CREATE INDEX idx_quiz_questions_scenario_id ON quiz_questions (scenario_id);

-- ── quiz_answers ─────────────────────────────────────────────
CREATE TABLE quiz_answers (
    id          uuid    PRIMARY KEY DEFAULT gen_random_uuid(),
    question_id uuid    NOT NULL REFERENCES quiz_questions(id) ON DELETE CASCADE,
    content     text    NOT NULL,
    is_correct  boolean NOT NULL DEFAULT false,
    "order"     integer NOT NULL DEFAULT 0,
    explanation text
);
CREATE INDEX idx_quiz_answers_question_id ON quiz_answers (question_id);

-- ── task_slides ──────────────────────────────────────────────
CREATE TABLE task_slides (
    id          uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    scenario_id uuid         NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    title       varchar(255) NOT NULL,
    content     text         NOT NULL,
    "order"     integer      NOT NULL DEFAULT 0
);
CREATE INDEX idx_task_slides_scenario_id ON task_slides (scenario_id);

-- ── user_learning_states ─────────────────────────────────────
CREATE TABLE user_learning_states (
    user_id         uuid        NOT NULL REFERENCES users(id)     ON DELETE CASCADE,
    scenario_id     uuid        NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    theory_passed   boolean     NOT NULL DEFAULT false,
    quiz_passed     boolean     NOT NULL DEFAULT false,
    task_passed     boolean     NOT NULL DEFAULT false,
    best_quiz_score float       NOT NULL DEFAULT 0.0,
    updated_at      timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, scenario_id)
);

-- ── user_badges ──────────────────────────────────────────────
CREATE TABLE user_badges (
    user_id   uuid        NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    badge_id  uuid        NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
    earned_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, badge_id),
    CONSTRAINT uq_user_badge UNIQUE (user_id, badge_id)
);

-- ── events ───────────────────────────────────────────────────
CREATE TABLE events (
    id         uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at timestamptz  NOT NULL DEFAULT now(),
    updated_at timestamptz  NOT NULL DEFAULT now(),
    title      varchar(255) NOT NULL,
    content    text         NOT NULL,
    event_type varchar(50)  NOT NULL,
    severity   float        NOT NULL DEFAULT 5.0,
    status     varchar(50)  NOT NULL DEFAULT 'active',
    topic      varchar(100),
    is_follow_up    boolean NOT NULL DEFAULT false,
    anchor_event_id uuid
        CONSTRAINT fk_events_anchor_event_id REFERENCES events(id) ON DELETE SET NULL,
    follow_up_streak integer NOT NULL DEFAULT 0,
    CONSTRAINT chk_events_follow_up_streak_range CHECK (
        follow_up_streak >= 0 AND follow_up_streak <= 2
    ),
    CONSTRAINT chk_events_follow_up_streak_consistency CHECK (
        (is_follow_up AND follow_up_streak >= 1)
        OR (NOT is_follow_up AND follow_up_streak = 0)
    )
);

-- ── agents ───────────────────────────────────────────────────
CREATE TABLE agents (
    id            uuid         PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at    timestamptz  NOT NULL DEFAULT now(),
    updated_at    timestamptz  NOT NULL DEFAULT now(),
    agent_key     varchar(100) NOT NULL UNIQUE,
    name          varchar(255) NOT NULL,
    description   text         NOT NULL DEFAULT '',
    strategy_type varchar(50)  NOT NULL,
    system_prompt text         NOT NULL DEFAULT '',
    actor_id      uuid         NOT NULL UNIQUE REFERENCES actors(id) ON DELETE CASCADE
);
CREATE INDEX idx_agents_agent_key ON agents (agent_key);
CREATE INDEX idx_agents_actor_id  ON agents (actor_id);

-- ── agent_actions ────────────────────────────────────────────
CREATE TABLE agent_actions (
    id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at    timestamptz NOT NULL DEFAULT now(),
    updated_at    timestamptz NOT NULL DEFAULT now(),
    agent_id      uuid        NOT NULL REFERENCES agents(id)    ON DELETE CASCADE,
    event_id      uuid                 REFERENCES events(id)    ON DELETE SET NULL,
    exchange_id   uuid                 REFERENCES exchanges(id) ON DELETE SET NULL,
    decision_type varchar(50) NOT NULL,
    reason        text        NOT NULL DEFAULT '',
    status        varchar(50) NOT NULL DEFAULT 'pending'
);
CREATE INDEX idx_agent_actions_agent_id ON agent_actions (agent_id);

-- ── seasons ───────────────────────────────────────────────────
CREATE TABLE seasons (
    id                     uuid          PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at             timestamptz   NOT NULL DEFAULT now(),
    updated_at             timestamptz   NOT NULL DEFAULT now(),
    starts_at              timestamptz   NOT NULL,
    ends_at                timestamptz   NOT NULL,
    is_current             boolean       NOT NULL DEFAULT false,
    xp_reward_1st          float         NOT NULL DEFAULT 1000.0,
    xp_reward_2nd          float         NOT NULL DEFAULT 500.0,
    xp_reward_3rd          float         NOT NULL DEFAULT 250.0,
    badge_id               uuid          REFERENCES badges(id) ON DELETE SET NULL,
    finalized_at           timestamptz
);

-- ── season_user_snapshots ─────────────────────────────────────
-- snapshot_type: 'start' (taken when season begins) | 'end' (taken at finalization)
-- gain per user = end.portfolio_usdc - start.portfolio_usdc
CREATE TABLE season_user_snapshots (
    season_id       uuid          NOT NULL REFERENCES seasons(id) ON DELETE CASCADE,
    user_id         uuid          NOT NULL REFERENCES users(id)   ON DELETE CASCADE,
    snapshot_type   varchar(10)   NOT NULL,   -- 'start' | 'end'
    portfolio_usdc  numeric(28,8) NOT NULL DEFAULT 0,
    PRIMARY KEY (season_id, user_id, snapshot_type)
);
