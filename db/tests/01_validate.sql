\set ON_ERROR_STOP on

-- Validation script for the full development fixture dataset.

\echo 'Running seed validation checks'

CREATE OR REPLACE FUNCTION pg_temp.assert_true(condition boolean, message text)
RETURNS void
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT condition THEN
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

SELECT pg_temp.assert_true((SELECT COUNT(*) FROM actor) = 3, 'expected 3 actors');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM "user") = 2, 'expected 2 users');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agent) = 1, 'expected 1 agent');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenario) = 3, 'expected 3 scenarios');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM theory_slide) = 9, 'expected 9 theory slides');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM quiz_question) = 6, 'expected 6 quiz questions');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM quiz_answer) = 18, 'expected 18 quiz answers');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM task_slide) = 5, 'expected 5 task slides');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM user_learning_state) = 6, 'expected 6 learning-state rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM badge) = 2, 'expected 2 badges');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM user_badge) = 3, 'expected 3 user-badge rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coin) = 3, 'expected 3 coins');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM actor_coin_balance) = 8, 'expected 8 actor balance rows');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM liquidity_pool) = 3, 'expected 3 liquidity pools');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM exchange) = 3, 'expected 3 exchanges');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM event) = 2, 'expected 2 events');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agent_action) = 2, 'expected 2 agent actions');

\echo 'Asserting natural-key uniqueness and direct lookup safety'

SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM scenario) = 3
    AND (SELECT COUNT(DISTINCT slug) FROM scenario) = 3,
    'scenario.slug must stay unique for read-model lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM "user") = 2
    AND (SELECT COUNT(DISTINCT wallet_address) FROM "user") = 2,
    'user.wallet_address must stay unique for wallet lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent) = 1
    AND (SELECT COUNT(DISTINCT agent_key) FROM agent) = 1,
    'agent.agent_key must stay unique for agent lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM badge) = 2
    AND (SELECT COUNT(DISTINCT badge_key) FROM badge) = 2,
    'badge.badge_key must stay unique for badge lookups'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM coin) = 3
    AND (SELECT COUNT(DISTINCT symbol) FROM coin) = 3,
    'coin.symbol must stay unique for coin and pool lookups'
);

SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenario WHERE slug = 'intro') = 1, 'slug intro must resolve to one scenario');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenario WHERE slug = 'transfers') = 1, 'slug transfers must resolve to one scenario');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM scenario WHERE slug = 'defi') = 1, 'slug defi must resolve to one scenario');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM "user" WHERE wallet_address = '0x1111111111111111111111111111111111111111') = 1, 'wallet 0x111... must resolve to one user');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM "user" WHERE wallet_address = '0x2222222222222222222222222222222222222222') = 1, 'wallet 0x222... must resolve to one user');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM agent WHERE agent_key = 'satoshi-scout') = 1, 'agent_key satoshi-scout must resolve to one agent');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM badge WHERE badge_key = 'wallet-rookie') = 1, 'badge_key wallet-rookie must resolve to one badge');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM badge WHERE badge_key = 'dex-explorer') = 1, 'badge_key dex-explorer must resolve to one badge');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coin WHERE symbol = 'ETH') = 1, 'symbol ETH must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coin WHERE symbol = 'USDC') = 1, 'symbol USDC must resolve to one coin');
SELECT pg_temp.assert_true((SELECT COUNT(*) FROM coin WHERE symbol = 'DAI') = 1, 'symbol DAI must resolve to one coin');

\echo 'Asserting relational integrity and read-model invariants'

SELECT pg_temp.assert_true(
    NOT EXISTS (
        SELECT 1
        FROM "user" u
        JOIN actor a ON a.id = u.id
        WHERE a.actor_type <> 'user'
    ),
    'user rows must point to actor rows with actor_type=user'
);
SELECT pg_temp.assert_true(
    NOT EXISTS (
        SELECT 1
        FROM agent g
        JOIN actor a ON a.id = g.id
        WHERE a.actor_type <> 'agent'
    ),
    'agent rows must point to actor rows with actor_type=agent'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM theory_slide ts JOIN scenario s ON s.id = ts.scenario_id WHERE s.slug = 'intro') = 3,
    'intro should expose 3 theory slides'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM quiz_question qq JOIN scenario s ON s.id = qq.scenario_id WHERE s.slug = 'intro') = 2,
    'intro should expose 2 quiz questions'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM task_slide tk JOIN scenario s ON s.id = tk.scenario_id WHERE s.slug = 'intro') = 1,
    'intro should expose 1 task slide'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM exchange e
        JOIN liquidity_pool lp
            ON lp.coin_a_id = LEAST(e.from_coin_id, e.to_coin_id)
           AND lp.coin_b_id = GREATEST(e.from_coin_id, e.to_coin_id)
    ) = 3,
    'each exchange should resolve to exactly one liquidity pool'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent_action aa JOIN agent g ON g.id = aa.agent_id WHERE g.agent_key = 'satoshi-scout') = 2,
    'satoshi-scout should have 2 actions'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent_action WHERE event_id IS NOT NULL) = 1,
    'expected one event-linked agent action'
);
SELECT pg_temp.assert_true(
    (SELECT COUNT(*) FROM agent_action WHERE exchange_id IS NOT NULL) = 1,
    'expected one exchange-linked agent action'
);

\echo 'Asserting sequence state after explicit ID inserts'

DO $$
DECLARE
    table_name text;
    sequence_name text;
    max_id bigint;
    sequence_value bigint;
BEGIN
    FOREACH table_name IN ARRAY ARRAY[
        'actor',
        'scenario',
        'theory_slide',
        'quiz_question',
        'quiz_answer',
        'task_slide',
        'badge',
        'coin',
        'liquidity_pool',
        'exchange',
        'event',
        'agent_action'
    ]
    LOOP
        sequence_name := pg_get_serial_sequence(table_name, 'id');
        EXECUTE format('SELECT COALESCE(MAX(id), 0) FROM %I', table_name) INTO max_id;
        EXECUTE format('SELECT last_value FROM %s', sequence_name) INTO sequence_value;

        IF sequence_value <> max_id THEN
            RAISE EXCEPTION 'Sequence % for table % is at %, expected %', sequence_name, table_name, sequence_value, max_id;
        END IF;
    END LOOP;
END;
$$;

\echo 'Read-model query: scenarios and ordered content'

SELECT
    s.slug,
    s.title,
    ts.sort_order AS theory_step,
    ts.title AS theory_title
FROM scenario s
JOIN theory_slide ts ON ts.scenario_id = s.id
WHERE s.slug IN ('intro', 'transfers', 'defi')
ORDER BY s.sort_order, ts.sort_order;

SELECT
    s.slug,
    qq.sort_order AS question_step,
    qq.content AS question,
    qa.sort_order AS answer_step,
    qa.content AS answer,
    qa.is_correct
FROM scenario s
JOIN quiz_question qq ON qq.scenario_id = s.id
JOIN quiz_answer qa ON qa.question_id = qq.id
WHERE s.slug = 'intro'
ORDER BY qq.sort_order, qa.sort_order;

SELECT
    s.slug,
    tk.sort_order AS task_step,
    tk.title AS task_title,
    tk.content
FROM scenario s
JOIN task_slide tk ON tk.scenario_id = s.id
WHERE s.slug IN ('intro', 'transfers', 'defi')
ORDER BY s.sort_order, tk.sort_order;

\echo 'Read-model query: wallet balances by natural key'

SELECT
    u.wallet_address,
    c.symbol,
    acb.amount
FROM "user" u
JOIN actor_coin_balance acb ON acb.actor_id = u.id
JOIN coin c ON c.id = acb.coin_id
WHERE u.wallet_address = '0x1111111111111111111111111111111111111111'
ORDER BY c.symbol;

\echo 'Read-model query: badge holders by badge_key'

SELECT
    b.badge_key,
    b.name,
    COUNT(ub.user_id) AS holder_count
FROM badge b
LEFT JOIN user_badge ub ON ub.badge_id = b.id
GROUP BY b.id, b.badge_key, b.name
ORDER BY b.id;

\echo 'Read-model query: exchange history with derived pool lookup by coin symbols'

SELECT
    e.id AS exchange_id,
    a.actor_type,
    fc.symbol AS from_symbol,
    tc.symbol AS to_symbol,
    e.from_amount,
    e.to_amount,
    e.fee_amount,
    lp.id AS derived_pool_id
FROM exchange e
JOIN actor a ON a.id = e.actor_id
JOIN coin fc ON fc.id = e.from_coin_id
JOIN coin tc ON tc.id = e.to_coin_id
JOIN liquidity_pool lp
    ON lp.coin_a_id = LEAST(e.from_coin_id, e.to_coin_id)
   AND lp.coin_b_id = GREATEST(e.from_coin_id, e.to_coin_id)
ORDER BY e.id;

\echo 'Read-model query: agent actions by agent_key'

SELECT
    g.agent_key,
    aa.id AS action_id,
    aa.decision_type,
    aa.status,
    ev.title AS event_title,
    ex.id AS exchange_id,
    fc.symbol AS exchange_from_symbol,
    tc.symbol AS exchange_to_symbol
FROM agent g
JOIN agent_action aa ON aa.agent_id = g.id
LEFT JOIN event ev ON ev.id = aa.event_id
LEFT JOIN exchange ex ON ex.id = aa.exchange_id
LEFT JOIN coin fc ON fc.id = ex.from_coin_id
LEFT JOIN coin tc ON tc.id = ex.to_coin_id
WHERE g.agent_key = 'satoshi-scout'
ORDER BY aa.id;

\echo 'Read-model query: user progress rollup'

SELECT
    u.wallet_address,
    s.slug,
    uls.theory_passed,
    uls.quiz_passed,
    uls.best_quiz_score,
    uls.task_passed
FROM "user" u
JOIN user_learning_state uls ON uls.user_id = u.id
JOIN scenario s ON s.id = uls.scenario_id
ORDER BY u.wallet_address, s.sort_order;

\echo 'Negative checks: natural keys and ordering constraints'

SELECT pg_temp.expect_error(
    $sql$INSERT INTO scenario (slug, title, sort_order) VALUES ('intro', 'Duplikat intro', 99)$sql$,
    '23505',
    'duplicate scenario.slug'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO "user" (id, wallet_address, xp, level) VALUES (3, '0x1111111111111111111111111111111111111111', 0, 1)$sql$,
    '23505',
    'duplicate user.wallet_address'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO agent (id, agent_key, name) VALUES (1, 'satoshi-scout', 'Duplikat agenta')$sql$,
    '23505',
    'duplicate agent.agent_key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO badge (badge_key, name, xp) VALUES ('wallet-rookie', 'Duplikat odznaki', 0)$sql$,
    '23505',
    'duplicate badge.badge_key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO coin (name, symbol) VALUES ('Ether clone', 'ETH')$sql$,
    '23505',
    'duplicate coin.symbol'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO theory_slide (scenario_id, title, content, sort_order) VALUES (1, 'Duplikat', 'Ten sam porzadek', 1)$sql$,
    '23505',
    'duplicate theory_slide sort_order within scenario'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO quiz_question (scenario_id, content, explanation, sort_order) VALUES (1, 'Duplikat pytania', 'To powinno sie nie udac', 1)$sql$,
    '23505',
    'duplicate quiz_question sort_order within scenario'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO quiz_answer (question_id, content, is_correct, sort_order) VALUES (1, 'Duplikat odpowiedzi', false, 1)$sql$,
    '23505',
    'duplicate quiz_answer sort_order within question'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO task_slide (scenario_id, title, content, sort_order) VALUES (2, 'Duplikat zadania', 'To powinno sie nie udac', 1)$sql$,
    '23505',
    'duplicate task_slide sort_order within scenario'
);

\echo 'Negative checks: numeric guards and join uniqueness'

SELECT pg_temp.expect_error(
    $sql$INSERT INTO user_learning_state (user_id, scenario_id, theory_passed, quiz_passed, best_quiz_score, task_passed) VALUES (1, 1, true, true, 100.00, true)$sql$,
    '23505',
    'duplicate user_learning_state primary key rejects duplicate progress row'
);
SELECT pg_temp.expect_error(
    $sql$UPDATE user_learning_state SET best_quiz_score = 150.00 WHERE user_id = 2 AND scenario_id = 3$sql$,
    '23514',
    'best_quiz_score above 100 is rejected'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO actor_coin_balance (actor_id, coin_id, amount) VALUES (2, 3, -1)$sql$,
    '23514',
    'negative actor balance amount'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO actor_coin_balance (actor_id, coin_id, amount) VALUES (1, 1, 1)$sql$,
    '23505',
    'duplicate actor_coin_balance composite key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO user_badge (user_id, badge_id) VALUES (1, 1)$sql$,
    '23505',
    'duplicate user_badge composite key'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO exchange (actor_id, from_coin_id, to_coin_id, from_amount, to_amount, fee_amount) VALUES (1, 1, 2, -0.01, 10, 0)$sql$,
    '23514',
    'negative exchange amount'
);

\echo 'Negative checks: liquidity pool and agent_action constraints'

SELECT pg_temp.expect_error(
    $sql$INSERT INTO liquidity_pool (coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES (2, 1, 10, 10, 0.003)$sql$,
    '23514',
    'non-canonical liquidity pool order'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO liquidity_pool (coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES (1, 1, 10, 10, 0.003)$sql$,
    '23514',
    'same-coin liquidity pool pair'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO liquidity_pool (coin_a_id, coin_b_id, reserve_a, reserve_b, fee_pct) VALUES (1, 2, 10, 10, 0.003)$sql$,
    '23505',
    'duplicate canonical liquidity pool pair'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO exchange (actor_id, from_coin_id, to_coin_id, from_amount, to_amount, fee_amount) VALUES (1, 1, 1, 0.01, 0.01, 0)$sql$,
    '23514',
    'same-coin exchange'
);
SELECT pg_temp.expect_error(
    $sql$INSERT INTO agent_action (agent_id, event_id, exchange_id, decision_type, reason, status) VALUES (3, NULL, NULL, 'hold', 'Brak celu', 'rejected')$sql$,
    '23514',
    'agent_action requires at least one target'
);

\echo 'Negative checks: deletion semantics protected by RESTRICT'

SELECT pg_temp.expect_error(
    $sql$DELETE FROM event WHERE id = 1$sql$,
    '23503',
    'event referenced by agent_action cannot be deleted'
);
SELECT pg_temp.expect_error(
    $sql$DELETE FROM exchange WHERE id = 3$sql$,
    '23503',
    'exchange referenced by agent_action cannot be deleted'
);

\echo 'Sequence smoke test with rollback and sequence restoration'

SELECT MAX(id) AS badge_seeded_max FROM badge \gset

BEGIN;

INSERT INTO badge (badge_key, name, content, xp, icon_url)
VALUES ('temp-sequence-smoke', 'Tymczasowa odznaka', 'Sprawdzenie sekwencji.', 0, NULL)
RETURNING id AS badge_generated_id \gset

SELECT pg_temp.assert_true(:badge_generated_id > :badge_seeded_max, 'badge sequence should generate an id above the seeded max');

ROLLBACK;

SELECT setval(pg_get_serial_sequence('badge', 'id'), :badge_seeded_max, true);

DO $$
DECLARE
    table_name text;
BEGIN
    FOREACH table_name IN ARRAY ARRAY[
        'actor',
        'scenario',
        'theory_slide',
        'quiz_question',
        'quiz_answer',
        'task_slide',
        'badge',
        'coin',
        'liquidity_pool',
        'exchange',
        'event',
        'agent_action'
    ]
    LOOP
        EXECUTE format(
            'SELECT setval(pg_get_serial_sequence(%L, %L), COALESCE((SELECT MAX(id) FROM %I), 1), true)',
            table_name,
            'id',
            table_name
        );
    END LOOP;
END;
$$;

\echo 'Validation complete'
