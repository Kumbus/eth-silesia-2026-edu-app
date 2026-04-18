import logging
import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models import (
    Actor,
    ActorCoinBalance,
    Agent,
    AgentAction,
    Badge,
    Coin,
    Event,
    Exchange,
    LiquidityPool,
    QuizAnswer,
    QuizQuestion,
    Scenario,
    TaskSlide,
    TheorySlide,
    User,
    UserBadge,
    UserLearningState,
)
from app.models.season import Season, SeasonUserSnapshot
from app.services.agent_personas import ACTIVE_AGENT_PERSONAS

logger = logging.getLogger(__name__)

# ── Fixed seed UUIDs ───────────────────────────────────────────────────────────

# Scenarios
_S_INTRO       = uuid.UUID("10000000-0000-0000-0000-000000000001")
_S_TRANSFERS   = uuid.UUID("10000000-0000-0000-0000-000000000002")
_S_DEFI        = uuid.UUID("10000000-0000-0000-0000-000000000003")

# Coins
_C_ETH  = uuid.UUID("20000000-0000-0000-0000-000000000001")
_C_USDC = uuid.UUID("20000000-0000-0000-0000-000000000002")
_C_DAI  = uuid.UUID("20000000-0000-0000-0000-000000000003")
_C_SOL  = uuid.UUID("20000000-0000-0000-0000-000000000004")

# Badges
_B_WALLET_ROOKIE    = uuid.UUID("30000000-0000-0000-0000-000000000001")
_B_DEX_EXPLORER     = uuid.UUID("30000000-0000-0000-0000-000000000002")
_B_SEASON_CHAMPION  = uuid.UUID("30000000-0000-0000-0000-000000000003")

# Theory slides
_TS = [uuid.UUID(f"40000000-0000-0000-0000-{i:012d}") for i in range(1, 10)]

# Quiz questions
_QQ = [uuid.UUID(f"50000000-0000-0000-0000-{i:012d}") for i in range(1, 7)]

# Quiz answers
_QA = [uuid.UUID(f"60000000-0000-0000-0000-{i:012d}") for i in range(1, 19)]

# Task slides
_TSK = [uuid.UUID(f"70000000-0000-0000-0000-{i:012d}") for i in range(1, 6)]

# Dev: Actors
_ACT1 = uuid.UUID("80000000-0000-0000-0000-000000000001")
_ACT2 = uuid.UUID("80000000-0000-0000-0000-000000000002")
_ACT3 = uuid.UUID("80000000-0000-0000-0000-000000000003")
_ACT4 = uuid.UUID("80000000-0000-0000-0000-000000000004")
_ACT5 = uuid.UUID("80000000-0000-0000-0000-000000000005")
_ACT_MARKET_MAKER = uuid.UUID("80000000-0000-0000-0000-000000000006")
_ACT7  = uuid.UUID("80000000-0000-0000-0000-000000000007")
_ACT8  = uuid.UUID("80000000-0000-0000-0000-000000000008")
_ACT9  = uuid.UUID("80000000-0000-0000-0000-000000000009")
_ACT10 = uuid.UUID("80000000-0000-0000-0000-000000000010")
_ACT11 = uuid.UUID("80000000-0000-0000-0000-000000000011")
_ACT12 = uuid.UUID("80000000-0000-0000-0000-000000000012")
_ACT13 = uuid.UUID("80000000-0000-0000-0000-000000000013")

# Dev: Users
_U1 = uuid.UUID("90000000-0000-0000-0000-000000000001")
_U2 = uuid.UUID("90000000-0000-0000-0000-000000000002")

# Dev: Agents
_AG1  = uuid.UUID("a0000000-0000-0000-0000-000000000001")
_AG2  = uuid.UUID("a0000000-0000-0000-0000-000000000002")
_AG3  = uuid.UUID("a0000000-0000-0000-0000-000000000003")
_AG4  = uuid.UUID("a0000000-0000-0000-0000-000000000004")
_AG5  = uuid.UUID("a0000000-0000-0000-0000-000000000005")
_AG6  = uuid.UUID("a0000000-0000-0000-0000-000000000006")
_AG7  = uuid.UUID("a0000000-0000-0000-0000-000000000007")
_AG8  = uuid.UUID("a0000000-0000-0000-0000-000000000008")
_AG9  = uuid.UUID("a0000000-0000-0000-0000-000000000009")
_AG10 = uuid.UUID("a0000000-0000-0000-0000-000000000010")

# Dev: Events
_EV1 = uuid.UUID("00000000-0000-4000-8000-000000000001")
_EV2 = uuid.UUID("00000000-0000-4000-8000-000000000002")
_EV3 = uuid.UUID("00000000-0000-4000-8000-000000000003")

# Dev: Season
_SEASON_PAST1 = uuid.UUID("b0000000-0000-0000-0000-000000000011")  # 2026-03-31
_SEASON_PAST2 = uuid.UUID("b0000000-0000-0000-0000-000000000012")  # 2026-04-07
_SEASON1      = uuid.UUID("b0000000-0000-0000-0000-000000000001")  # 2026-04-14 (current)

# Dev: Liquidity pools
_LP1 = uuid.UUID("c0000000-0000-0000-0000-000000000001")
_LP2 = uuid.UUID("c0000000-0000-0000-0000-000000000002")
_LP3 = uuid.UUID("c0000000-0000-0000-0000-000000000003")

# Dev: Exchanges
_EX1 = uuid.UUID("d0000000-0000-0000-0000-000000000001")
_EX2 = uuid.UUID("d0000000-0000-0000-0000-000000000002")
_EX3 = uuid.UUID("d0000000-0000-0000-0000-000000000003")
_EX4 = uuid.UUID("d0000000-0000-0000-0000-000000000004")
_EX5 = uuid.UUID("d0000000-0000-0000-0000-000000000005")
_EX6 = uuid.UUID("d0000000-0000-0000-0000-000000000006")

# Dev: Agent actions
_AA1 = uuid.UUID("e0000000-0000-0000-0000-000000000001")
_AA2 = uuid.UUID("e0000000-0000-0000-0000-000000000002")
_AA3 = uuid.UUID("e0000000-0000-0000-0000-000000000003")

_T_EVENT_1 = datetime(2026, 4, 15, 9, 0, tzinfo=UTC)
_T_EVENT_2 = datetime(2026, 4, 15, 9, 10, tzinfo=UTC)
_T_EVENT_3 = datetime(2026, 4, 15, 9, 20, tzinfo=UTC)
_T_SAVE_ACTION = datetime(2026, 4, 15, 10, 0, tzinfo=UTC)
_T_RISK_ACTION = datetime(2026, 4, 15, 10, 3, tzinfo=UTC)
_T_TRADE_1 = datetime(2026, 4, 15, 10, 4, tzinfo=UTC)
_T_BALANCED_ACTION = datetime(2026, 4, 15, 10, 6, tzinfo=UTC)
_T_TRADE_2 = datetime(2026, 4, 15, 10, 8, tzinfo=UTC)
_T_TRADE_3 = datetime(2026, 4, 15, 11, 0, tzinfo=UTC)
_T_TRADE_4 = datetime(2026, 4, 15, 11, 30, tzinfo=UTC)
_T_TRADE_5 = datetime(2026, 4, 16, 9, 0, tzinfo=UTC)
_T_TRADE_6 = datetime(2026, 4, 16, 14, 0, tzinfo=UTC)


async def seed_if_empty() -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Scenario).limit(1))
        if result.scalar_one_or_none() is not None:
            logger.info("Database already seeded, skipping")
            return

        logger.info("Seeding database with canonical and dev data...")
        try:
            await _seed_canonical(session)
            await _seed_dev(session)
            await session.commit()
            logger.info("Database seeded successfully")
        except Exception:
            await session.rollback()
            logger.exception("Failed to seed database")
            raise


async def _seed_canonical(session: AsyncSession) -> None:
    # ── Badges ───────────────────────────────────────────────────────────────
    session.add_all([
        Badge(id=_B_WALLET_ROOKIE,   badge_key="wallet-rookie",    name="Portfelowy debiut", content="Przyznawana za wykonanie pierwszej poprawnej transakcji testowej.", xp=50.0,  icon_url="https://example.com/badges/wallet-rookie.png"),
        Badge(id=_B_DEX_EXPLORER,    badge_key="dex-explorer",     name="Odkrywca DeFi",    content="Przyznawana za ukonczenie scenariusza dotyczacego pul plynnosci i swapow.",   xp=100.0, icon_url="https://example.com/badges/dex-explorer.png"),
        Badge(id=_B_SEASON_CHAMPION, badge_key="season-champion",  name="Mistrz Sezonu",    content="Przyznawana zwyciezcy cotygodniowego sezonu tradingowego.",                  xp=200.0, icon_url="https://example.com/badges/season-champion.png"),
    ])

    # ── Coins ────────────────────────────────────────────────────────────────
    session.add_all([
        Coin(id=_C_ETH,  name="Ethereum",       symbol="ETH",  icon_url="https://example.com/coins/eth.png"),
        Coin(id=_C_USDC, name="USD Coin",        symbol="USDC", icon_url="https://example.com/coins/usdc.png"),
        Coin(id=_C_DAI,  name="Dai Stablecoin",  symbol="DAI",  icon_url="https://example.com/coins/dai.png"),
        Coin(id=_C_SOL,  name="Solana",          symbol="SOL",  icon_url="https://example.com/coins/sol.png"),
    ])

    # ── Scenarios ────────────────────────────────────────────────────────────
    session.add_all([
        Scenario(id=_S_INTRO,     slug="intro",     title="Intro",                    order=1, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01"), badge_id=_B_WALLET_ROOKIE),
        Scenario(id=_S_TRANSFERS, slug="transfers", title="Transfer i kryptoportfel", order=2, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01")),
        Scenario(id=_S_DEFI,      slug="defi",      title="DeFi",                     order=3, xp_reward=200.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.02"), badge_id=_B_DEX_EXPLORER),
    ])

    # ── Theory slides ────────────────────────────────────────────────────────
    session.add_all([
        TheorySlide(id=_TS[0], scenario_id=_S_INTRO,     title="Klucz publiczny i prywatny",   content="Klucz publiczny sluzy do odbierania srodkow, a klucz prywatny daje pelna kontrole nad portfelem.", order=1),
        TheorySlide(id=_TS[1], scenario_id=_S_INTRO,     title="Najwieksza tajemnica portfela", content="Fraza seed i klucz prywatny musza pozostac tajne, bo ich utrata oznacza utrate srodkow.",           order=2),
        TheorySlide(id=_TS[2], scenario_id=_S_INTRO,     title="Nieodwracalnosc transakcji",    content="Transakcje blockchain nie maja opcji cofniecia, dlatego adres odbiorcy trzeba sprawdzac bardzo dokladnie.", order=3),
        TheorySlide(id=_TS[3], scenario_id=_S_TRANSFERS, title="Adres odbiorcy",                content="Przed wykonaniem transferu porownaj poczatek i koniec adresu, aby uniknac kosztownej pomylki.",    order=1),
        TheorySlide(id=_TS[4], scenario_id=_S_TRANSFERS, title="Oplata sieciowa",               content="Kazdy transfer zuzywa gas, dlatego saldo musi pokrywac kwote przelewu i oplaty.",                   order=2),
        TheorySlide(id=_TS[5], scenario_id=_S_TRANSFERS, title="Historia aktywnosci",           content="Analiza historii portfela pomaga wykrywac nieudane proby wysylek i planowac kolejne kroki.",        order=3),
        TheorySlide(id=_TS[6], scenario_id=_S_DEFI,      title="Czym jest pula plynnosci",      content="Pula plynnosci laczy dwa tokeny i pozwala na swap bez centralnego posrednika.",                     order=1),
        TheorySlide(id=_TS[7], scenario_id=_S_DEFI,      title="Slippage i kurs",               content="Im mniejsza pula w relacji do zlecenia, tym gorszy kurs i wiekszy slippage dla uzytkownika.",      order=2),
        TheorySlide(id=_TS[8], scenario_id=_S_DEFI,      title="Ryzyko DeFi",                   content="Swapy i protokoly DeFi wymagaja sprawdzania oplat, plynnosci oraz wiarygodnosci kontraktow.",      order=3),
    ])

    # ── Quiz questions ───────────────────────────────────────────────────────
    session.add_all([
        QuizQuestion(id=_QQ[0], scenario_id=_S_INTRO,     content="Komu mozesz bezpiecznie udostepnic swoj klucz prywatny?",     order=1),
        QuizQuestion(id=_QQ[1], scenario_id=_S_INTRO,     content="Co stanie sie po wysylce srodkow na zly adres?",              order=2),
        QuizQuestion(id=_QQ[2], scenario_id=_S_TRANSFERS, content="Co trzeba sprawdzic przed wysylka testowego przelewu?",       order=1),
        QuizQuestion(id=_QQ[3], scenario_id=_S_TRANSFERS, content="Dlaczego historia aktywnosci portfela jest przydatna?",       order=2),
        QuizQuestion(id=_QQ[4], scenario_id=_S_DEFI,      content="Po czym backend rozpoznaje poprawna pule dla pary tokenow?",  order=1),
        QuizQuestion(id=_QQ[5], scenario_id=_S_DEFI,      content="Co moze zwiekszyc koszt lub pogorszyc wynik swapu?",         order=2),
    ])

    # ── Quiz answers ─────────────────────────────────────────────────────────
    session.add_all([
        QuizAnswer(id=_QA[0],  question_id=_QQ[0], content="Nikomu, nawet supportowi.",                            is_correct=True,  order=1, explanation="Klucz prywatny musi pozostac tajny, bo daje pelna kontrole nad srodkami."),
        QuizAnswer(id=_QA[1],  question_id=_QQ[0], content="Kazdemu kto wysyla Ci krypto.",                        is_correct=False, order=2),
        QuizAnswer(id=_QA[2],  question_id=_QQ[0], content="Tylko znajomym z zespolu.",                            is_correct=False, order=3),
        QuizAnswer(id=_QA[3],  question_id=_QQ[1], content="Transakcja zostanie automatycznie cofnieta.",          is_correct=False, order=1),
        QuizAnswer(id=_QA[4],  question_id=_QQ[1], content="Srodki przepadna bezpowrotnie.",                       is_correct=True,  order=2, explanation="Transakcje blockchain sa nieodwracalne i nie maja centrum obslugi reklamacji."),
        QuizAnswer(id=_QA[5],  question_id=_QQ[1], content="Bank zablokuje siec i zwroci srodki.",                 is_correct=False, order=3),
        QuizAnswer(id=_QA[6],  question_id=_QQ[2], content="Adres odbiorcy oraz dostepne saldo.",                  is_correct=True,  order=1, explanation="Najpierw potwierdz adres odbiorcy i dostepne saldo wraz z oplata."),
        QuizAnswer(id=_QA[7],  question_id=_QQ[2], content="Kolor aplikacji portfela.",                            is_correct=False, order=2),
        QuizAnswer(id=_QA[8],  question_id=_QQ[2], content="Tylko nazwe tokena bez kwoty.",                        is_correct=False, order=3),
        QuizAnswer(id=_QA[9],  question_id=_QQ[3], content="Pozwala przegladac wczesniejsze operacje.",            is_correct=True,  order=1, explanation="Pozwala analizowac wykonane operacje i szybciej wykrywac bledy."),
        QuizAnswer(id=_QA[10], question_id=_QQ[3], content="Zastepuje klucz prywatny.",                            is_correct=False, order=2),
        QuizAnswer(id=_QA[11], question_id=_QQ[3], content="Automatycznie usuwa oplaty sieciowe.",                 is_correct=False, order=3),
        QuizAnswer(id=_QA[12], question_id=_QQ[4], content="Po unikalnej parze tokenow w kanonicznej kolejnosci.", is_correct=True,  order=1, explanation="W MVP jedna pula jest wyznaczana po unikalnej parze coin_a_id i coin_b_id."),
        QuizAnswer(id=_QA[13], question_id=_QQ[4], content="Po ostatnim adresie portfela uzytkownika.",            is_correct=False, order=2),
        QuizAnswer(id=_QA[14], question_id=_QQ[4], content="Po dowolnej kolejnosci coinow bez ograniczen.",        is_correct=False, order=3),
        QuizAnswer(id=_QA[15], question_id=_QQ[5], content="Niska plynnosc i oplata puli.",                        is_correct=True,  order=1, explanation="Niska plynnosc i oplata puli przekladaja sie na gorszy wynik wymiany."),
        QuizAnswer(id=_QA[16], question_id=_QQ[5], content="Fakt, ze token ma ikonke.",                            is_correct=False, order=2),
        QuizAnswer(id=_QA[17], question_id=_QQ[5], content="Sam numer bloku bez kwoty.",                           is_correct=False, order=3),
    ])

    # ── Task slides ──────────────────────────────────────────────────────────
    session.add_all([
        TaskSlide(id=_TSK[0], scenario_id=_S_INTRO,     title="Wyslij testowe ETH",          content="Otworz telefon, przejdz do portfela i wyslij niewielka ilosc ETH na testowy adres.",                                       order=1),
        TaskSlide(id=_TSK[1], scenario_id=_S_TRANSFERS, title="Zweryfikuj adres odbiorcy",    content="Porownaj poczatek i koniec adresu, a potem potwierdz kwote transferu wraz z oplata.",                                     order=1),
        TaskSlide(id=_TSK[2], scenario_id=_S_TRANSFERS, title="Przejrzyj historie aktywnosci", content="Sprawdz czy wykonany transfer pojawil sie w historii i czy saldo zostalo poprawnie zaktualizowane.",                    order=2),
        TaskSlide(id=_TSK[3], scenario_id=_S_DEFI,      title="Wyszukaj najlepsza pule",      content="Porownaj pule ETH/USDC oraz ETH/DAI, aby zobaczyc roznice w rezerwach i oplatach.",                                      order=1),
        TaskSlide(id=_TSK[4], scenario_id=_S_DEFI,      title="Wykonaj edukacyjny swap",      content="Zamien czesc stablecoinow na ETH i sprawdz jak zmienia sie wynik przy roznej plynnosci.",                                order=2),
    ])


async def _seed_dev(session: AsyncSession) -> None:
    # ── Actors ───────────────────────────────────────────────────────────────
    session.add_all([
        Actor(id=_ACT1, actor_type="user",  icon_url="https://example.com/icons/alicja.png"),
        Actor(id=_ACT2, actor_type="user",  icon_url="https://example.com/icons/bartek.png"),
        Actor(id=_ACT3,  actor_type="agent",        icon_url="https://example.com/icons/save.png"),
        Actor(id=_ACT4,  actor_type="agent",        icon_url="https://example.com/icons/risk.png"),
        Actor(id=_ACT5,  actor_type="agent",        icon_url="https://example.com/icons/balanced.png"),
        Actor(id=_ACT_MARKET_MAKER, actor_type="market-maker", icon_url="https://example.com/icons/market-maker.png"),
        Actor(id=_ACT7,  actor_type="agent",        icon_url="https://example.com/icons/fomo.png"),
        Actor(id=_ACT8,  actor_type="agent",        icon_url="https://example.com/icons/contrarian.png"),
        Actor(id=_ACT9,  actor_type="agent",        icon_url="https://example.com/icons/hodler.png"),
        Actor(id=_ACT10, actor_type="agent",        icon_url="https://example.com/icons/degen.png"),
        Actor(id=_ACT11, actor_type="agent",        icon_url="https://example.com/icons/macro.png"),
        Actor(id=_ACT12, actor_type="agent",        icon_url="https://example.com/icons/sentinel.png"),
        Actor(id=_ACT13, actor_type="agent",        icon_url="https://example.com/icons/momentum.png"),
    ])

    # ── Users ────────────────────────────────────────────────────────────────
    session.add_all([
        User(id=_U1, email="alicja@example.com", full_name="Alicja", wallet_address="0x1111111111111111111111111111111111111111", xp=150.0, level=2, is_active=True, is_verified=True, actor_id=_ACT1),
        User(id=_U2, email="bartek@example.com", full_name="Bartek", wallet_address="0x2222222222222222222222222222222222222222", xp=40.0,  level=1, is_active=True, is_verified=True, actor_id=_ACT2),
    ])

    # ── Agents ───────────────────────────────────────────────────────────────
    session.add_all([
        Agent(
            id=_AG1,
            agent_key="save",
            name="Save Agent",
            description="Capital-preservation profile with large stablecoin reserves.",
            strategy_type="conservative",
            system_prompt=ACTIVE_AGENT_PERSONAS["save"],
            actor_id=_ACT3,
        ),
        Agent(
            id=_AG2,
            agent_key="risk",
            name="Risk Agent",
            description="Upside-seeking profile willing to rotate out of stables.",
            strategy_type="aggressive",
            system_prompt=ACTIVE_AGENT_PERSONAS["risk"],
            actor_id=_ACT4,
        ),
        Agent(
            id=_AG3,
            agent_key="balanced",
            name="Balanced Agent",
            description="Moderate profile with both stable reserves and volatile exposure.",
            strategy_type="balanced",
            system_prompt=ACTIVE_AGENT_PERSONAS["balanced"],
            actor_id=_ACT5,
        ),
        Agent(
            id=_AG4,
            agent_key="fomo",
            name="FOMO Agent",
            description="Chases rallies and panic-sells into stables only during acute collapses.",
            strategy_type="aggressive",
            system_prompt=ACTIVE_AGENT_PERSONAS["fomo"],
            actor_id=_ACT7,
        ),
        Agent(
            id=_AG5,
            agent_key="contrarian",
            name="Contrarian Agent",
            description="Buys fear and sells euphoria, fading crowd sentiment extremes.",
            strategy_type="balanced",
            system_prompt=ACTIVE_AGENT_PERSONAS["contrarian"],
            actor_id=_ACT8,
        ),
        Agent(
            id=_AG6,
            agent_key="hodler",
            name="Hodler Agent",
            description="Almost never sells; treats every dip as an accumulation opportunity.",
            strategy_type="conservative",
            system_prompt=ACTIVE_AGENT_PERSONAS["hodler"],
            actor_id=_ACT9,
        ),
        Agent(
            id=_AG7,
            agent_key="degen",
            name="Degen Agent",
            description="All-in on maximum upside driven by narrative and hype.",
            strategy_type="aggressive",
            system_prompt=ACTIVE_AGENT_PERSONAS["degen"],
            actor_id=_ACT10,
        ),
        Agent(
            id=_AG8,
            agent_key="macro",
            name="Macro Agent",
            description="Reacts only to fundamental macro and regulatory catalysts, ignores noise.",
            strategy_type="balanced",
            system_prompt=ACTIVE_AGENT_PERSONAS["macro"],
            actor_id=_ACT11,
        ),
        Agent(
            id=_AG9,
            agent_key="sentinel",
            name="Sentinel Agent",
            description="Exits at the first sign of weakness; re-enters only when risk is resolved.",
            strategy_type="conservative",
            system_prompt=ACTIVE_AGENT_PERSONAS["sentinel"],
            actor_id=_ACT12,
        ),
        Agent(
            id=_AG10,
            agent_key="momentum",
            name="Momentum Agent",
            description="Rides directional trends and rotates out when momentum reverses.",
            strategy_type="aggressive",
            system_prompt=ACTIVE_AGENT_PERSONAS["momentum"],
            actor_id=_ACT13,
        ),
    ])

    # ── Liquidity pools ──────────────────────────────────────────────────────
    session.add_all([
        LiquidityPool(id=_LP1, coin_a_id=_C_ETH, coin_b_id=_C_USDC, reserve_a=Decimal("800"),   reserve_b=Decimal("2400000"), fee_pct=Decimal("0.003")),
        LiquidityPool(id=_LP2, coin_a_id=_C_SOL, coin_b_id=_C_USDC, reserve_a=Decimal("18000"), reserve_b=Decimal("2700000"), fee_pct=Decimal("0.003")),
        LiquidityPool(id=_LP3, coin_a_id=_C_ETH, coin_b_id=_C_SOL,  reserve_a=Decimal("250"),   reserve_b=Decimal("5000"),    fee_pct=Decimal("0.003")),
    ])

    # ── Actor coin balances ──────────────────────────────────────────────────
    session.add_all([
        ActorCoinBalance(actor_id=_ACT1, coin_id=_C_ETH,  amount=Decimal("0.15")),
        ActorCoinBalance(actor_id=_ACT1, coin_id=_C_USDC, amount=Decimal("120")),
        ActorCoinBalance(actor_id=_ACT1, coin_id=_C_DAI,  amount=Decimal("50")),
        ActorCoinBalance(actor_id=_ACT2, coin_id=_C_ETH,  amount=Decimal("0.08")),
        ActorCoinBalance(actor_id=_ACT2, coin_id=_C_USDC, amount=Decimal("42.5")),
        ActorCoinBalance(actor_id=_ACT3, coin_id=_C_USDC, amount=Decimal("1600")),
        ActorCoinBalance(actor_id=_ACT3, coin_id=_C_ETH,  amount=Decimal("0.7")),
        ActorCoinBalance(actor_id=_ACT3, coin_id=_C_SOL,  amount=Decimal("8")),
        ActorCoinBalance(actor_id=_ACT4, coin_id=_C_USDC, amount=Decimal("1100")),
        ActorCoinBalance(actor_id=_ACT4, coin_id=_C_ETH,  amount=Decimal("1.2")),
        ActorCoinBalance(actor_id=_ACT4, coin_id=_C_SOL,  amount=Decimal("18")),
        ActorCoinBalance(actor_id=_ACT5,  coin_id=_C_USDC, amount=Decimal("1300")),
        ActorCoinBalance(actor_id=_ACT5,  coin_id=_C_ETH,  amount=Decimal("0.95")),
        ActorCoinBalance(actor_id=_ACT5,  coin_id=_C_SOL,  amount=Decimal("12")),
        # fomo — mostly volatile, small stable cushion
        ActorCoinBalance(actor_id=_ACT7,  coin_id=_C_ETH,  amount=Decimal("1.4")),
        ActorCoinBalance(actor_id=_ACT7,  coin_id=_C_SOL,  amount=Decimal("22")),
        ActorCoinBalance(actor_id=_ACT7,  coin_id=_C_USDC, amount=Decimal("300")),
        # contrarian — balanced across all assets
        ActorCoinBalance(actor_id=_ACT8,  coin_id=_C_ETH,  amount=Decimal("0.9")),
        ActorCoinBalance(actor_id=_ACT8,  coin_id=_C_SOL,  amount=Decimal("14")),
        ActorCoinBalance(actor_id=_ACT8,  coin_id=_C_USDC, amount=Decimal("1200")),
        ActorCoinBalance(actor_id=_ACT8,  coin_id=_C_DAI,  amount=Decimal("400")),
        # hodler — heavy ETH, minimal stables
        ActorCoinBalance(actor_id=_ACT9,  coin_id=_C_ETH,  amount=Decimal("2.5")),
        ActorCoinBalance(actor_id=_ACT9,  coin_id=_C_SOL,  amount=Decimal("30")),
        ActorCoinBalance(actor_id=_ACT9,  coin_id=_C_USDC, amount=Decimal("100")),
        # degen — maximum volatile exposure, almost no stables
        ActorCoinBalance(actor_id=_ACT10, coin_id=_C_ETH,  amount=Decimal("1.8")),
        ActorCoinBalance(actor_id=_ACT10, coin_id=_C_SOL,  amount=Decimal("35")),
        ActorCoinBalance(actor_id=_ACT10, coin_id=_C_USDC, amount=Decimal("80")),
        # macro — ETH-weighted with solid stable reserve
        ActorCoinBalance(actor_id=_ACT11, coin_id=_C_ETH,  amount=Decimal("1.1")),
        ActorCoinBalance(actor_id=_ACT11, coin_id=_C_USDC, amount=Decimal("1500")),
        ActorCoinBalance(actor_id=_ACT11, coin_id=_C_DAI,  amount=Decimal("500")),
        # sentinel — predominantly stables, small volatile allocation
        ActorCoinBalance(actor_id=_ACT12, coin_id=_C_USDC, amount=Decimal("2000")),
        ActorCoinBalance(actor_id=_ACT12, coin_id=_C_ETH,  amount=Decimal("0.4")),
        ActorCoinBalance(actor_id=_ACT12, coin_id=_C_SOL,  amount=Decimal("5")),
        # momentum — diversified, ready to rotate fast
        ActorCoinBalance(actor_id=_ACT13, coin_id=_C_ETH,  amount=Decimal("1.0")),
        ActorCoinBalance(actor_id=_ACT13, coin_id=_C_SOL,  amount=Decimal("16")),
        ActorCoinBalance(actor_id=_ACT13, coin_id=_C_USDC, amount=Decimal("1100")),
    ])

    # ── Exchanges ────────────────────────────────────────────────────────────
    session.add_all([
        # Market-maker seeding trades
        Exchange(id=_EX1, actor_id=_ACT_MARKET_MAKER, from_coin_id=_C_USDC, to_coin_id=_C_ETH,  from_amount=Decimal("500"), to_amount=Decimal("0.18"),  slippage=Decimal("0"), fee_amount=Decimal("1.5"),  xp_gained=0.0, created_at=_T_TRADE_1, updated_at=_T_TRADE_1),
        Exchange(id=_EX2, actor_id=_ACT_MARKET_MAKER, from_coin_id=_C_SOL,  to_coin_id=_C_USDC, from_amount=Decimal("5"),   to_amount=Decimal("735"),   slippage=Decimal("0"), fee_amount=Decimal("2.2"),  xp_gained=0.0, created_at=_T_TRADE_2, updated_at=_T_TRADE_2),
        # Alicja's trade history
        Exchange(id=_EX3, actor_id=_ACT1, from_coin_id=_C_USDC, to_coin_id=_C_ETH,  from_amount=Decimal("300"), to_amount=Decimal("0.1"),   slippage=Decimal("0.000001"), fee_amount=Decimal("0.9"),  xp_gained=10.0, created_at=_T_TRADE_3, updated_at=_T_TRADE_3),
        Exchange(id=_EX4, actor_id=_ACT1, from_coin_id=_C_ETH,  to_coin_id=_C_USDC, from_amount=Decimal("0.05"), to_amount=Decimal("149.5"), slippage=Decimal("0.000001"), fee_amount=Decimal("0.45"), xp_gained=10.0, created_at=_T_TRADE_4, updated_at=_T_TRADE_4),
        # Bartek's trade history
        Exchange(id=_EX5, actor_id=_ACT2, from_coin_id=_C_USDC, to_coin_id=_C_SOL,  from_amount=Decimal("50"),  to_amount=Decimal("0.33"),  slippage=Decimal("0.000001"), fee_amount=Decimal("0.15"), xp_gained=10.0, created_at=_T_TRADE_5, updated_at=_T_TRADE_5),
        Exchange(id=_EX6, actor_id=_ACT2, from_coin_id=_C_SOL,  to_coin_id=_C_USDC, from_amount=Decimal("0.2"), to_amount=Decimal("29.9"),  slippage=Decimal("0.000001"), fee_amount=Decimal("0.09"), xp_gained=10.0, created_at=_T_TRADE_6, updated_at=_T_TRADE_6),
    ])

    # ── Events ───────────────────────────────────────────────────────────────
    session.add_all([
        Event(id=_EV1, title="ETH validators approve fee-market tune-up", content="Ethereum validators coordinate around a small fee-market tune-up, improving execution predictability without changing staking rewards.", event_type="news", severity=5.0, status="active", is_follow_up=False, follow_up_streak=0, created_at=_T_EVENT_1, updated_at=_T_EVENT_1),
        Event(id=_EV2, title="Stable pools absorb a wave of defensive flow", content="Stablecoin pools receive a wave of defensive deposits after traders trim volatile exposure before a macro data release.", event_type="news", severity=5.0, status="active", is_follow_up=False, follow_up_streak=0, created_at=_T_EVENT_2, updated_at=_T_EVENT_2),
        Event(id=_EV3, title="SOL app revenue jumps after wallet campaign", content="Solana application revenue rises after a wallet campaign brings new users into on-chain consumer apps and raises short-term risk appetite.", event_type="news", severity=5.0, status="active", is_follow_up=False, follow_up_streak=0, created_at=_T_EVENT_3, updated_at=_T_EVENT_3),
    ])

    # ── Agent actions ────────────────────────────────────────────────────────
    session.add_all([
        AgentAction(id=_AA1, agent_id=_AG1, event_id=_EV1, exchange_id=None, decision_type="hold", reason="Signal was mixed and defensive reserves were already high.", status="executed", created_at=_T_SAVE_ACTION, updated_at=_T_SAVE_ACTION),
        AgentAction(id=_AA2, agent_id=_AG2, event_id=_EV3, exchange_id=_EX1, decision_type="swap", reason="Rotated into upside after a constructive adoption signal.", status="executed", created_at=_T_RISK_ACTION, updated_at=_T_RISK_ACTION),
        AgentAction(id=_AA3, agent_id=_AG3, event_id=_EV2, exchange_id=None, decision_type="hold", reason="Held while waiting for a catalyst with clearer execution edge.", status="executed", created_at=_T_BALANCED_ACTION, updated_at=_T_BALANCED_ACTION),
    ])

    # ── User learning states ─────────────────────────────────────────────────
    session.add_all([
        UserLearningState(user_id=_U1, scenario_id=_S_INTRO,     theory_passed=True,  quiz_passed=True,  best_quiz_score=100.0, task_passed=True),
        UserLearningState(user_id=_U1, scenario_id=_S_TRANSFERS, theory_passed=True,  quiz_passed=True,  best_quiz_score=50.0,  task_passed=False),
        UserLearningState(user_id=_U1, scenario_id=_S_DEFI,      theory_passed=False, quiz_passed=False, best_quiz_score=0.0,   task_passed=False),
        UserLearningState(user_id=_U2, scenario_id=_S_INTRO,     theory_passed=True,  quiz_passed=False, best_quiz_score=50.0,  task_passed=False),
        UserLearningState(user_id=_U2, scenario_id=_S_TRANSFERS, theory_passed=False, quiz_passed=False, best_quiz_score=0.0,   task_passed=False),
        UserLearningState(user_id=_U2, scenario_id=_S_DEFI,      theory_passed=False, quiz_passed=False, best_quiz_score=0.0,   task_passed=False),
    ])

    # ── User badges ──────────────────────────────────────────────────────────
    session.add_all([
        UserBadge(user_id=_U1, badge_id=_B_WALLET_ROOKIE),
        UserBadge(user_id=_U1, badge_id=_B_DEX_EXPLORER),
        UserBadge(user_id=_U1, badge_id=_B_SEASON_CHAMPION),
        UserBadge(user_id=_U2, badge_id=_B_WALLET_ROOKIE),
    ])

    # ── Current season + start-of-week snapshots ─────────────────────────────
    # Prices: ETH=3000 USDC (pool 2400000/800), SOL=150 USDC (pool 2700000/18000)
    # Alicja (ACT1): 0.15 ETH + 120 USDC = 570 USDC current
    # Bartek (ACT2): 0.08 ETH + 42.5 USDC = 282.5 USDC current
    # Chain: S1 start→end=S2 start→end=S3(current) start
    #   S1 (2026-03-31): Alicja 450→480 (+30), Bartek 230→240 (+10)
    #   S2 (2026-04-07): Alicja 480→520 (+40), Bartek 240→250 (+10)
    #   S3 (2026-04-14): Alicja 520→...,  Bartek 250→... (live)
    _week1 = datetime(2026, 3, 31, 0, 0, tzinfo=UTC)
    _week2 = datetime(2026, 4,  7, 0, 0, tzinfo=UTC)
    _week3 = datetime(2026, 4, 14, 0, 0, tzinfo=UTC)
    session.add_all([
        Season(
            id=_SEASON_PAST1,
            starts_at=_week1,
            ends_at=_week2,
            is_current=False,
            xp_reward_1st=1000.0,
            xp_reward_2nd=500.0,
            xp_reward_3rd=250.0,
            badge_id=_B_SEASON_CHAMPION,
            finalized_at=_week2,
        ),
        Season(
            id=_SEASON_PAST2,
            starts_at=_week2,
            ends_at=_week3,
            is_current=False,
            xp_reward_1st=1000.0,
            xp_reward_2nd=500.0,
            xp_reward_3rd=250.0,
            badge_id=_B_SEASON_CHAMPION,
            finalized_at=_week3,
        ),
        Season(
            id=_SEASON1,
            starts_at=_week3,
            ends_at=datetime(2026, 4, 21, 0, 0, tzinfo=UTC),
            is_current=True,
            xp_reward_1st=1000.0,
            xp_reward_2nd=500.0,
            xp_reward_3rd=250.0,
            badge_id=_B_SEASON_CHAMPION,
        ),
    ])
    session.add_all([
        # Season 1 (2026-03-31): start snapshots
        SeasonUserSnapshot(season_id=_SEASON_PAST1, user_id=_U1, snapshot_type="start", portfolio_usdc=Decimal("450")),
        SeasonUserSnapshot(season_id=_SEASON_PAST1, user_id=_U2, snapshot_type="start", portfolio_usdc=Decimal("230")),
        # Season 1: end snapshots (= season 2 start)
        SeasonUserSnapshot(season_id=_SEASON_PAST1, user_id=_U1, snapshot_type="end",   portfolio_usdc=Decimal("480")),
        SeasonUserSnapshot(season_id=_SEASON_PAST1, user_id=_U2, snapshot_type="end",   portfolio_usdc=Decimal("240")),
        # Season 2 (2026-04-07): start snapshots
        SeasonUserSnapshot(season_id=_SEASON_PAST2, user_id=_U1, snapshot_type="start", portfolio_usdc=Decimal("480")),
        SeasonUserSnapshot(season_id=_SEASON_PAST2, user_id=_U2, snapshot_type="start", portfolio_usdc=Decimal("240")),
        # Season 2: end snapshots (= season 3 start)
        SeasonUserSnapshot(season_id=_SEASON_PAST2, user_id=_U1, snapshot_type="end",   portfolio_usdc=Decimal("520")),
        SeasonUserSnapshot(season_id=_SEASON_PAST2, user_id=_U2, snapshot_type="end",   portfolio_usdc=Decimal("250")),
        # Season 3 (current, 2026-04-14): start snapshots only
        SeasonUserSnapshot(season_id=_SEASON1, user_id=_U1, snapshot_type="start", portfolio_usdc=Decimal("520")),
        SeasonUserSnapshot(season_id=_SEASON1, user_id=_U2, snapshot_type="start", portfolio_usdc=Decimal("250")),
    ])
