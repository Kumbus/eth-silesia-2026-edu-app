-- =============================================================
-- DEV FIXTURE DATA — documentation only.
-- Data is seeded at backend startup via app/seed.py.
-- Table names, UUID PKs, and columns match the SQLAlchemy ORM.
-- =============================================================

\set ON_ERROR_STOP on

BEGIN;

-- ── Actors ──────────────────────────────────────────────────
INSERT INTO actors (id, actor_type, icon_url) VALUES
    ('80000000-0000-0000-0000-000000000001', 'user',  'https://example.com/icons/alicja.png'),
    ('80000000-0000-0000-0000-000000000002', 'user',  'https://example.com/icons/bartek.png'),
    ('80000000-0000-0000-0000-000000000003', 'agent', 'https://example.com/icons/satoshi.png');

-- ── Users ───────────────────────────────────────────────────
INSERT INTO users (id, email, full_name, wallet_address, xp, level, is_active, is_verified, actor_id) VALUES
    ('90000000-0000-0000-0000-000000000001', 'alicja@example.com', 'Alicja', '0x1111111111111111111111111111111111111111', 150.0, 2, true, true, '80000000-0000-0000-0000-000000000001'),
    ('90000000-0000-0000-0000-000000000002', 'bartek@example.com', 'Bartek', '0x2222222222222222222222222222222222222222',  40.0, 1, true, true, '80000000-0000-0000-0000-000000000002');

-- ── Agent ───────────────────────────────────────────────────
INSERT INTO agents (id, agent_key, name, description, strategy_type, system_prompt, actor_id) VALUES
    ('a0000000-0000-0000-0000-000000000001', 'satoshi-scout', 'Satoshi',
     'Pomocniczy agent tlumaczacy ruchy na rynku i ryzyka dla poczatkujacych.',
     'balanced',
     'Analizuj wydarzenia rynkowe, oceniaj ryzyko i proponuj proste decyzje edukacyjne.',
     '80000000-0000-0000-0000-000000000003');

-- ── Liquidity pools ──────────────────────────────────────────
INSERT INTO liquidity_pools (id, coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES
    ('c0000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002', 120.0,    384000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000003', 100.0,    318000.0, 0.003),
    ('c0000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000003', 250000.0, 249500.0, 0.001);

-- ── Actor coin balances ─────────────────────────────────────
INSERT INTO actor_coin_balances (actor_id, coin_id, amount) VALUES
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001',   0.15),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002', 120.0),
    ('80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000003',  50.0),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000001',   0.08),
    ('80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002',  42.5),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001',  12.0),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', 5000.0),
    ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000003', 3200.0);

-- ── Exchanges (no created_at — Exchange model has no TimestampMixin) ──────
INSERT INTO exchanges (id, actor_id, from_coin_id, to_coin_id, from_amount, to_amount, fee_amount) VALUES
    ('d0000000-0000-0000-0000-000000000001', '80000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002',  0.01,  31.92, 0.03),
    ('d0000000-0000-0000-0000-000000000002', '80000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000003', 10.0,    9.99, 0.01),
    ('d0000000-0000-0000-0000-000000000003', '80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000001', 63.6,    0.02, 0.19);

-- ── Events ──────────────────────────────────────────────────
INSERT INTO events (id, title, content, event_type, severity, status) VALUES
    ('b0000000-0000-0000-0000-000000000001', 'Warsztaty o bezpieczenstwie portfeli', 'Na mapie pojawil sie modul przypominajacy o ochronie frazy seed i sprawdzaniu adresow.', 'news', 3.0, 'active'),
    ('b0000000-0000-0000-0000-000000000002', 'Wzrost aktywnosci w DeFi',             'Uczestnicy porownuja pule plynnosci i sprawdzaja, jak oplata wplywa na wynik swapu.',   'pump', 6.0, 'active');

-- ── Agent actions ────────────────────────────────────────────
INSERT INTO agent_actions (id, agent_id, event_id, exchange_id, decision_type, reason, status) VALUES
    ('e0000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'b0000000-0000-0000-0000-000000000001', NULL,                                       'hold', 'Agent przypomina, aby poczekac z dzialaniem do momentu sprawdzenia adresu i zasad bezpieczenstwa.', 'proposed'),
    ('e0000000-0000-0000-0000-000000000002', 'a0000000-0000-0000-0000-000000000001', NULL,                                    'd0000000-0000-0000-0000-000000000003', 'buy',  'Po analizie rezerw agent wykonuje edukacyjny swap DAI do ETH na potrzeby demonstracji.',              'executed');

-- ── User learning states ─────────────────────────────────────
INSERT INTO user_learning_states (user_id, scenario_id, theory_passed, quiz_passed, best_quiz_score, task_passed) VALUES
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', true,  true,  100.0, true),
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000002', true,  true,   50.0, false),
    ('90000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000003', false, false,   0.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000001', true,  false,  50.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000002', false, false,   0.0, false),
    ('90000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000003', false, false,   0.0, false);

-- ── User badges ──────────────────────────────────────────────
INSERT INTO user_badges (user_id, badge_id) VALUES
    ('90000000-0000-0000-0000-000000000001', '30000000-0000-0000-0000-000000000001'),
    ('90000000-0000-0000-0000-000000000001', '30000000-0000-0000-0000-000000000002'),
    ('90000000-0000-0000-0000-000000000002', '30000000-0000-0000-0000-000000000001');

COMMIT;

INSERT INTO "user" (id, wallet_address, xp, level)
VALUES
    (1, '0x1111111111111111111111111111111111111111', 150, 2),
    (2, '0x2222222222222222222222222222222222222222', 40, 1);

INSERT INTO agent (id, agent_key, name, description, system_prompt)
VALUES (
    3,
    'satoshi-scout',
    'Satoshi',
    'Pomocniczy agent tlumaczacy ruchy na rynku i ryzyka dla poczatkujacych.',
    'Analizuj wydarzenia rynkowe, oceniaj ryzyko i proponuj proste decyzje edukacyjne.'
);

INSERT INTO user_learning_state (user_id, scenario_id, theory_passed, quiz_passed, best_quiz_score, task_passed)
VALUES
    (1, 1, true, true, 100.00, true),
    (1, 2, true, true, 50.00, false),
    (1, 3, false, false, 0.00, false),
    (2, 1, true, false, 50.00, false),
    (2, 2, false, false, 0.00, false),
    (2, 3, false, false, 0.00, false);

INSERT INTO user_badge (user_id, badge_id)
VALUES
    (1, 1),
    (1, 2),
    (2, 1);

INSERT INTO actor_coin_balance (actor_id, coin_id, amount)
VALUES
    (1, 1, 0.150000000000000000),
    (1, 2, 120.000000000000000000),
    (1, 3, 50.000000000000000000),
    (2, 1, 0.080000000000000000),
    (2, 2, 42.500000000000000000),
    (3, 1, 12.000000000000000000),
    (3, 2, 5000.000000000000000000),
    (3, 3, 3200.000000000000000000);

INSERT INTO liquidity_pool (id, coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct)
VALUES
    (1, 1, 2, 120.000000000000000000, 384000.000000000000000000, 0.003000),
    (2, 1, 3, 100.000000000000000000, 318000.000000000000000000, 0.003000),
    (3, 2, 3, 250000.000000000000000000, 249500.000000000000000000, 0.001000);

INSERT INTO exchange (id, actor_id, from_coin_id, to_coin_id, from_amount, to_amount, fee_amount, created_at)
VALUES
    (1, 1, 1, 2, 0.010000000000000000, 31.920000000000000000, 0.030000000000000000, '2026-04-10 09:00:00+02'),
    (2, 2, 2, 3, 10.000000000000000000, 9.990000000000000000, 0.010000000000000000, '2026-04-10 09:15:00+02'),
    (3, 3, 3, 1, 63.600000000000000000, 0.020000000000000000, 0.190000000000000000, '2026-04-10 09:45:00+02');

INSERT INTO event (id, title, content, created_at)
VALUES
    (1, 'Warsztaty o bezpieczenstwie portfeli', 'Na mapie pojawil sie modul przypominajacy o ochronie frazy seed i sprawdzaniu adresow.', '2026-04-10 08:00:00+02'),
    (2, 'Wzrost aktywnosci w DeFi', 'Uczestnicy porownuja pule plynnosci i sprawdzaja, jak oplata wplywa na wynik swapu.', '2026-04-10 10:00:00+02');

INSERT INTO agent_action (id, agent_id, event_id, exchange_id, decision_type, reason, status, created_at)
VALUES
    (1, 3, 1, NULL, 'hold', 'Agent przypomina, aby poczekac z dzialaniem do momentu sprawdzenia adresu i zasad bezpieczenstwa.', 'proposed', '2026-04-10 08:05:00+02'),
    (2, 3, NULL, 3, 'swap', 'Po analizie rezerw agent wykonuje edukacyjny swap DAI do ETH na potrzeby demonstracji.', 'executed', '2026-04-10 09:46:00+02');

SELECT setval(pg_get_serial_sequence('actor', 'id'), COALESCE((SELECT MAX(id) FROM actor), 1), true);
SELECT setval(pg_get_serial_sequence('liquidity_pool', 'id'), COALESCE((SELECT MAX(id) FROM liquidity_pool), 1), true);
SELECT setval(pg_get_serial_sequence('exchange', 'id'), COALESCE((SELECT MAX(id) FROM exchange), 1), true);
SELECT setval(pg_get_serial_sequence('event', 'id'), COALESCE((SELECT MAX(id) FROM event), 1), true);
SELECT setval(pg_get_serial_sequence('agent_action', 'id'), COALESCE((SELECT MAX(id) FROM agent_action), 1), true);

COMMIT;
