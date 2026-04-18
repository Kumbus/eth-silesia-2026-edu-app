-- =============================================================
-- DEV FIXTURE DATA - documentation only.
-- Data is seeded at backend startup via Backend/app/seed.py.
-- Table names, UUID PKs, and columns match the SQLAlchemy ORM.
-- =============================================================

\set ON_ERROR_STOP on

BEGIN;

-- Dev actors
INSERT INTO actors (id, actor_type, icon_url) VALUES
    ('80000000-0000-0000-0000-000000000001', 'user',  'https://example.com/icons/alicja.png'),
    ('80000000-0000-0000-0000-000000000002', 'user',  'https://example.com/icons/bartek.png'),
    ('80000000-0000-0000-0000-000000000003', 'agent', 'https://example.com/icons/save.png'),
    ('80000000-0000-0000-0000-000000000004', 'agent', 'https://example.com/icons/risk.png'),
    ('80000000-0000-0000-0000-000000000005', 'agent', 'https://example.com/icons/balanced.png'),
    ('80000000-0000-0000-0000-000000000006', 'market-maker', 'https://example.com/icons/market-maker.png');

-- Dev users
INSERT INTO users (id, email, full_name, wallet_address, xp, level, is_active, is_verified, actor_id) VALUES
    ('90000000-0000-0000-0000-000000000001', 'alicja@example.com', 'Alicja', '0x1111111111111111111111111111111111111111', 150.0, 2, true, true, '80000000-0000-0000-0000-000000000001'),
    ('90000000-0000-0000-0000-000000000002', 'bartek@example.com', 'Bartek', '0x2222222222222222222222222222222222222222',  40.0, 1, true, true, '80000000-0000-0000-0000-000000000002');

-- Dev agents
INSERT INTO agents (id, agent_key, name, description, strategy_type, system_prompt, actor_id) VALUES
    (
        'a0000000-0000-0000-0000-000000000001',
        'save',
        'Save Agent',
        'Capital-preservation profile with large stablecoin reserves.',
        'conservative',
        'You are a save-style agent. Preserve capital first, reduce volatility when uncertainty rises, and prioritize avoiding major drawdowns over chasing upside. When the event clearly makes one available asset safer or more resilient, rotate defensively into that asset. Hold when no clear defensive improvement exists or the signal is weak, ambiguous, or unsupported.',
        '80000000-0000-0000-0000-000000000003'
    ),
    (
        'a0000000-0000-0000-0000-000000000002',
        'risk',
        'Risk Agent',
        'Upside-seeking profile willing to rotate out of stables.',
        'aggressive',
        'You are a risk-style agent. Seek upside aggressively, tolerate volatility, and rotate into the asset most likely to benefit when the catalyst is constructive. Act on credible opportunities even when the edge is not perfect. Hold only when the event is neutral, contradictory, or no executable trade is justified by the provided context.',
        '80000000-0000-0000-0000-000000000004'
    ),
    (
        'a0000000-0000-0000-0000-000000000003',
        'balanced',
        'Balanced Agent',
        'Moderate profile with both stable reserves and volatile exposure.',
        'balanced',
        'You are a balanced agent. Sit between the save and risk styles: protect against obvious downside, but take moderate, executable risk when a catalyst creates a credible edge. On clear constructive catalysts, add some exposure to the asset most likely to benefit; on clear defensive catalysts, trim risk into stables. Hold when the signal is mixed, already priced in, or unsupported by the available context.',
        '80000000-0000-0000-0000-000000000005'
    );

-- Liquidity pools
INSERT INTO liquidity_pools (id, coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES
    ('c0000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002',   800.0, 2400000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000002', 18000.0, 2700000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000004',   250.0,    5000.0, 0.003);

-- Actor coin balances
INSERT INTO actor_coin_balances (actor_id, coin_id, amount) VALUES
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001',   0.15),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002', 120.0),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000003',  50.0),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001',   0.08),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002',  42.5),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', 1600.0),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001',   0.7),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000004',   8.0),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000002', 1100.0),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000001',   1.2),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000004',  18.0),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000002', 1300.0),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000001',   0.95),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000004',  12.0);

-- Exchanges
INSERT INTO exchanges (id, actor_id, from_coin_id, to_coin_id, from_amount, to_amount, slippage, fee_amount, created_at, updated_at) VALUES
    ('d0000000-0000-0000-0000-000000000001', '80000000-0000-0000-0000-000000000006', '20000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001', 500.0, 0.18, 0.0, 1.5, '2026-04-15T10:04:00+00:00', '2026-04-15T10:04:00+00:00'),
    ('d0000000-0000-0000-0000-000000000002', '80000000-0000-0000-0000-000000000006', '20000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000002',   5.0, 735.0, 0.0, 2.2, '2026-04-15T10:08:00+00:00', '2026-04-15T10:08:00+00:00');

-- Events
INSERT INTO events (id, title, content, event_type, severity, status, is_follow_up, follow_up_streak, created_at, updated_at) VALUES
    ('00000000-0000-4000-8000-000000000001', 'ETH validators approve fee-market tune-up',       'Ethereum validators coordinate around a small fee-market tune-up, improving execution predictability without changing staking rewards.',        'news', 5.0, 'active', false, 0, '2026-04-15T09:00:00+00:00', '2026-04-15T09:00:00+00:00'),
    ('00000000-0000-4000-8000-000000000002', 'Stable pools absorb a wave of defensive flow',     'Stablecoin pools receive a wave of defensive deposits after traders trim volatile exposure before a macro data release.',                      'news', 5.0, 'active', false, 0, '2026-04-15T09:10:00+00:00', '2026-04-15T09:10:00+00:00'),
    ('00000000-0000-4000-8000-000000000003', 'SOL app revenue jumps after wallet campaign',      'Solana application revenue rises after a wallet campaign brings new users into on-chain consumer apps and raises short-term risk appetite.',    'news', 5.0, 'active', false, 0, '2026-04-15T09:20:00+00:00', '2026-04-15T09:20:00+00:00');

-- Agent actions
INSERT INTO agent_actions (id, agent_id, event_id, exchange_id, decision_type, reason, status, created_at, updated_at) VALUES
    ('e0000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', '00000000-0000-4000-8000-000000000001', NULL,                                       'hold', 'Signal was mixed and defensive reserves were already high.',             'executed', '2026-04-15T10:00:00+00:00', '2026-04-15T10:00:00+00:00'),
    ('e0000000-0000-0000-0000-000000000002', 'a0000000-0000-0000-0000-000000000002', '00000000-0000-4000-8000-000000000003', 'd0000000-0000-0000-0000-000000000001', 'swap', 'Rotated into upside after a constructive adoption signal.',              'executed', '2026-04-15T10:03:00+00:00', '2026-04-15T10:03:00+00:00'),
    ('e0000000-0000-0000-0000-000000000003', 'a0000000-0000-0000-0000-000000000003', '00000000-0000-4000-8000-000000000002', NULL,                                       'hold', 'Held while waiting for a catalyst with clearer execution edge.',          'executed', '2026-04-15T10:06:00+00:00', '2026-04-15T10:06:00+00:00');

-- User learning states
INSERT INTO user_learning_states (user_id, scenario_id, theory_passed, quiz_passed, best_quiz_score, task_passed) VALUES
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', true,  true,  100.0, true),
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000002', true,  true,   50.0, false),
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000003', false, false,   0.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000001', true,  false,  50.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000002', false, false,   0.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000003', false, false,   0.0, false);

-- User badges
INSERT INTO user_badges (user_id, badge_id) VALUES
    ('90000000-0000-0000-0000-000000000001', '30000000-0000-0000-0000-000000000001'),
    ('90000000-0000-0000-0000-000000000001', '30000000-0000-0000-0000-000000000002'),
    ('90000000-0000-0000-0000-000000000002', '30000000-0000-0000-0000-000000000001');

COMMIT;
