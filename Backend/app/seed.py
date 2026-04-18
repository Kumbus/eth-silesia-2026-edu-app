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

# Badges - Scenarios
_B_GENESIS_BLOCK      = uuid.UUID("30000000-0000-0000-0000-000000000001")
_B_MEMPOOL_LORD       = uuid.UUID("30000000-0000-0000-0000-000000000002")
_B_PURE_BLOOD_DEGEN   = uuid.UUID("30000000-0000-0000-0000-000000000003")

# Badges - XP Milestones
_B_XP_100             = uuid.UUID("30000000-0000-0000-0000-000000000010")
_B_XP_500             = uuid.UUID("30000000-0000-0000-0000-000000000011")
_B_XP_1000            = uuid.UUID("30000000-0000-0000-0000-000000000012")
_B_XP_2500            = uuid.UUID("30000000-0000-0000-0000-000000000013")
_B_XP_5000            = uuid.UUID("30000000-0000-0000-0000-000000000014")
_B_XP_10000           = uuid.UUID("30000000-0000-0000-0000-000000000015")

# Badges - USD Balance Milestones
_B_USD_0              = uuid.UUID("30000000-0000-0000-0000-000000000020")
_B_USD_500            = uuid.UUID("30000000-0000-0000-0000-000000000021")
_B_USD_1000           = uuid.UUID("30000000-0000-0000-0000-000000000022")
_B_USD_2500           = uuid.UUID("30000000-0000-0000-0000-000000000023")
_B_USD_5000           = uuid.UUID("30000000-0000-0000-0000-000000000024")
_B_USD_10000          = uuid.UUID("30000000-0000-0000-0000-000000000025")
_B_USD_50000          = uuid.UUID("30000000-0000-0000-0000-000000000026")
_B_USD_100000         = uuid.UUID("30000000-0000-0000-0000-000000000027")
_B_USD_250000         = uuid.UUID("30000000-0000-0000-0000-000000000028")
_B_USD_500000         = uuid.UUID("30000000-0000-0000-0000-000000000029")
_B_USD_1M             = uuid.UUID("30000000-0000-0000-0000-000000000030")

# Badges - Transaction Milestones
_B_TX_1               = uuid.UUID("30000000-0000-0000-0000-000000000040")
_B_TX_5               = uuid.UUID("30000000-0000-0000-0000-000000000041")
_B_TX_10              = uuid.UUID("30000000-0000-0000-0000-000000000042")
_B_TX_50              = uuid.UUID("30000000-0000-0000-0000-000000000043")
_B_TX_100             = uuid.UUID("30000000-0000-0000-0000-000000000044")
_B_TX_500             = uuid.UUID("30000000-0000-0000-0000-000000000045")

# Badges - Special Tasks
_B_ALL_COINS          = uuid.UUID("30000000-0000-0000-0000-000000000050")
_B_QUIZ_ZERO          = uuid.UUID("30000000-0000-0000-0000-000000000051")
_B_SEASON_CHAMPION    = uuid.UUID("30000000-0000-0000-0000-000000000060")

# Theory slides
_TS = [uuid.UUID(f"40000000-0000-0000-0000-{i:012d}") for i in range(1, 13)]

# Quiz questions
_QQ = [uuid.UUID(f"50000000-0000-0000-0000-{i:012d}") for i in range(1, 13)]

# Quiz answers
_QA = [uuid.UUID(f"60000000-0000-0000-0000-{i:012d}") for i in range(1, 49)]

# Task slides
_TSK = [uuid.UUID(f"70000000-0000-0000-0000-{i:012d}") for i in range(1, 10)]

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
    session.add_all([
        # Scenarios
        Badge(id=_B_GENESIS_BLOCK, badge_key="genesis-block", name="Genesis Block", content="Wykonałeś pierwszy krok w zdecentralizowany świat i wygenerowałeś swój pierwszy blok wiedzy. Witaj w Web3!", xp=0.0, icon_url="/badges/-e-scenario1.png"),
        Badge(id=_B_MEMPOOL_LORD, badge_key="mempool-lord", name="Władca Mempoola", content="Wysyłanie, odbieranie i opłaty sieciowe (gas fees) nie mają już przed Tobą tajemnic.", xp=0.0, icon_url="/badges/-e-scenario2.png"),
        Badge(id=_B_PURE_BLOOD_DEGEN, badge_key="pure-blood-degen", name="Degen Czystej Krwi", content="Staking, poole płynności i smart kontrakty opanowane do perfekcji. Jesteś prawdziwym Yield Farmerem.", xp=0.0, icon_url="/badges/-e-scenario3.png"),

        # XP Milestones
        Badge(id=_B_XP_100, badge_key="xp100", name="Świeżak z Seed Phrase", content="Pierwsze koty za płoty. Masz już fundamenty wiedzy o blockchainie.", xp=0.0, icon_url="/badges/-e-xp100.png"),
        Badge(id=_B_XP_500, badge_key="xp500", name="Adept Kryptografii", content="Proof of Work? Proof of Stake? Zaczynasz kumać, o co w tym wszystkim biega.", xp=0.0, icon_url="/badges/-e-xp500.png"),
        Badge(id=_B_XP_1000, badge_key="xp1000", name="Cypherpunk", content="Twoja wiedza o kryptografii i prywatności rośnie szybciej niż trudność kopania Bitcoina.", xp=0.0, icon_url="/badges/-e-xp1000.png"),
        Badge(id=_B_XP_2500, badge_key="xp2500", name="Węzeł Weryfikujący (Validator)", content="Znasz zasady konsensusu od podszewki. Stajesz się filarem naszej społeczności.", xp=0.0, icon_url="/badges/-e-xp2500.png"),
        Badge(id=_B_XP_5000, badge_key="xp5000", name="Krypto Maximalista", content="Dla Ciebie blockchain to już nie tylko technologia, to nowy system finansowy.", xp=0.0, icon_url="/badges/-e-xp5000.png"),
        Badge(id=_B_XP_10000, badge_key="xp10000", name="Satoshi Nakamoto", content="Osiągnąłeś poziom mistrza edukacji. Kimkolwiek jesteś, z tą wiedzą możesz pisać nową historię.", xp=0.0, icon_url="/badges/-e-xp10000.png"),

        # USD Balance Milestones
        Badge(id=_B_USD_0, badge_key="usd0", name="REKT (Bankrut)", content="Kupiłeś na górce (ATH), sprzedałeś w dołku? Spokojnie, bycie zlikwidowanym to cenna lekcja pokory na rynku.", xp=0.0, icon_url="/badges/-e-usd0.png"),
        Badge(id=_B_USD_500, badge_key="usd500", name="Krewetka (Shrimp)", content="Skromne, ale solidne początki. Twój krypto-portfel zaczyna nabierać pierwszych kształtów.", xp=0.0, icon_url="/badges/-e-usd500.png"),
        Badge(id=_B_USD_1000, badge_key="usd1000", name="Krab (Crab)", content="Pierwszy tysiąc! Krok po kroku, systematycznie budujesz swój kapitał.", xp=0.0, icon_url="/badges/-e-usd1000.png"),
        Badge(id=_B_USD_2500, badge_key="usd2500", name="Ośmiornica (Octopus)", content="Masz swoje macki w kilku dobrych projektach, a Twoje saldo świeci na zielono.", xp=0.0, icon_url="/badges/-e-usd2500.png"),
        Badge(id=_B_USD_5000, badge_key="usd5000", name="Ryba (Fish)", content="Pływasz w krypto-oceanie z całkiem przyzwoitym kapitałem. Zaczynasz być zauważalny.", xp=0.0, icon_url="/badges/-e-usd5000.png"),
        Badge(id=_B_USD_10000, badge_key="usd10000", name="Delfin (Dolphin)", content="Pięć cyfr na koncie! Robisz rynkowe fale, a Twój portfel budzi szacunek.", xp=0.0, icon_url="/badges/-e-usd10000.png"),
        Badge(id=_B_USD_50000, badge_key="usd50000", name="Rekin (Shark)", content="Poczułeś krew na rynku. Wiesz, jak polować na najlepsze inwestycje.", xp=0.0, icon_url="/badges/-e-usd50000.png"),
        Badge(id=_B_USD_100000, badge_key="usd100000", name="Byk z Wall Street", content="Sześć cyfr. Nie straszne Ci żadne bessy (bear markets) – Twój kapitał pędzi w górę.", xp=0.0, icon_url="/badges/-e-usd100000.png"),
        Badge(id=_B_USD_250000, badge_key="usd250000", name="Wieloryb (Whale)", content="Twoje transakcje trzęsą rynkiem i wywołują alerty na Twitterze. Jesteś gigantem.", xp=0.0, icon_url="/badges/-e-usd250000.png"),
        Badge(id=_B_USD_500000, badge_key="usd500000", name="Krypto-Magnat", content="Pół miliona dolarów. Zdecentralizowane giełdy kłaniają Ci się w pas.", xp=0.0, icon_url="/badges/-e-usd500000.png"),
        Badge(id=_B_USD_1M, badge_key="usd1000000", name="To The Moon! 🚀", content="Witaj w elitarnym klubie milionerów. Przyznaj się, w jakim kolorze zamawiasz swoje Lamborghini?", xp=0.0, icon_url="/badges/-e-usd1000000.png"),

        # Transaction Milestones
        Badge(id=_B_TX_1, badge_key="tx1", name="Pierwszy Hash", content="Twoja pierwsza transakcja została wykopana i na zawsze zapisana w księdze głównej.", xp=0.0, icon_url="/badges/-e-tx1.png"),
        Badge(id=_B_TX_5, badge_key="tx5", name="Rozgrzany Portfel", content="Twój klucz prywatny zaczyna parzyć od używania. Pięć pomyślnych operacji na łańcuchu!", xp=0.0, icon_url="/badges/-e-tx5.png"),
        Badge(id=_B_TX_10, badge_key="tx10", name="Sponsor Górników", content="Dziesięć transakcji! Węzły w sieci i górnicy żyją z opłat od takich ludzi jak Ty.", xp=0.0, icon_url="/badges/-e-tx10.png"),
        Badge(id=_B_TX_50, badge_key="tx50", name="Aktywny Węzeł", content="Pięćdziesiąt transferów. Jesteś aktywną i integralną częścią krwiobiegu blockchainu.", xp=0.0, icon_url="/badges/-e-tx50.png"),
        Badge(id=_B_TX_100, badge_key="tx100", name="Mistrz Płynności", content="Setka pękła! Żonglujesz tokenami między portfelami z prędkością światła.", xp=0.0, icon_url="/badges/-e-tx100.png"),
        Badge(id=_B_TX_500, badge_key="tx500", name="High Frequency Trader", content="Pół tysiąca operacji na liczniku. Przyznaj się, podpiąłeś pod portfel jakiegoś bota transakcyjnego?", xp=0.0, icon_url="/badges/-e-tx500.png"),

        # Special Tasks
        Badge(id=_B_ALL_COINS,       badge_key="all-coins",       name="Dywersyfikacja Absolutna", content="Gotta catch 'em all! Posiadasz w portfelu każdy token dostępny w grze. Jesteś przygotowany na każdy scenariusz rynkowy.", xp=0.0, icon_url="/badges/-e-allcoins.png"),
        Badge(id=_B_QUIZ_ZERO,       badge_key="quiz-zero",       name="Not Financial Advice (NFA)", content="Zero punktów? Twój mózg właśnie przeszedł twardy widlec (hard fork). Zrób własny research (DYOR) i spróbuj jeszcze raz!", xp=0.0, icon_url="/badges/-e-0quiz.png"),
        Badge(id=_B_SEASON_CHAMPION, badge_key="season-champion", name="Season Champion", content="Wygrałeś sezon! Twoja strategia okazała się najlepsza spośród wszystkich graczy.", xp=500.0, icon_url="/badges/-e-season-champion.png"),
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
        Scenario(id=_S_INTRO,     slug="intro",     title="Intro",                    order=1, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01"), badge_id=_B_GENESIS_BLOCK),
        Scenario(id=_S_TRANSFERS, slug="transfers", title="Transfer i kryptoportfel", order=2, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01"), badge_id=_B_MEMPOOL_LORD),
        Scenario(id=_S_DEFI,      slug="defi",      title="DeFi",                     order=3, xp_reward=200.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.02"), badge_id=_B_PURE_BLOOD_DEGEN),
    ])

    # ── Theory slides ────────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        TheorySlide(id=_TS[0], scenario_id=_S_INTRO, title="Czym jest Blockchain? 🌐", content="To cyfrowa księga transakcji. W przeciwieństwie do systemów bankowych, nie jest kontrolowana przez jedną instytucję. Księga jest rozproszona na tysiące komputerów, co sprawia, że każda próba zmiany danych jest natychmiast wykrywana i odrzucana.", order=1),
        TheorySlide(id=_TS[1], scenario_id=_S_INTRO, title="Portfel Non-custodial 👛", content="Aplikacje takie jak MetaMask to portfele typu \"non-custodial\" (bez nadzoru). Oznacza to, że tylko Ty masz kontrolę nad swoimi kluczami prywatnymi i nikt inny nie może zablokować ani zająć Twoich środków.", order=2),
        TheorySlide(id=_TS[2], scenario_id=_S_INTRO, title="Święta zasada Frazy Seed 🗝️", content="Twój klucz do portfela to 12 losowych słów (Fraza Seed). Nigdy nie rób im screena! Najbezpieczniej jest zapisać je fizycznie na kartce papieru i schować w bezpiecznym miejscu.", order=3),
        TheorySlide(id=_TS[3], scenario_id=_S_INTRO, title="Magia odzyskiwania ♻️", content="Fraza Seed jest potężna. Jeśli zgubisz telefon lub zapomnisz hasła do aplikacji, możesz użyć swojej zapisanej frazy, aby odzyskać dostęp do swoich środków na dowolnym innym urządzeniu.", order=4),

        # _S_TRANSFERS
        TheorySlide(id=_TS[4], scenario_id=_S_TRANSFERS, title="Bezpieczne adresy 📬", content="Adres publiczny to Twój numer konta (np. 0x1A2...). Kiedy wysyłasz przelew, używaj opcji \"Kopiuj-Wklej\". Zanim klikniesz wyślij, zawsze porównaj z oryginałem pierwsze i ostatnie 4 znaki wklejonego adresu.", order=1),
        TheorySlide(id=_TS[5], scenario_id=_S_TRANSFERS, title="Paliwo sieciowe (Gas Fee) ⛽", content="Przelewy nie są darmowe. Płacisz opłatę \"Gas\", która trafia do osób utrzymujących sieć. Wysokość tej opłaty nie zależy od przesyłanej kwoty, ale od aktualnego obciążenia sieci (im więcej osób robi przelewy, tym jest drożej).", order=2),
        TheorySlide(id=_TS[6], scenario_id=_S_TRANSFERS, title="Kompatybilność sieci 🚧", content="Blockchainy to oddzielne światy. Nie możesz wysłać Bitcoina (BTC) bezpośrednio na adres portfela Ethereum. Wysłanie środków na adres innej, niekompatybilnej sieci spowoduje ich bezpowrotną utratę.", order=3),
        TheorySlide(id=_TS[7], scenario_id=_S_TRANSFERS, title="Eksplorator Bloków 🔍", content="W krypto wszystko jest publiczne. Strony takie jak Etherscan to tzw. Eksploratory Bloków. Służą one do podglądania statusu transakcji i historii operacji na dowolnym adresie publicznym.", order=4),

        # _S_DEFI
        TheorySlide(id=_TS[8],  scenario_id=_S_DEFI, title="Smart Kontrakty 🤖", content="W DeFi nie ma prezesów ani pośredników. Ich rolę przejmuje Smart Kontrakt – samowykonujący się kod działający na blockchainie, który automatycznie realizuje wymiany na z góry określonych warunkach.", order=1),
        TheorySlide(id=_TS[9],  scenario_id=_S_DEFI, title="Zrozumieć Stablecoiny 💵", content="Rynki krypto bywają szalone. Aby przeczekać spadki, używa się Stablecoinów (np. USDC). To specjalne tokeny, których wartość jest sztucznie powiązana 1:1 z walutą tradycyjną, np. dolarem.", order=2),
        TheorySlide(id=_TS[10], scenario_id=_S_DEFI, title="Connect Wallet 🔌", content="Aby użyć giełdy zdecentralizowanej (DEX), musisz kliknąć \"Connect Wallet\". Oznacza to udzielenie aplikacji uprawnień do widzenia Twojego adresu i proszenia Cię o zatwierdzanie transakcji (aplikacja nadal nie ma dostępu do Twojej Frazy Seed).", order=3),
        TheorySlide(id=_TS[11], scenario_id=_S_DEFI, title="Swap i Slippage 🔄", content="Wymiana to \"Swap\". Ze względu na wahania cen w trakcie wymiany, ustawiasz tolerancję zwaną \"Slippage\". Jeśli cena zmieni się na rynku bardziej, niż pozwolił na to Twój ustawiony Slippage, transakcja Swap zakończy się błędem (Fail).", order=4),
    ])

    # ── Quiz questions ───────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        QuizQuestion(id=_QQ[0], scenario_id=_S_INTRO, content="Gdzie najlepiej przechowywać swoją frazę seed?", order=1),
        QuizQuestion(id=_QQ[1], scenario_id=_S_INTRO, content="Co się stanie, jeśli zapomnisz hasła do aplikacji portfela, ale masz zapisaną frazę seed?", order=2),
        QuizQuestion(id=_QQ[2], scenario_id=_S_INTRO, content="Dlaczego blockchain jest uważany za bezpieczny?", order=3),
        QuizQuestion(id=_QQ[3], scenario_id=_S_INTRO, content="Co to znaczy, że portfel jest \"non-custodial\"?", order=4),

        # _S_TRANSFERS
        QuizQuestion(id=_QQ[4], scenario_id=_S_TRANSFERS, content="Od czego zależy wysokość opłaty za gaz (Gas Fee)?", order=1),
        QuizQuestion(id=_QQ[5], scenario_id=_S_TRANSFERS, content="Co powinieneś zrobić przed kliknięciem \"Wyślij\"?", order=2),
        QuizQuestion(id=_QQ[6], scenario_id=_S_TRANSFERS, content="Czy możesz wysłać bitcoina (BTC) bezpośrednio na adres portfela Ethereum (ETH)?", order=3),
        QuizQuestion(id=_QQ[7], scenario_id=_S_TRANSFERS, content="Do czego służy Eksplorator Bloków (np. Etherscan)?", order=4),

        # _S_DEFI
        QuizQuestion(id=_QQ[8],  scenario_id=_S_DEFI, content="Co to jest Smart Kontrakt w świecie DeFi?", order=1),
        QuizQuestion(id=_QQ[9],  scenario_id=_S_DEFI, content="Co to jest Stablecoin (np. USDC)?", order=2),
        QuizQuestion(id=_QQ[10], scenario_id=_S_DEFI, content="Co oznacza termin \"Connect Wallet\" na stronie giełdy DEX?", order=3),
        QuizQuestion(id=_QQ[11], scenario_id=_S_DEFI, content="Dlaczego transakcja typu \"Swap\" może się nie udać (Fail)?", order=4),
    ])

    # ── Quiz answers ─────────────────────────────────────────────────────────
    session.add_all([
        # _QQ[0] - Gdzie najlepiej przechowywać swoją frazę seed?
        QuizAnswer(id=_QA[0],  question_id=_QQ[0], content="W folderze \"Hasła\" na komputerze.", is_correct=False, order=1),
        QuizAnswer(id=_QA[1],  question_id=_QQ[0], content="W wiadomości e-mail do samego siebie.", is_correct=False, order=2),
        QuizAnswer(id=_QA[2],  question_id=_QQ[0], content="Zapisaną fizycznie na kartce i schowaną w bezpiecznym miejscu.", is_correct=True, order=3),
        QuizAnswer(id=_QA[3],  question_id=_QQ[0], content="W galerii zdjęć w telefonie jako screenshot.", is_correct=False, order=4),

        # _QQ[1] - Co się stanie, jeśli zapomnisz hasła...
        QuizAnswer(id=_QA[4],  question_id=_QQ[1], content="Tracisz środki na zawsze.", is_correct=False, order=1),
        QuizAnswer(id=_QA[5],  question_id=_QQ[1], content="Musisz napisać do supportu blockchaina.", is_correct=False, order=2),
        QuizAnswer(id=_QA[6],  question_id=_QQ[1], content="Możesz odzyskać dostęp do środków na dowolnym innym urządzeniu używając frazy seed.", is_correct=True, order=3),
        QuizAnswer(id=_QA[7],  question_id=_QQ[1], content="Musisz zapłacć karę w tokenach, aby odblokować konto.", is_correct=False, order=4),

        # _QQ[2] - Dlaczego blockchain jest uważany za bezpieczny?
        QuizAnswer(id=_QA[8],  question_id=_QQ[2], content="Ponieważ jest kontrolowany przez policję internetową.", is_correct=False, order=1),
        QuizAnswer(id=_QA[9],  question_id=_QQ[2], content="Ponieważ nikt nie ma do niego dostępu.", is_correct=False, order=2),
        QuizAnswer(id=_QA[10], question_id=_QQ[2], content="Ponieważ jest rozproszony na tysiące komputerów i każda próba zmiany danych jest natychmiast wykrywana.", is_correct=True, order=3),
        QuizAnswer(id=_QA[11], question_id=_QQ[2], content="Bo wymaga podania numeru dowodu przy każdej transakcji.", is_correct=False, order=4),

        # _QQ[3] - Co to znaczy, że portfel jest "non-custodial"?
        QuizAnswer(id=_QA[12], question_id=_QQ[3], content="Że tylko Ty masz kontrolę nad kluczami prywatnymi i nikt inny nie może zablokować Twoich środków.", is_correct=True, order=1),
        QuizAnswer(id=_QA[13], question_id=_QQ[3], content="Że portfel jest darmowy i nie pobiera żadnych opłat.", is_correct=False, order=2),
        QuizAnswer(id=_QA[14], question_id=_QQ[3], content="Że portfel wymaga podłączenia do konta bankowego.", is_correct=False, order=3),
        QuizAnswer(id=_QA[15], question_id=_QQ[3], content="Że portfel automatycznie inwestuje Twoje pieniądze.", is_correct=False, order=4),

        # _QQ[4] - Od czego zależy wysokość opłaty za gaz...
        QuizAnswer(id=_QA[16], question_id=_QQ[4], content="Od kwoty, jaką przesyłasz.", is_correct=False, order=1),
        QuizAnswer(id=_QA[17], question_id=_QQ[4], content="Od aktualnego obciążenia sieci (liczby osób wykonujących transakcje).", is_correct=True, order=2),
        QuizAnswer(id=_QA[18], question_id=_QQ[4], content="Od pory dnia w Twojej strefie czasowej.", is_correct=False, order=3),
        QuizAnswer(id=_QA[19], question_id=_QQ[4], content="Od tego, jak długo masz założony portfel.", is_correct=False, order=4),

        # _QQ[5] - Co powinieneś zrobić przed kliknięciem "Wyślij"?
        QuizAnswer(id=_QA[20], question_id=_QQ[5], content="Zrestartować telefon.", is_correct=False, order=1),
        QuizAnswer(id=_QA[21], question_id=_QQ[5], content="Porównać wklejony adres odbiorcy z oryginałem (sprawdzić początek i koniec).", is_correct=True, order=2),
        QuizAnswer(id=_QA[22], question_id=_QQ[5], content="Zmienić hasło do portfela.", is_correct=False, order=3),
        QuizAnswer(id=_QA[23], question_id=_QQ[5], content="Zadzwonić do odbiorcy, żeby potwierdzić, że jest online.", is_correct=False, order=4),

        # _QQ[6] - Czy możesz wysłać bitcoina (BTC) bezpośrednio...
        QuizAnswer(id=_QA[24], question_id=_QQ[6], content="Tak, system automatycznie je przewalutuje.", is_correct=False, order=1),
        QuizAnswer(id=_QA[25], question_id=_QQ[6], content="Nie, wysłanie środków na adres innej, niekompatybilnej sieci spowoduje ich utratę.", is_correct=True, order=2),
        QuizAnswer(id=_QA[26], question_id=_QQ[6], content="Tak, ale opłata za gaz będzie wyższa.", is_correct=False, order=3),
        QuizAnswer(id=_QA[27], question_id=_QQ[6], content="Tylko jeśli kwota jest mniejsza niż 1 ETH.", is_correct=False, order=4),

        # _QQ[7] - Do czego służy Eksplorator Bloków...
        QuizAnswer(id=_QA[28], question_id=_QQ[7], content="Do kupowania nowych tokenów.", is_correct=False, order=1),
        QuizAnswer(id=_QA[29], question_id=_QQ[7], content="Do rozmawiania z innymi użytkownikami krypto.", is_correct=False, order=2),
        QuizAnswer(id=_QA[30], question_id=_QQ[7], content="Do podglądania statusu transakcji i historii operacji na dowolnym adresie publicznym.", is_correct=True, order=3),
        QuizAnswer(id=_QA[31], question_id=_QQ[7], content="Do usuwania błędnych transakcji z sieci.", is_correct=False, order=4),

        # _QQ[8] - Co to jest Smart Kontrakt...
        QuizAnswer(id=_QA[32], question_id=_QQ[8], content="Umowa podpisana u notariusza i skopiowana na pendrive.", is_correct=False, order=1),
        QuizAnswer(id=_QA[33], question_id=_QQ[8], content="Samowykonujący się kod na blockchainie, który realizuje warunki bez pośredników.", is_correct=True, order=2),
        QuizAnswer(id=_QA[34], question_id=_QQ[8], content="Rodzaj szybciej działającego portfela.", is_correct=False, order=3),
        QuizAnswer(id=_QA[35], question_id=_QQ[8], content="Program antywirusowy chroniący giełdę.", is_correct=False, order=4),

        # _QQ[9] - Co to jest Stablecoin...
        QuizAnswer(id=_QA[36], question_id=_QQ[9], content="Token, którego cena zawsze rośnie o 1% dziennie.", is_correct=False, order=1),
        QuizAnswer(id=_QA[37], question_id=_QQ[9], content="Kryptowaluta, której nie można sprzedać przez rok.", is_correct=False, order=2),
        QuizAnswer(id=_QA[38], question_id=_QQ[9], content="Token, którego wartość jest powiązana 1:1 z walutą tradycyjną, np. dolarem.", is_correct=True, order=3),
        QuizAnswer(id=_QA[39], question_id=_QQ[9], content="Aplikacja, która nigdy się nie zawiesza.", is_correct=False, order=4),

        # _QQ[10] - Co oznacza termin "Connect Wallet"...
        QuizAnswer(id=_QA[40], question_id=_QQ[10], content="Przesłanie wszystkich swoich środków na tę stronę.", is_correct=False, order=1),
        QuizAnswer(id=_QA[41], question_id=_QQ[10], content="Podanie swojego klucza prywatnego stronie internetowej.", is_correct=False, order=2),
        QuizAnswer(id=_QA[42], question_id=_QQ[10], content="Udzielenie aplikacji uprawnień do widzenia Twojego adresu i proszenia Cię o zatwierdzanie transakcji.", is_correct=True, order=3),
        QuizAnswer(id=_QA[43], question_id=_QQ[10], content="Rejestrację konta za pomocą e-maila i hasła.", is_correct=False, order=4),

        # _QQ[11] - Dlaczego transakcja typu "Swap" może się nie udać...
        QuizAnswer(id=_QA[44], question_id=_QQ[11], content="Ponieważ Twoje połączenie Wi-Fi na chwilę zerwało.", is_correct=False, order=1),
        QuizAnswer(id=_QA[45], question_id=_QQ[11], content="Ponieważ cena zmieniła się bardziej, niż pozwolił na to ustawiony przez Ciebie \"Slippage\".", is_correct=True, order=2),
        QuizAnswer(id=_QA[46], question_id=_QQ[11], content="Ponieważ giełda DEX została zamknięta na przerwę świąteczną.", is_correct=False, order=3),
        QuizAnswer(id=_QA[47], question_id=_QQ[11], content="Ponieważ próbowałeś wymienić tokeny po godzinie 22:00.", is_correct=False, order=4),
    ])

    # ── Task slides ──────────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        TaskSlide(id=_TSK[0], scenario_id=_S_INTRO, title="Załóż swój portfel 👛 (1/3)", 
                  content="Cześć! Czas założyć Twój pierwszy portfel. To najważniejszy moment.", 
                  order=1),
        TaskSlide(id=_TSK[1], scenario_id=_S_INTRO, title="Załóż swój portfel 👛 (2/3)", 
                  content="Otwórz aplikację \"Portfel\". Po kliknięciu \"Generuj Portfel\". Zobaczysz 12 słów. Musisz je spisać w bezpiecznym miejscu dokładnie w takiej kolejności, w jakiej się pojawią.", 
                  order=2),
        TaskSlide(id=_TSK[2], scenario_id=_S_INTRO, title="Załóż swój portfel 👛 (3/3)", 
                  content="Gdy zamkniesz okno z frazą, poproszę Cię o jej ponowne wpisanie, żeby upewnić się, że nie popełniłeś błędu. Gotowy? Do dzieła!", 
                  order=3),
        
        # _S_TRANSFERS
        TaskSlide(id=_TSK[3], scenario_id=_S_TRANSFERS, title="Wyślij ETH 📬 (1/3)", 
                  content="Twój portfel jest gotowy i doładowany testowymi tokenami! Czas na pierwszą płatność.", 
                  order=1),
        TaskSlide(id=_TSK[4], scenario_id=_S_TRANSFERS, title="Wyślij ETH 📬 (2/3)", 
                  content="Skopiowałeś adres? Jest to adres twórców gry. Skopiuj go uważnie.", 
                  order=2),
        TaskSlide(id=_TSK[5], scenario_id=_S_TRANSFERS, title="Wyślij ETH 📬 (3/3)", 
                  content="Wejdź w funkcję \"Send\" w swoim portfelu, wklej adres i prześlij ETH.", 
                  order=3),
        
        # _S_DEFI
        TaskSlide(id=_TSK[6], scenario_id=_S_DEFI, title="Wykonaj Swap 🔄 (1/3)", 
                  content="Ostatni krok! Wejdziemy teraz na giełdę DEX. To tutaj dzieje się magia DeFi.", 
                  order=1),
        TaskSlide(id=_TSK[7], scenario_id=_S_DEFI, title="Wykonaj Swap 🔄 (2/3)", 
                  content="Chcemy zabezpieczyć Twoje zyski. Twoim zadaniem jest wymienić (Swap) posiadane ETH na dowolny inny coin.", 
                  order=2),
        TaskSlide(id=_TSK[8], scenario_id=_S_DEFI, title="Wykonaj Swap 🔄 (3/3)", 
                  content="Otwórz aplikację \"EthDEX\" wybierz tokeny, wpisz kwotę i zatwierdź transakcję w portfelu.", 
                  order=3),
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
        UserBadge(user_id=_U1, badge_id=_B_GENESIS_BLOCK),
        UserBadge(user_id=_U1, badge_id=_B_MEMPOOL_LORD),
        UserBadge(user_id=_U2, badge_id=_B_GENESIS_BLOCK),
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
