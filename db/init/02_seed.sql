\set ON_ERROR_STOP on

BEGIN;

-- =========================================================
-- CANONICAL CONTENT / REFERENCE DATA
-- =========================================================

INSERT INTO scenario (id, slug, title, sort_order)
VALUES
    (1, 'intro', 'Intro', 1),
    (2, 'transfers', 'Transfer i kryptoportfel', 2),
    (3, 'defi', 'DeFi', 3);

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
