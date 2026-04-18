\set ON_ERROR_STOP on

-- Validation script for the full development fixture dataset.
-- Run after the backend has created the schema and inserted Backend/app/seed.py.

\echo 'Running seed validation checks'

CREATE OR REPLACE FUNCTION pg_temp.assert_true(condition boolean, message text)
RETURNS void
LANGUAGE plpgsql
AS $$
BEGIN
    IF condition IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Assertion failed: %', message;
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp.expect_error(statement text, expected_sqlstate text, description text)
RETURNS void
LANGUAGE plpgsql
AS $$
BEGIN
    BEGIN
        EXECUTE statement;
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLSTATE = expected_sqlstate THEN
                RAISE NOTICE 'Expected failure observed: % [%]', description, SQLSTATE;
                RETURN;
            END IF;

            RAISE EXCEPTION 'Unexpected SQLSTATE % for %: %', SQLSTATE, description, SQLERRM;
    END;

    RAISE EXCEPTION 'Expected failure did not occur: %', description;
END;
$$;

\echo 'Asserting seeded row counts'

SELECT pg_temp.assert_true((SELECT COUNT(*) FROM actors) = 6, 'expected 6 actors');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM users) = 2, 'expected 2 users');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agents) = 3, 'expected 3 agents');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenarios) = 3, 'expected 3 scenarios');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM theory_slides) = 9, 'expected 9 theory slides');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM quiz_questions) = 6, 'expected 6 quiz questions');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM quiz_answers) = 18, 'expected 18 quiz answers');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM task_slides) = 5, 'expected 5 task slides');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM user_learning_states) = 6, 'expected 6 learning-state rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM badges) = 2, 'expected 2 badges');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM user_badges) = 3, 'expected 3 user-badge rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coins) = 4, 'expected 4 coins');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM actor_coin_balances) = 14, 'expected 14 actor balance rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM liquidity_pools) = 3, 'expected 3 liquidity pools');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM exchanges) = 2, 'expected 2 exchanges');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM events) = 3, 'expected 3 events');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agent_actions) = 3, 'expected 3 agent actions');

\echo 'Asserting learning path content remains present'

SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenarios WHERE slug = 'intro') = 1, 'slug intro must resolve to one scenario');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenarios WHERE slug = 'transfers') = 1, 'slug transfers must resolve to one scenario');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenarios WHERE slug = 'defi') = 1, 'slug defi must resolve to one scenario');
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM theory_slides ts JOIN scenarios s ON s.id = ts.scenario_id WHERE s.slug = 'intro') = 3,
    'intro should expose 3 theory slides'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM quiz_questions qq JOIN scenarios s ON s.id = qq.scenario_id WHERE s.slug = 'intro') = 2,
    'intro should expose 2 quiz questions'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM task_slides tk JOIN scenarios s ON s.id = tk.scenario_id WHERE s.slug = 'intro') = 1,
    'intro should expose 1 task slide'
);

\echo 'Asserting natural-key uniqueness and direct lookup safety'

SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM scenarios) = 3
    AND (SELECT COUNT(DISTINCT slug) FROM scenarios) = 3,
    'scenarios.slug must stay unique for read-model lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM users) = 2
    AND (SELECT COUNT(DISTINCT wallet_address) FROM users) = 2,
    'users.wallet_address must stay unique for wallet lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agents) = 3
    AND (SELECT COUNT(DISTINCT agent_key) FROM agents) = 3,
    'agents.agent_key must stay unique for agent lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM badges) = 2
    AND (SELECT COUNT(DISTINCT badge_key) FROM badges) = 2,
    'badges.badge_key must stay unique for badge lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM coins) = 4
    AND (SELECT COUNT(DISTINCT symbol) FROM coins) = 4,
    'coins.symbol must stay unique for coin and pool lookups'
);

SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coins WHERE symbol = 'ETH') = 1, 'symbol ETH must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coins WHERE symbol = 'USDC') = 1, 'symbol USDC must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coins WHERE symbol = 'DAI') = 1, 'symbol DAI must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coins WHERE symbol = 'SOL') = 1, 'symbol SOL must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agents WHERE agent_key = 'save') = 1, 'agent_key save must resolve to one agent');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agents WHERE agent_key = 'risk') = 1, 'agent_key risk must resolve to one agent');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agents WHERE agent_key = 'balanced') = 1, 'agent_key balanced must resolve to one agent');

\echo 'Asserting eval-aligned market fixture values'

SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM events WHERE id IN (
        '00000000-0000-4000-8000-000000000001',
        '00000000-0000-4000-8000-000000000002',
        '00000000-0000-4000-8000-000000000003'
    )) = 3,
    'expected three eval seed event IDs'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM events WHERE is_follow_up = false AND follow_up_streak = 0) = 3,
    'seed events should be standalone continuity records'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM events WHERE title IN (
        'ETH validators approve fee-market tune-up',
        'Stable pools absorb a wave of defensive flow',
        'SOL app revenue jumps after wallet campaign'
    )) = 3,
    'expected eval seed event titles'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*)
     FROM liquidity_pools lp
     JOIN coins ca ON ca.id = lp.coin_a_id
     JOIN coins cb ON cb.id = lp.coin_b_id
     WHERE ca.symbol = 'ETH' AND cb.symbol = 'USDC'
       AND lp.reserve_a = 800.0 AND lp.reserve_b = 2400000.0 AND lp.fee_pct = 0.003) = 1,
    'expected ETH/USDC eval pool'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*)
     FROM liquidity_pools lp
     JOIN coins ca ON ca.id = lp.coin_a_id
     JOIN coins cb ON cb.id = lp.coin_b_id
     WHERE ca.symbol = 'SOL' AND cb.symbol = 'USDC'
       AND lp.reserve_a = 18000.0 AND lp.reserve_b = 2700000.0 AND lp.fee_pct = 0.003) = 1,
    'expected SOL/USDC eval pool'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*)
     FROM liquidity_pools lp
     JOIN coins ca ON ca.id = lp.coin_a_id
     JOIN coins cb ON cb.id = lp.coin_b_id
     WHERE ca.symbol = 'ETH' AND cb.symbol = 'SOL'
       AND lp.reserve_a = 250.0 AND lp.reserve_b = 5000.0 AND lp.fee_pct = 0.003) = 1,
    'expected ETH/SOL eval pool'
);

SELECT pg_temp.assert_true(
    (SELECT amount
     FROM actor_coin_balances acb
     JOIN agents g ON g.actor_id = acb.actor_id
     JOIN coins c ON c.id = acb.coin_id
     WHERE g.agent_key = 'save' AND c.symbol = 'USDC') = 1600.0,
    'save agent should have 1600 USDC'
);
SELECT pg_temp.assert_true(
    (SELECT amount
     FROM actor_coin_balances acb
     JOIN agents g ON g.actor_id = acb.actor_id
     JOIN coins c ON c.id = acb.coin_id
     WHERE g.agent_key = 'risk' AND c.symbol = 'SOL') = 18.0,
    'risk agent should have 18 SOL'
);
SELECT pg_temp.assert_true(
    (SELECT amount
     FROM actor_coin_balances acb
     JOIN agents g ON g.actor_id = acb.actor_id
     JOIN coins c ON c.id = acb.coin_id
     WHERE g.agent_key = 'balanced' AND c.symbol = 'ETH') = 0.95,
    'balanced agent should have 0.95 ETH'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent_actions WHERE status = 'executed') = 3,
    'expected three executed eval recent actions'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent_actions WHERE exchange_id IS NOT NULL) = 1,
    'expected one exchange-linked eval action'
);

\echo 'Read-model query: eval agent portfolios'

SELECT
    g.agent_key,
    c.symbol,
    acb.amount
FROM agents g
JOIN actor_coin_balances acb ON acb.actor_id = g.actor_id
JOIN coins c ON c.id = acb.coin_id
ORDER BY g.agent_key, c.symbol;

\echo 'Read-model query: eval market activity'

SELECT
    e.id AS exchange_id,
    a.actor_type,
    fc.symbol AS from_symbol,
    tc.symbol AS to_symbol,
    e.from_amount,
    e.to_amount,
    e.fee_amount
FROM exchanges e
JOIN actors a ON a.id = e.actor_id
JOIN coins fc ON fc.id = e.from_coin_id
JOIN coins tc ON tc.id = e.to_coin_id
ORDER BY e.created_at DESC, e.id;

\echo 'Negative checks: unique keys and event continuity constraints'

SELECT pg_temp.expect_error(
    $sql$INSERT INTO scenarios (slug, title, "order") VALUES ('intro', 'Duplicate intro', 99)$sql$,
    '23505',
    'duplicate scenarios.slug'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO agents (id, agent_key, name, description, strategy_type, system_prompt, actor_id) VALUES ('a0000000-0000-0000-0000-000000000099', 'save', 'Duplicate save', '', 'conservative', '', '80000000-0000-0000-0000-000000000003')$sql$,
    '23505',
    'duplicate agents.agent_key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO coins (name, symbol) VALUES ('Ether clone', 'ETH')$sql$,
    '23505',
    'duplicate coins.symbol'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO actor_coin_balances (actor_id, coin_id, amount) VALUES ('80000000-0000-0000-0000-000000000003', '20000000-0000-0000-0000-000000000002', 1)$sql$,
    '23505',
    'duplicate actor_coin_balances composite key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO events (title, content, event_type, is_follow_up, follow_up_streak) VALUES ('Bad follow-up', 'Invalid continuity state.', 'news', true, 0)$sql$,
    '23514',
    'follow-up event requires positive follow_up_streak'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO events (title, content, event_type, is_follow_up, follow_up_streak) VALUES ('Bad streak', 'Invalid continuity state.', 'news', true, 3)$sql$,
    '23514',
    'follow_up_streak is capped at two'
);

\echo 'Validation complete'
