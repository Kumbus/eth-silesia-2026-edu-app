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
    ('80000000-0000-0000-0000-000000000005', 'agent', 'https://example.com/icons/balanced.png');

-- Dev users
INSERT INTO users (id, email, full_name, wallet_address, xp, level, is_active, is_verified, actor_id) VALUES
    ('90000000-0000-0000-0000-000000000001', 'alicja@example.com', 'Alicja', '0x1111111111111111111111111111111111111111', 150.0, 2, true, true, '80000000-0000-0000-0000-000000000001'),
    ('90000000-0000-0000-0000-000000000002', 'bartek@example.com', 'Bartek', '0x2222222222222222222222222222222222222222',  40.0, 1, true, true, '80000000-0000-0000-0000-000000000002');

-- Dev agents
INSERT INTO agents (id, agent_key, name, description, strategy_type, system_prompt, actor_id) VALUES
    (
        'a0000000-0000-0000-0000-000000000001',
        'save',
        'Save',
        'A defensive agent that protects capital and prefers stablecoins or patience when uncertainty rises.',
        'conservative',
        'Preserve capital first, reduce volatility, and prefer hold or stablecoins when uncertainty increases.',
        '80000000-0000-0000-0000-000000000003'
    ),
    (
        'a0000000-0000-0000-0000-000000000002',
        'risk',
        'Risk',
        'An aggressive agent that looks for stronger moves and accepts volatility for potential upside.',
        'aggressive',
        'Look for stronger opportunities, accept volatility, and rotate toward the asset most likely to benefit from the event.',
        '80000000-0000-0000-0000-000000000004'
    ),
    (
        'a0000000-0000-0000-0000-000000000003',
        'balanced',
        'Balanced',
        'A balanced agent that mixes caution with market exposure and avoids extreme decisions.',
        'balanced',
        'Combine stability with moderate market exposure. Prefer hold when the signal is weak or mixed.',
        '80000000-0000-0000-0000-000000000005'
    );

-- Liquidity pools
INSERT INTO liquidity_pools (id, coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES
    ('c0000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002', 120.0,    384000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000003', 100.0,    318000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000003', 250000.0, 249500.0, 0.001);

-- Actor coin balances
INSERT INTO actor_coin_balances (actor_id, coin_id, amount) VALUES
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001',   0.15),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002', 120.0),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000003',  50.0),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001',   0.08),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002',  42.5),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001',   1.2),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', 7000.0),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000003', 2200.0),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000001',   9.0),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000002',  900.0),
    ('80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000003',  600.0),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000001',   4.5),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000002', 2600.0),
    ('80000000-0000-0000-0000-000000000005', '20000000-0000-0000-0000-000000000003', 2600.0);

-- Exchanges
INSERT INTO exchanges (id, actor_id, from_coin_id, to_coin_id, from_amount, to_amount, fee_amount) VALUES
    ('d0000000-0000-0000-0000-000000000001', '80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002',  0.01,  31.92, 0.03),
    ('d0000000-0000-0000-0000-000000000002', '80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000003', 10.0,    9.99, 0.01),
    ('d0000000-0000-0000-0000-000000000003', '80000000-0000-0000-0000-000000000004', '20000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001', 63.6,    0.02, 0.19);

-- Events
INSERT INTO events (id, title, content, event_type, severity, status) VALUES
    ('b0000000-0000-0000-0000-000000000001', 'Wallet security workshop', 'A new learning module reminds users to protect their seed phrase and verify every address before sending funds.', 'news', 3.0, 'active'),
    ('b0000000-0000-0000-0000-000000000002', 'Higher DeFi activity',     'Participants are comparing liquidity pools and checking how trading fees affect a swap outcome.',                'pump', 6.0, 'active');

-- Agent actions
INSERT INTO agent_actions (id, agent_id, event_id, exchange_id, decision_type, reason, status) VALUES
    ('e0000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'b0000000-0000-0000-0000-000000000001', NULL,                                       'hold', 'Save chooses to wait and emphasizes checking security basics before taking more risk.', 'proposed'),
    ('e0000000-0000-0000-0000-000000000002', 'a0000000-0000-0000-0000-000000000002', NULL,                                    'd0000000-0000-0000-0000-000000000003', 'swap', 'Risk reacts to stronger DeFi activity and demonstrates a DAI to ETH swap.',             'executed');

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
