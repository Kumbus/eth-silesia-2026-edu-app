-- =============================================================
-- CANONICAL SEED DATA — documentation only.
-- Data is seeded at backend startup via app/seed.py.
-- Table names, UUID PKs, and columns match the SQLAlchemy ORM.
-- =============================================================

\set ON_ERROR_STOP on

BEGIN;

-- ── Scenarios ────────────────────────────────────────────────
INSERT INTO scenarios (id, slug, title, "order") VALUES
    ('10000000-0000-0000-0000-000000000001', 'intro',     'Intro',                    1),
    ('10000000-0000-0000-0000-000000000002', 'transfers', 'Transfer i kryptoportfel', 2),
    ('10000000-0000-0000-0000-000000000003', 'defi',      'DeFi',                     3);

-- ── Theory slides ───────────────────────────────────────────
INSERT INTO theory_slides (id, scenario_id, title, content, "order") VALUES
    ('40000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', 'Klucz publiczny i prywatny',   'Klucz publiczny sluzy do odbierania srodkow, a klucz prywatny daje pelna kontrole nad portfelem.', 1),
    ('40000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000001', 'Najwieksza tajemnica portfela', 'Fraza seed i klucz prywatny musza pozostac tajne, bo ich utrata oznacza utrate srodkow.',           2),
    ('40000000-0000-0000-0000-000000000003', '10000000-0000-0000-0000-000000000001', 'Nieodwracalnosc transakcji',    'Transakcje blockchain nie maja opcji cofniecia, dlatego adres odbiorcy trzeba sprawdzac bardzo dokladnie.', 3),
    ('40000000-0000-0000-0000-000000000004', '10000000-0000-0000-0000-000000000002', 'Adres odbiorcy',                'Przed wykonaniem transferu porownaj poczatek i koniec adresu, aby uniknac kosztownej pomylki.',    1),
    ('40000000-0000-0000-0000-000000000005', '10000000-0000-0000-0000-000000000002', 'Oplata sieciowa',               'Kazdy transfer zuzywa gas, dlatego saldo musi pokrywac kwote przelewu i oplaty.',                   2),
    ('40000000-0000-0000-0000-000000000006', '10000000-0000-0000-0000-000000000002', 'Historia aktywnosci',           'Analiza historii portfela pomaga wykrywac nieudane proby wysylek i planowac kolejne kroki.',        3),
    ('40000000-0000-0000-0000-000000000007', '10000000-0000-0000-0000-000000000003', 'Czym jest pula plynnosci',      'Pula plynnosci laczy dwa tokeny i pozwala na swap bez centralnego posrednika.',                     1),
    ('40000000-0000-0000-0000-000000000008', '10000000-0000-0000-0000-000000000003', 'Slippage i kurs',               'Im mniejsza pula w relacji do zlecenia, tym gorszy kurs i wiekszy slippage dla uzytkownika.',      2),
    ('40000000-0000-0000-0000-000000000009', '10000000-0000-0000-0000-000000000003', 'Ryzyko DeFi',                   'Swapy i protokoly DeFi wymagaja sprawdzania oplat, plynnosci oraz wiarygodnosci kontraktow.',      3);

-- ── Quiz questions ───────────────────────────────────────────
INSERT INTO quiz_questions (id, scenario_id, content, "order") VALUES
    ('50000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', 'Komu mozesz bezpiecznie udostepnic swoj klucz prywatny?',     1),
    ('50000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000001', 'Co stanie sie po wysylce srodkow na zly adres?',              2),
    ('50000000-0000-0000-0000-000000000003', '10000000-0000-0000-0000-000000000002', 'Co trzeba sprawdzic przed wysylka testowego przelewu?',       1),
    ('50000000-0000-0000-0000-000000000004', '10000000-0000-0000-0000-000000000002', 'Dlaczego historia aktywnosci portfela jest przydatna?',       2),
    ('50000000-0000-0000-0000-000000000005', '10000000-0000-0000-0000-000000000003', 'Po czym backend rozpoznaje poprawna pule dla pary tokenow?',  1),
    ('50000000-0000-0000-0000-000000000006', '10000000-0000-0000-0000-000000000003', 'Co moze zwiekszyc koszt lub pogorszyc wynik swapu?',          2);

-- ── Quiz answers ─────────────────────────────────────────────
INSERT INTO quiz_answers (id, question_id, content, is_correct, "order", explanation) VALUES
    ('60000000-0000-0000-0000-000000000001', '50000000-0000-0000-0000-000000000001', 'Nikomu, nawet supportowi.',                            true,  1, 'Klucz prywatny musi pozostac tajny, bo daje pelna kontrole nad srodkami.'),
    ('60000000-0000-0000-0000-000000000002', '50000000-0000-0000-0000-000000000001', 'Kazdemu kto wysyla Ci krypto.',                        false, 2, NULL),
    ('60000000-0000-0000-0000-000000000003', '50000000-0000-0000-0000-000000000001', 'Tylko znajomym z zespolu.',                            false, 3, NULL),
    ('60000000-0000-0000-0000-000000000004', '50000000-0000-0000-0000-000000000002', 'Transakcja zostanie automatycznie cofnieta.',          false, 1, NULL),
    ('60000000-0000-0000-0000-000000000005', '50000000-0000-0000-0000-000000000002', 'Srodki przepadna bezpowrotnie.',                       true,  2, 'Transakcje blockchain sa nieodwracalne i nie maja centrum obslugi reklamacji.'),
    ('60000000-0000-0000-0000-000000000006', '50000000-0000-0000-0000-000000000002', 'Bank zablokuje siec i zwroci srodki.',                 false, 3, NULL),
    ('60000000-0000-0000-0000-000000000007', '50000000-0000-0000-0000-000000000003', 'Adres odbiorcy oraz dostepne saldo.',                  true,  1, 'Najpierw potwierdz adres odbiorcy i dostepne saldo wraz z oplata.'),
    ('60000000-0000-0000-0000-000000000008', '50000000-0000-0000-0000-000000000003', 'Kolor aplikacji portfela.',                            false, 2, NULL),
    ('60000000-0000-0000-0000-000000000009', '50000000-0000-0000-0000-000000000003', 'Tylko nazwe tokena bez kwoty.',                        false, 3, NULL),
    ('60000000-0000-0000-0000-000000000010', '50000000-0000-0000-0000-000000000004', 'Pozwala przegladac wczesniejsze operacje.',            true,  1, 'Pozwala analizowac wykonane operacje i szybciej wykrywac bledy.'),
    ('60000000-0000-0000-0000-000000000011', '50000000-0000-0000-0000-000000000004', 'Zastepuje klucz prywatny.',                            false, 2, NULL),
    ('60000000-0000-0000-0000-000000000012', '50000000-0000-0000-0000-000000000004', 'Automatycznie usuwa oplaty sieciowe.',                 false, 3, NULL),
    ('60000000-0000-0000-0000-000000000013', '50000000-0000-0000-0000-000000000005', 'Po unikalnej parze tokenow w kanonicznej kolejnosci.', true,  1, 'W MVP jedna pula jest wyznaczana po unikalnej parze coin_a_id i coin_b_id.'),
    ('60000000-0000-0000-0000-000000000014', '50000000-0000-0000-0000-000000000005', 'Po ostatnim adresie portfela uzytkownika.',            false, 2, NULL),
    ('60000000-0000-0000-0000-000000000015', '50000000-0000-0000-0000-000000000005', 'Po dowolnej kolejnosci coinow bez ograniczen.',        false, 3, NULL),
    ('60000000-0000-0000-0000-000000000016', '50000000-0000-0000-0000-000000000006', 'Niska plynnosc i oplata puli.',                        true,  1, 'Niska plynnosc i oplata puli przekladaja sie na gorszy wynik wymiany.'),
    ('60000000-0000-0000-0000-000000000017', '50000000-0000-0000-0000-000000000006', 'Fakt, ze token ma ikonke.',                            false, 2, NULL),
    ('60000000-0000-0000-0000-000000000018', '50000000-0000-0000-0000-000000000006', 'Sam numer bloku bez kwoty.',                           false, 3, NULL);

-- ── Task slides ──────────────────────────────────────────────
INSERT INTO task_slides (id, scenario_id, title, content, "order") VALUES
    ('70000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', 'Wyslij testowe ETH',           'Otworz telefon, przejdz do portfela i wyslij niewielka ilosc ETH na testowy adres.',                                     1),
    ('70000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000002', 'Zweryfikuj adres odbiorcy',    'Porownaj poczatek i koniec adresu, a potem potwierdz kwote transferu wraz z oplata.',                                   1),
    ('70000000-0000-0000-0000-000000000003', '10000000-0000-0000-0000-000000000002', 'Przejrzyj historie aktywnosci', 'Sprawdz czy wykonany transfer pojawil sie w historii i czy saldo zostalo poprawnie zaktualizowane.',                  2),
    ('70000000-0000-0000-0000-000000000004', '10000000-0000-0000-0000-000000000003', 'Wyszukaj najlepsza pule',      'Porownaj pule ETH/USDC oraz ETH/DAI, aby zobaczyc roznice w rezerwach i oplatach.',                                    1),
    ('70000000-0000-0000-0000-000000000005', '10000000-0000-0000-0000-000000000003', 'Wykonaj edukacyjny swap',      'Zamien czesc stablecoinow na ETH i sprawdz jak zmienia sie wynik przy roznej plynnosci.',                              2);

-- ── Badges ──────────────────────────────────────────────────
INSERT INTO badges (id, badge_key, name, content, xp, icon_url) VALUES
    ('30000000-0000-0000-0000-000000000001', 'wallet-rookie', 'Portfelowy debiut', 'Przyznawana za wykonanie pierwszej poprawnej transakcji testowej.',               50.0,  'https://example.com/badges/wallet-rookie.png'),
    ('30000000-0000-0000-0000-000000000002', 'dex-explorer',  'Odkrywca DeFi',    'Przyznawana za ukonczenie scenariusza dotyczacego pul plynnosci i swapow.',       100.0, 'https://example.com/badges/dex-explorer.png');

-- ── Coins ────────────────────────────────────────────────────
INSERT INTO coins (id, name, symbol, icon_url) VALUES
    ('20000000-0000-0000-0000-000000000001', 'Ethereum',      'ETH',  'https://example.com/coins/eth.png'),
    ('20000000-0000-0000-0000-000000000002', 'USD Coin',       'USDC', 'https://example.com/coins/usdc.png'),
    ('20000000-0000-0000-0000-000000000003', 'Dai Stablecoin', 'DAI',  'https://example.com/coins/dai.png'),
    ('20000000-0000-0000-0000-000000000004', 'Solana',         'SOL',  'https://example.com/coins/sol.png');

COMMIT;

INSERT INTO theory_slide (id, scenario_id, title, content, sort_order)
VALUES
    (1, 1, 'Klucz publiczny i prywatny', 'Klucz publiczny sluzy do odbierania srodkow, a klucz prywatny daje pelna kontrole nad portfelem.', 1),
    (2, 1, 'Najwieksza tajemnica portfela', 'Fraza seed i klucz prywatny musza pozostac tajne, bo ich utrata oznacza utrate srodkow.', 2),
    (3, 1, 'Nieodwracalnosc transakcji', 'Transakcje blockchain nie maja opcji cofniecia, dlatego adres odbiorcy trzeba sprawdzac bardzo dokladnie.', 3),
    (4, 2, 'Adres odbiorcy', 'Przed wykonaniem transferu porownaj poczatek i koniec adresu, aby uniknac kosztownej pomylki.', 1),
    (5, 2, 'Oplata sieciowa', 'Kazdy transfer zuzywa gas, dlatego saldo musi pokrywac kwote przelewu i oplaty.', 2),
    (6, 2, 'Historia aktywnosci', 'Analiza historii portfela pomaga wykrywac nieudane proby wysylek i planowac kolejne kroki.', 3),
    (7, 3, 'Czym jest pula plynnosci', 'Pula plynnosci laczy dwa tokeny i pozwala na swap bez centralnego posrednika.', 1),
    (8, 3, 'Slippage i kurs', 'Im mniejsza pula w relacji do zlecenia, tym gorszy kurs i wiekszy slippage dla uzytkownika.', 2),
    (9, 3, 'Ryzyko DeFi', 'Swapy i protokoly DeFi wymagaja sprawdzania oplat, plynnosci oraz wiarygodnosci kontraktow.', 3);

INSERT INTO quiz_question (id, scenario_id, content, explanation, sort_order)
VALUES
    (1, 1, 'Komu mozesz bezpiecznie udostepnic swoj klucz prywatny?', 'Klucz prywatny musi pozostac tajny, bo daje pelna kontrole nad srodkami.', 1),
    (2, 1, 'Co stanie sie po wysylce srodkow na zly adres?', 'Transakcje blockchain sa nieodwracalne i nie maja centrum obslugi reklamacji.', 2),
    (3, 2, 'Co trzeba sprawdzic przed wysylka testowego przelewu?', 'Najpierw potwierdz adres odbiorcy i dostepne saldo wraz z oplata.', 1),
    (4, 2, 'Dlaczego historia aktywnosci portfela jest przydatna?', 'Pozwala analizowac wykonane operacje i szybciej wykrywac bledy.', 2),
    (5, 3, 'Po czym backend rozpoznaje poprawna pule dla pary tokenow?', 'W MVP jedna pula jest wyznaczana po unikalnej parze coin_a_id i coin_b_id.', 1),
    (6, 3, 'Co moze zwiekszyc koszt lub pogorszyc wynik swapu?', 'Niska plynnosc i oplata puli przekladaja sie na gorszy wynik wymiany.', 2);

INSERT INTO quiz_answer (id, question_id, content, is_correct, sort_order)
VALUES
    (1, 1, 'Nikomu, nawet supportowi.', true, 1),
    (2, 1, 'Kazdemu kto wysyla Ci krypto.', false, 2),
    (3, 1, 'Tylko znajomym z zespolu.', false, 3),
    (4, 2, 'Transakcja zostanie automatycznie cofnieta.', false, 1),
    (5, 2, 'Srodki przepadna bezpowrotnie.', true, 2),
    (6, 2, 'Bank zablokuje siec i zwroci srodki.', false, 3),
    (7, 3, 'Adres odbiorcy oraz dostepne saldo.', true, 1),
    (8, 3, 'Kolor aplikacji portfela.', false, 2),
    (9, 3, 'Tylko nazwe tokena bez kwoty.', false, 3),
    (10, 4, 'Pozwala przegladac wczesniejsze operacje.', true, 1),
    (11, 4, 'Zastepuje klucz prywatny.', false, 2),
    (12, 4, 'Automatycznie usuwa oplaty sieciowe.', false, 3),
    (13, 5, 'Po unikalnej parze tokenow w kanonicznej kolejnosci.', true, 1),
    (14, 5, 'Po ostatnim adresie portfela uzytkownika.', false, 2),
    (15, 5, 'Po dowolnej kolejnosci coinow bez ograniczen.', false, 3),
    (16, 6, 'Niska plynnosc i oplata puli.', true, 1),
    (17, 6, 'Fakt, ze token ma ikonke.', false, 2),
    (18, 6, 'Sam numer bloku bez kwoty.', false, 3);

INSERT INTO task_slide (id, scenario_id, title, content, sort_order)
VALUES
    (1, 1, 'Wyslij testowe ETH', 'Otworz telefon, przejdz do portfela i wyslij niewielka ilosc ETH na testowy adres.', 1),
    (2, 2, 'Zweryfikuj adres odbiorcy', 'Porownaj poczatek i koniec adresu, a potem potwierdz kwote transferu wraz z oplata.', 1),
    (3, 2, 'Przejrzyj historie aktywnosci', 'Sprawdz czy wykonany transfer pojawil sie w historii i czy saldo zostalo poprawnie zaktualizowane.', 2),
    (4, 3, 'Wyszukaj najlepsza pule', 'Porownaj pule ETH/USDC oraz ETH/DAI, aby zobaczyc roznice w rezerwach i oplatach.', 1),
    (5, 3, 'Wykonaj edukacyjny swap', 'Zamien czesc stablecoinow na ETH i sprawdz jak zmienia sie wynik przy roznej plynnosci.', 2);

INSERT INTO badge (id, badge_key, name, content, xp, icon_url)
VALUES
    (1, 'wallet-rookie', 'Portfelowy debiut', 'Przyznawana za wykonanie pierwszej poprawnej transakcji testowej.', 50, 'https://example.com/badges/wallet-rookie.png'),
    (2, 'dex-explorer', 'Odkrywca DeFi', 'Przyznawana za ukonczenie scenariusza dotyczacego pul plynnosci i swapow.', 100, 'https://example.com/badges/dex-explorer.png');

INSERT INTO coin (id, name, symbol, icon_url)
VALUES
    (1, 'Ethereum', 'ETH', 'https://example.com/coins/eth.png'),
    (2, 'USD Coin', 'USDC', 'https://example.com/coins/usdc.png'),
    (3, 'Dai Stablecoin', 'DAI', 'https://example.com/coins/dai.png');

SELECT setval(pg_get_serial_sequence('scenario', 'id'), COALESCE((SELECT MAX(id) FROM scenario), 1), true);
SELECT setval(pg_get_serial_sequence('theory_slide', 'id'), COALESCE((SELECT MAX(id) FROM theory_slide), 1), true);
SELECT setval(pg_get_serial_sequence('quiz_question', 'id'), COALESCE((SELECT MAX(id) FROM quiz_question), 1), true);
SELECT setval(pg_get_serial_sequence('quiz_answer', 'id'), COALESCE((SELECT MAX(id) FROM quiz_answer), 1), true);
SELECT setval(pg_get_serial_sequence('task_slide', 'id'), COALESCE((SELECT MAX(id) FROM task_slide), 1), true);
SELECT setval(pg_get_serial_sequence('badge', 'id'), COALESCE((SELECT MAX(id) FROM badge), 1), true);
SELECT setval(pg_get_serial_sequence('coin', 'id'), COALESCE((SELECT MAX(id) FROM coin), 1), true);

COMMIT;
