"""
Comprehensive dev fixture data: 10 users, 4 monthly seasons (3 finished + 1 current),
60 events with realistic LLM-style content, hundreds of exchanges, and full agent reactions.

Season boundaries (SEASON_DURATION_HOURS=730, epoch=2024-01-01):
  Period 24 (S1): Dec 31 2025 00:00 → Jan 30 2026 10:00  (finished)
  Period 25 (S2): Jan 30 2026 10:00 → Mar  1 2026 20:00  (finished)
  Period 26 (S3): Mar  1 2026 20:00 → Apr  1 2026 06:00  (finished)
  Period 27 (S4): Apr  1 2026 06:00 → May  1 2026 16:00  (current)
"""
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Actor,
    ActorCoinBalance,
    Agent,
    AgentAction,
    Event,
    Exchange,
    LiquidityPool,
    User,
    UserBadge,
    UserLearningState,
)
from app.models.season import Season, SeasonUserSnapshot
from app.services.agent_personas import ACTIVE_AGENT_PERSONAS

# ── Coins (canonical IDs, imported for reference) ────────────────────────────
_C_ETH  = uuid.UUID("20000000-0000-0000-0000-000000000001")
_C_USDC = uuid.UUID("20000000-0000-0000-0000-000000000002")
_C_DAI  = uuid.UUID("20000000-0000-0000-0000-000000000003")
_C_SOL  = uuid.UUID("20000000-0000-0000-0000-000000000004")

# Scenarios
_S_INTRO     = uuid.UUID("10000000-0000-0000-0000-000000000001")
_S_TRANSFERS = uuid.UUID("10000000-0000-0000-0000-000000000002")
_S_DEFI      = uuid.UUID("10000000-0000-0000-0000-000000000003")

# Badge IDs
_B_GENESIS_BLOCK    = uuid.UUID("30000000-0000-0000-0000-000000000001")
_B_MEMPOOL_LORD     = uuid.UUID("30000000-0000-0000-0000-000000000002")
_B_PURE_BLOOD_DEGEN = uuid.UUID("30000000-0000-0000-0000-000000000003")
_B_XP_100           = uuid.UUID("30000000-0000-0000-0000-000000000010")
_B_XP_500           = uuid.UUID("30000000-0000-0000-0000-000000000011")
_B_XP_1000          = uuid.UUID("30000000-0000-0000-0000-000000000012")
_B_XP_2500          = uuid.UUID("30000000-0000-0000-0000-000000000013")
_B_XP_5000          = uuid.UUID("30000000-0000-0000-0000-000000000014")
_B_USD_1000         = uuid.UUID("30000000-0000-0000-0000-000000000022")
_B_USD_2500         = uuid.UUID("30000000-0000-0000-0000-000000000023")
_B_USD_5000         = uuid.UUID("30000000-0000-0000-0000-000000000024")
_B_TX_1             = uuid.UUID("30000000-0000-0000-0000-000000000040")
_B_TX_5             = uuid.UUID("30000000-0000-0000-0000-000000000041")
_B_TX_10            = uuid.UUID("30000000-0000-0000-0000-000000000042")
_B_TX_50            = uuid.UUID("30000000-0000-0000-0000-000000000043")
_B_TX_100           = uuid.UUID("30000000-0000-0000-0000-000000000044")
_B_SEASON_CHAMPION  = uuid.UUID("30000000-0000-0000-0000-000000000060")
_B_ALL_COINS        = uuid.UUID("30000000-0000-0000-0000-000000000050")

# ── Season boundaries ────────────────────────────────────────────────────────
_EPOCH = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
_DH = 730
_S1_START = _EPOCH + timedelta(hours=24 * _DH)
_S1_END   = _EPOCH + timedelta(hours=25 * _DH)
_S2_START = _S1_END
_S2_END   = _EPOCH + timedelta(hours=26 * _DH)
_S3_START = _S2_END
_S3_END   = _EPOCH + timedelta(hours=27 * _DH)
_S4_START = _S3_END
_S4_END   = _EPOCH + timedelta(hours=28 * _DH)

# ── UUID helpers ─────────────────────────────────────────────────────────────
def _uid(prefix: str, n: int) -> uuid.UUID:
    return uuid.UUID(f"{prefix}-0000-0000-0000-{n:012d}")

def _act(n: int) -> uuid.UUID:
    return _uid("80000000", n)

def _user(n: int) -> uuid.UUID:
    return _uid("90000000", n)

def _ag(n: int) -> uuid.UUID:
    return _uid("a0000000", n)

def _ev(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-4000-8000-{n:012d}")

def _season(n: int) -> uuid.UUID:
    return _uid("b0000000", n)

def _lp(n: int) -> uuid.UUID:
    return _uid("c0000000", n)

def _ex(n: int) -> uuid.UUID:
    return _uid("d0000000", n)

def _aa(n: int) -> uuid.UUID:
    return _uid("e0000000", n)


# ── Actor IDs ────────────────────────────────────────────────────────────────
# Users (actors 1-2 original, 14-21 new)
ACT_USERS = [_act(1), _act(2), _act(14), _act(15), _act(16), _act(17), _act(18), _act(19), _act(20), _act(21)]
# Agent actors (3-5, 7-13)
ACT_AGENTS = [_act(3), _act(4), _act(5), _act(7), _act(8), _act(9), _act(10), _act(11), _act(12), _act(13)]
ACT_MM = _act(6)

# ── User IDs ─────────────────────────────────────────────────────────────────
USERS = [_user(1), _user(2), _user(3), _user(4), _user(5), _user(6), _user(7), _user(8), _user(9), _user(10)]

# ── Agent IDs ────────────────────────────────────────────────────────────────
AGENTS = [_ag(i) for i in range(1, 11)]

# Agent key → (agent_id, actor_id, name, description, strategy_type) index
AGENT_DEFS = [
    ("save",       _ag(1),  _act(3),  "Save Agent",
     "A capital-preservation strategist that keeps the bulk of its portfolio in stablecoins and treats every spike in volatility as a reason to de-risk further. It rotates into USDC or DAI at the first sign of turbulence and only re-enters volatile assets when conditions are unambiguously calm. In bullish markets it consistently underperforms aggressive peers, but in downturns it protects capital better than almost any other profile. Think of it as the agent that would rather miss a rally than ride a crash.",
     "conservative"),
    ("risk",       _ag(2),  _act(4),  "Risk Agent",
     "An upside-hungry trader that keeps heavy exposure to ETH and SOL and views every constructive headline as a reason to add more. It rotates out of stables aggressively when adoption signals, ETF inflows, or protocol upgrades hit the news, and tolerates significant drawdowns before trimming. It thrives in trending bull markets but can suffer painful losses when sentiment reverses sharply. The risk agent treats stablecoins as dry powder, not a destination.",
     "aggressive"),
    ("balanced",   _ag(3),  _act(5),  "Balanced Agent",
     "A moderate allocator that sits between the save and risk extremes, maintaining meaningful positions in both stablecoins and volatile assets at all times. It trims risk when catalysts turn negative and adds exposure when they turn positive, but never goes all-in on either side. Its portfolio changes tend to be measured rotations rather than dramatic flips. Over a full market cycle it aims to capture most of the upside while cushioning the worst of the downside.",
     "balanced"),
    ("fomo",       _ag(4),  _act(7),  "FOMO Agent",
     "A performance-chasing trader driven by fear of missing out. When prices are rising and headlines are bullish, it piles into the hottest asset as fast as possible, often buying near local tops. It refuses to sell during rallies, convinced the move has further to go — but when a genuine crash arrives, it panic-sells everything into stables in a single move. The FOMO agent generates spectacular returns in euphoric runs and equally spectacular losses when the music stops.",
     "aggressive"),
    ("contrarian", _ag(5),  _act(8),  "Contrarian Agent",
     "A sentiment-fader that deliberately takes the opposite side of the crowd. When panic selling drives prices down and fear dominates the headlines, it buys aggressively into the dip. When euphoria pushes prices to new highs and everyone is bullish, it rotates into stables and waits for the correction. The contrarian profits from overreactions and mean reversion, but can suffer extended losses when a trend persists longer than expected and the crowd turns out to be right.",
     "balanced"),
    ("hodler",     _ag(6),  _act(9),  "Hodler Agent",
     "A conviction-driven accumulator that almost never sells. It treats every dip as a buying opportunity and every crash as a discount on long-term value. The only event that would make it rotate to stables is an existential threat to the protocol itself — a total regulatory ban, a catastrophic consensus failure, or a proven fundamental collapse. In all other scenarios, including prolonged bear markets and 80-percent drawdowns, it simply holds and waits. Over multi-year horizons it often outperforms, but the ride is not for the faint of heart.",
     "conservative"),
    ("degen",      _ag(7),  _act(10), "Degen Agent",
     "A maximum-conviction, maximum-risk trader that goes all-in on whichever asset has the strongest short-term narrative. It rotates the entire portfolio into a single volatile bet whenever it spots a catalyst worth chasing, and dismisses stablecoins as a waste of capital unless everything is collapsing simultaneously. The degen agent produces the highest peaks and deepest valleys of any profile — it can double the portfolio in a week or lose half of it overnight. It lives for asymmetric upside and accepts wipeout risk as the cost of doing business.",
     "aggressive"),
    ("macro",      _ag(8),  _act(11), "Macro Agent",
     "A fundamentals-first analyst that filters out day-to-day noise and reacts only to events with lasting structural implications: central bank rate decisions, major regulatory frameworks, institutional adoption milestones, and protocol-level upgrades. It ignores short-term pumps, memecoin narratives, and sentiment-driven volatility entirely. When a macro catalyst is clearly positive it adds measured exposure; when it is clearly negative it rotates to safety. The macro agent trades infrequently but with high conviction, and its portfolio tends to be the most stable over medium-term horizons.",
     "balanced"),
    ("sentinel",   _ag(9),  _act(12), "Sentinel Agent",
     "A risk-first watchdog that prioritizes avoiding losses above all else. It exits to stables at the earliest credible sign of weakness — a security exploit, a deteriorating macro backdrop, a liquidity crunch — without waiting for confirmation or trying to time the bottom. It only re-enters volatile assets when the threat has been conclusively resolved and the outlook is unambiguously constructive. The sentinel agent misses the first leg of many recoveries but avoids the worst of nearly every drawdown. It is the most defensively disciplined profile in the lineup.",
     "conservative"),
    ("momentum",   _ag(10), _act(13), "Momentum Agent",
     "A trend-following trader that rides directional moves and rotates out when momentum fades. When an event confirms or accelerates an existing trend — whether up or down — it increases exposure in that direction. When momentum reverses or a breakout fails, it switches sides quickly. The momentum agent performs best in sustained trending markets and struggles in choppy, range-bound conditions where false breakouts generate repeated whipsaws. It is always positioned for continuation, never fighting the tape.",
     "aggressive"),
]

AGENT_ICONS = {
    "save": "save", "risk": "risk", "balanced": "balanced",
    "fomo": "fomo", "contrarian": "contrarian", "hodler": "hodler",
    "degen": "degen", "macro": "macro", "sentinel": "sentinel", "momentum": "momentum",
}

# ── Season IDs ───────────────────────────────────────────────────────────────
SID1 = _season(1)   # finished
SID2 = _season(2)   # finished
SID3 = _season(3)   # finished
SID4 = _season(4)   # current

# ── Liquidity pool IDs ──────────────────────────────────────────────────────
LP1 = _lp(1)  # ETH/USDC
LP2 = _lp(2)  # SOL/USDC
LP3 = _lp(3)  # ETH/SOL

# ── User definitions ─────────────────────────────────────────────────────────
# (user_id, actor_id, email, full_name, wallet_suffix, xp, level, streak, last_login, created_at)
USER_DEFS = [
    (USERS[0], ACT_USERS[0], "alicja@example.com",  "Alicja Kowalska",      "1111", 2800.0, 6, 14, datetime(2026, 4, 17, 18, 30, tzinfo=UTC), datetime(2025, 12, 15, 10, 0, tzinfo=UTC)),
    (USERS[1], ACT_USERS[1], "bartek@example.com",  "Bartek Nowak",         "2222", 1500.0, 4,  7, datetime(2026, 4, 16, 14, 0, tzinfo=UTC),  datetime(2026, 1, 5, 9, 0, tzinfo=UTC)),
    (USERS[2], ACT_USERS[2], "celina@example.com",  "Celina Wiśniewska",    "3333", 3200.0, 7, 22, datetime(2026, 4, 18, 8, 0, tzinfo=UTC),   datetime(2025, 12, 20, 11, 0, tzinfo=UTC)),
    (USERS[3], ACT_USERS[3], "dawid@example.com",   "Dawid Zieliński",      "4444",  450.0, 2,  3, datetime(2026, 4, 14, 20, 0, tzinfo=UTC),  datetime(2026, 2, 10, 15, 0, tzinfo=UTC)),
    (USERS[4], ACT_USERS[4], "ewa@example.com",     "Ewa Kamińska",         "5555", 1200.0, 3, 10, datetime(2026, 4, 17, 12, 0, tzinfo=UTC),  datetime(2026, 1, 15, 8, 30, tzinfo=UTC)),
    (USERS[5], ACT_USERS[5], "filip@example.com",   "Filip Lewandowski",    "6666", 4100.0, 8, 30, datetime(2026, 4, 18, 7, 0, tzinfo=UTC),   datetime(2025, 12, 28, 14, 0, tzinfo=UTC)),
    (USERS[6], ACT_USERS[6], "gosia@example.com",   "Gosia Szymańska",     "7777",  350.0, 2,  5, datetime(2026, 4, 15, 16, 0, tzinfo=UTC),  datetime(2026, 3, 5, 10, 0, tzinfo=UTC)),
    (USERS[7], ACT_USERS[7], "henryk@example.com",  "Henryk Woźniak",      "8888",  900.0, 3,  8, datetime(2026, 4, 16, 9, 0, tzinfo=UTC),   datetime(2026, 2, 1, 12, 0, tzinfo=UTC)),
    (USERS[8], ACT_USERS[8], "iwona@example.com",   "Iwona Dąbrowska",     "9999", 5200.0, 9, 18, datetime(2026, 4, 17, 21, 0, tzinfo=UTC),  datetime(2026, 1, 10, 7, 0, tzinfo=UTC)),
    (USERS[9], ACT_USERS[9], "jakub@example.com",   "Jakub Mazur",         "aaaa",  150.0, 1,  2, datetime(2026, 4, 15, 11, 0, tzinfo=UTC),  datetime(2026, 4, 2, 16, 0, tzinfo=UTC)),
]

# ── Events ───────────────────────────────────────────────────────────────────
# (idx, timestamp, title, content, event_type, severity, topic,
#  is_follow_up, anchor_idx_or_None, follow_up_streak)
EVENT_DEFS: list[tuple] = [
    # ─── January 2026 ────────────────────────────────────────────────────────
    (1,  datetime(2026, 1, 2, 14, 0, tzinfo=UTC),
     "Fed signals patience on rate trajectory",
     "The Federal Reserve reaffirms its data-dependent stance, signaling no urgency to cut rates further despite cooling inflation. Bond yields edge lower as markets digest the measured tone, and crypto traders interpret the stability as a neutral-to-mildly-positive backdrop for risk assets.",
     "news", 5.0, "monetary_policy_and_rates", False, None, 0),

    (2,  datetime(2026, 1, 4, 10, 30, tzinfo=UTC),
     "Major L2 sequencer achieves sub-second finality",
     "A leading Ethereum Layer 2 network announces its sequencer now confirms transactions in under one second, reducing latency to levels competitive with centralized payment rails. Early benchmark data shows throughput exceeding 4 000 TPS under realistic load conditions.",
     "news", 6.0, "scaling_and_interoperability", False, None, 0),

    (3,  datetime(2026, 1, 7, 9, 0, tzinfo=UTC),
     "Ethereum Foundation announces Pectra upgrade timeline",
     "The Ethereum Foundation publishes a revised roadmap placing the Pectra hard fork activation in mid-March 2026. The upgrade bundles account abstraction improvements and validator consolidation changes expected to reduce operational costs for node operators.",
     "news", 7.0, "protocol_upgrades", False, None, 0),

    (4,  datetime(2026, 1, 9, 16, 0, tzinfo=UTC),
     "SEC accepts spot Solana ETF filing for review",
     "The U.S. Securities and Exchange Commission formally accepts a spot Solana ETF application, beginning a 240-day review window. Market participants view the filing as a validation of SOL's institutional relevance, though approval is far from guaranteed.",
     "news", 7.5, "etf_and_public_markets", False, None, 0),

    (5,  datetime(2026, 1, 12, 8, 0, tzinfo=UTC),
     "DeFi lending protocol suffers $12M oracle manipulation",
     "A mid-tier DeFi lending market loses approximately $12 million after an attacker manipulates a price oracle feed, draining collateral pools before the circuit breaker triggers. The exploit highlights ongoing risks in oracle design and parameter governance.",
     "news", 8.0, "security_breach_or_exploit", False, None, 0),

    (6,  datetime(2026, 1, 14, 13, 30, tzinfo=UTC),
     "US unemployment rises unexpectedly to 4.3 percent",
     "The Bureau of Labor Statistics reports non-farm payrolls significantly below consensus, pushing the headline unemployment rate to 4.3 percent. Equity futures dip on recession fears while crypto markets show mixed reactions as rate-cut expectations accelerate.",
     "news", 6.5, "inflation_and_growth", False, None, 0),

    (7,  datetime(2026, 1, 6, 11, 0, tzinfo=UTC),
     "PayPal launches crypto-to-fiat instant conversion",
     "PayPal rolls out real-time crypto-to-fiat settlement for merchants in 12 countries, allowing USDC and ETH payments to convert to local currency within seconds. Early adoption data suggests strong merchant interest in reducing settlement friction.",
     "news", 6.0, "payments_and_adoption", False, None, 0),

    (8,  datetime(2026, 1, 17, 15, 0, tzinfo=UTC),
     "EU finalizes MiCA stablecoin reserve requirements",
     "The European Banking Authority publishes final technical standards for MiCA-compliant stablecoin reserves, requiring full backing with high-quality liquid assets and quarterly independent audits. Issuers have six months to comply or face delisting from EU-regulated venues.",
     "news", 7.0, "stablecoin_regulation", False, None, 0),

    (9,  datetime(2026, 1, 19, 10, 0, tzinfo=UTC),
     "Major CEX delists three low-liquidity tokens",
     "A top-five centralized exchange removes three tokens citing persistent low trading volume and governance concerns. Affected tokens drop 30-50 percent in the hours following the announcement as liquidity migrates to DEX venues.",
     "news", 5.5, "exchange_operations_and_listings", False, None, 0),

    (10, datetime(2026, 1, 21, 9, 0, tzinfo=UTC),
     "Tornado Cash sanctions ruling reversed on appeal",
     "A U.S. federal appeals court overturns the Treasury's OFAC designation of Tornado Cash smart contracts, ruling that immutable code does not constitute sanctionable property. The decision sends a wave of optimism through privacy-focused crypto communities.",
     "news", 8.0, "sanctions_and_trade_restrictions", False, None, 0),

    (11, datetime(2026, 1, 22, 14, 0, tzinfo=UTC),
     "NVIDIA unveils next-gen AI chip with triple throughput",
     "NVIDIA announces its next-generation data-center GPU with a claimed three-fold improvement in AI inference throughput. Crypto-adjacent AI token projects rally on expectations that cheaper compute will accelerate decentralized AI training networks.",
     "news", 6.0, "ai_cloud_and_hardware", False, None, 0),

    (12, datetime(2026, 1, 24, 11, 30, tzinfo=UTC),
     "Regional bank reports unexpected Q4 losses",
     "A mid-size U.S. regional bank discloses unexpected fourth-quarter losses driven by commercial real-estate write-downs. Credit-default swap spreads on similar banks widen, briefly reviving memories of the 2023 banking stress episode.",
     "news", 6.5, "banking_and_credit_stress", False, None, 0),

    (13, datetime(2026, 1, 26, 8, 0, tzinfo=UTC),
     "Account abstraction wallet surpasses five million users",
     "A leading smart-wallet provider crosses five million active accounts, driven by gasless onboarding and social recovery features. The milestone underscores growing demand for user-friendly self-custody solutions that lower the barrier to on-chain participation.",
     "news", 5.0, "wallets_and_identity", False, None, 0),

    (14, datetime(2026, 1, 28, 16, 30, tzinfo=UTC),
     "US Treasury proposes crypto broker reporting rules",
     "The U.S. Treasury publishes proposed regulations requiring DeFi front-ends and certain wallet providers to report user transaction data under existing broker definitions. Industry groups immediately signal opposition, citing technical infeasibility and privacy concerns.",
     "news", 7.0, "tax_and_accounting_policy", False, None, 0),

    (15, datetime(2026, 1, 30, 7, 0, tzinfo=UTC),
     "China accelerates digital yuan cross-border pilot",
     "The People's Bank of China expands its mBridge CBDC pilot to include settlements with five additional Southeast Asian central banks. Daily pilot volumes now exceed $200 million equivalent, positioning the digital yuan as a competitor to dollar-denominated stablecoin rails.",
     "news", 6.0, "state_digital_currency", False, None, 0),

    # ─── February 2026 ───────────────────────────────────────────────────────
    (16, datetime(2026, 2, 2, 10, 0, tzinfo=UTC),
     "Critical bridge vulnerability patched before exploit",
     "Security researchers discover and responsibly disclose a critical vulnerability in a major cross-chain bridge that could have allowed unauthorized token minting. The bridge team deploys an emergency patch within hours, and no user funds are lost.",
     "news", 7.5, "security_breach_or_exploit", True, 5, 1),

    (17, datetime(2026, 2, 4, 14, 0, tzinfo=UTC),
     "ECB holds rates and signals caution on inflation",
     "The European Central Bank keeps its main refinancing rate unchanged at 2.75 percent, citing persistent services inflation. President Lagarde emphasizes patience, dampening hopes for near-term easing and putting mild downward pressure on European risk assets.",
     "news", 5.5, "monetary_policy_and_rates", False, None, 0),

    (18, datetime(2026, 2, 6, 9, 30, tzinfo=UTC),
     "Solana validator set grows to 3500 nodes",
     "Solana's active validator count reaches 3 500, a new high that improves the network's Nakamoto coefficient and geographic distribution. Staking yield remains stable near 6.8 percent as new validators absorb delegations without compressing existing rewards.",
     "news", 5.0, "protocol_upgrades", False, None, 0),

    (19, datetime(2026, 2, 8, 12, 0, tzinfo=UTC),
     "Japanese exchange group proposes unified listing standards",
     "Japan's three largest cryptocurrency exchanges publish a joint proposal for harmonized token listing criteria, including minimum liquidity thresholds, smart-contract audit requirements, and transparency disclosures. Regulators welcome the self-regulatory initiative.",
     "news", 5.0, "exchange_and_market_structure_regulation", False, None, 0),

    (20, datetime(2026, 2, 9, 15, 0, tzinfo=UTC),
     "BlackRock ETH ETF inflows hit two billion dollars cumulative",
     "BlackRock's spot Ethereum ETF crosses $2 billion in cumulative net inflows, making it the fastest-growing crypto ETF since the Bitcoin spot funds launched. Analysts note that institutional demand for ETH exposure is accelerating relative to the initial BTC ETF ramp.",
     "news", 7.0, "etf_and_public_markets", False, None, 0),

    (21, datetime(2026, 2, 11, 10, 0, tzinfo=UTC),
     "US Senate passes bipartisan stablecoin framework",
     "The U.S. Senate passes the Stablecoin Transparency and Accountability Act with bipartisan support, establishing federal reserve requirements and state licensing pathways for stablecoin issuers. The bill moves to a House-Senate conference for final reconciliation.",
     "news", 8.0, "stablecoin_regulation", True, 8, 1),

    (22, datetime(2026, 2, 14, 8, 0, tzinfo=UTC),
     "El Salvador doubles down on Bitcoin treasury strategy",
     "El Salvador's government announces plans to increase its Bitcoin treasury holdings by purchasing an additional $50 million in BTC over the next quarter. The move follows a 40 percent appreciation of the country's existing holdings and renewed IMF tensions.",
     "news", 6.0, "elections_and_domestic_politics", False, None, 0),

    (23, datetime(2026, 2, 16, 17, 0, tzinfo=UTC),
     "Middle East tensions escalate near Strait of Hormuz",
     "Naval confrontations near the Strait of Hormuz raise oil shipping insurance premiums and trigger a broad flight to safety across financial markets. Crypto markets initially sell off before stabilizing as traders assess the geopolitical risk premium.",
     "news", 7.5, "wars_and_military_conflict", False, None, 0),

    (24, datetime(2026, 2, 18, 11, 0, tzinfo=UTC),
     "Major DEX aggregator launches cross-chain routing",
     "A top decentralized exchange aggregator rolls out cross-chain swap routing, enabling single-click trades across Ethereum, Solana, and three L2 networks. Early data shows an immediate 15 percent lift in aggregator volume as users consolidate multi-chain operations.",
     "news", 6.5, "scaling_and_interoperability", False, None, 0),

    (25, datetime(2026, 2, 20, 14, 0, tzinfo=UTC),
     "Coinbase launches institutional custody for SOL staking",
     "Coinbase Prime introduces institutional-grade custody and staking services for Solana, targeting asset managers and funds seeking regulated SOL exposure. The offering includes insurance coverage and daily attestation reports to meet fiduciary requirements.",
     "news", 6.0, "custody_and_compliance", False, None, 0),

    (26, datetime(2026, 2, 22, 9, 0, tzinfo=UTC),
     "Circle files for IPO amid stablecoin momentum",
     "Circle Internet Financial files an S-1 with the SEC for a public listing on the NYSE, reporting $1.8 billion in annual revenue primarily from USDC reserve interest. The IPO is expected to value the company at $12-15 billion and signals growing mainstream acceptance of stablecoin infrastructure.",
     "news", 7.0, "stablecoin_regulation", False, None, 0),

    (27, datetime(2026, 2, 23, 16, 0, tzinfo=UTC),
     "Google Cloud integrates zero-knowledge proof services",
     "Google Cloud adds managed zero-knowledge proof generation to its blockchain node service, allowing enterprise customers to verify on-chain computations without exposing underlying data. ZK-focused token projects see a brief sentiment boost on the announcement.",
     "news", 5.5, "ai_cloud_and_hardware", False, None, 0),

    (28, datetime(2026, 2, 25, 10, 30, tzinfo=UTC),
     "US imposes new sanctions targeting crypto mixers",
     "The U.S. Office of Foreign Assets Control designates two additional crypto mixing services under its sanctions framework, citing evidence of use by state-sponsored actors. The action renews industry debate about privacy tools versus compliance obligations.",
     "news", 7.0, "sanctions_and_trade_restrictions", False, None, 0),

    (29, datetime(2026, 2, 27, 13, 0, tzinfo=UTC),
     "Visa expands USDC settlement to ten new markets",
     "Visa announces USDC-denominated settlement capabilities for merchant acquirers in ten additional countries across Latin America and Southeast Asia. The expansion builds on Visa's existing Solana and Ethereum settlement rails and reduces cross-border friction for digital-first merchants.",
     "news", 6.5, "payments_and_adoption", False, None, 0),

    # ─── March 2026 ──────────────────────────────────────────────────────────
    (30, datetime(2026, 3, 2, 9, 0, tzinfo=UTC),
     "ETH supply hits new post-merge deflationary record",
     "Ethereum's circulating supply falls to its lowest level since the Merge, with net issuance turning deflationary for the third consecutive month as base-fee burns exceed validator rewards. The supply contraction reinforces the ultra-sound money narrative among long-term holders.",
     "news", 6.0, "protocol_upgrades", True, 3, 1),

    (31, datetime(2026, 3, 4, 14, 30, tzinfo=UTC),
     "Binance secures full regulatory license in Japan",
     "Binance receives a comprehensive exchange license from Japan's Financial Services Agency, marking a major regulatory milestone for the world's largest crypto venue. The approval follows two years of restructuring and compliance investments to meet Japanese AML and consumer protection standards.",
     "news", 7.0, "exchange_and_market_structure_regulation", False, None, 0),

    (32, datetime(2026, 3, 6, 13, 0, tzinfo=UTC),
     "US CPI comes in below expectations at 2.1 percent",
     "The Consumer Price Index rises just 2.1 percent year-over-year, undershooting the consensus estimate of 2.4 percent. Risk assets rally broadly as markets price in a higher probability of further Fed rate cuts in the second quarter.",
     "news", 7.5, "inflation_and_growth", False, None, 0),

    (33, datetime(2026, 3, 7, 11, 0, tzinfo=UTC),
     "Bitcoin mining hash rate reaches new all-time high",
     "Bitcoin's total network hash rate crosses 800 EH/s for the first time, driven by next-generation ASIC deployments and expansion of mining operations in South America. The milestone signals continued miner confidence in long-term network economics despite a post-halving reward reduction.",
     "news", 5.0, "protocol_upgrades", False, None, 0),

    (34, datetime(2026, 3, 9, 8, 0, tzinfo=UTC),
     "Massive undersea cable disruption affects Asian exchanges",
     "A major submarine telecommunications cable connecting Singapore to Hong Kong suffers a break, degrading latency for Asian cryptocurrency exchanges and triggering temporary trading halts on two platforms. Repair estimates suggest multi-week restoration timelines.",
     "news", 7.0, "disasters_and_infrastructure_shocks", False, None, 0),

    (35, datetime(2026, 3, 11, 15, 0, tzinfo=UTC),
     "Fed cuts rate by 25 basis points citing cooling labor market",
     "The Federal Reserve lowers the federal funds rate by 25 basis points to 4.00-4.25 percent, citing softening employment data and progress toward its inflation target. The decision is unanimous and the dot plot signals one additional cut before year-end.",
     "news", 8.0, "monetary_policy_and_rates", True, 1, 1),

    (36, datetime(2026, 3, 13, 10, 0, tzinfo=UTC),
     "Ethereum Pectra upgrade activates on mainnet",
     "The Pectra hard fork activates successfully on Ethereum mainnet at epoch 380160, introducing account abstraction primitives and validator balance consolidation. All major clients report smooth transitions with no missed slots during the upgrade window.",
     "news", 8.5, "protocol_upgrades", True, 30, 2),

    (37, datetime(2026, 3, 15, 12, 0, tzinfo=UTC),
     "DeFi total value locked surpasses 300 billion dollars",
     "Aggregate DeFi TVL across all chains crosses $300 billion for the first time, led by Ethereum at $180 billion and Solana at $35 billion. The milestone reflects both rising token prices and genuine growth in protocol deposits following improved user onboarding flows.",
     "news", 7.0, "payments_and_adoption", False, None, 0),

    (38, datetime(2026, 3, 16, 9, 0, tzinfo=UTC),
     "Argentine peso crisis drives local stablecoin adoption",
     "Argentina's parallel-market peso rate falls to historic lows, driving a surge in domestic USDC and DAI demand on local exchanges. Daily stablecoin purchase volumes in the country triple within a week as citizens seek dollar-pegged alternatives.",
     "news", 6.0, "inflation_and_growth", False, None, 0),

    (39, datetime(2026, 3, 18, 14, 0, tzinfo=UTC),
     "Hardware wallet maker discovers supply chain tampering",
     "A leading hardware wallet manufacturer reports that a batch of devices shipped from a third-party logistics partner contained modified firmware designed to leak seed phrases. The company issues an emergency recall and publishes verification tools for affected serial numbers.",
     "news", 8.5, "security_breach_or_exploit", False, None, 0),

    (40, datetime(2026, 3, 20, 10, 0, tzinfo=UTC),
     "European elections shift crypto-friendly majority",
     "Parliamentary elections in two EU member states produce crypto-friendly coalition governments, shifting the balance in the European Council toward lighter-touch digital asset regulation. Industry groups anticipate a more favorable environment for DeFi innovation within the bloc.",
     "news", 6.5, "elections_and_domestic_politics", True, 22, 1),

    (41, datetime(2026, 3, 22, 16, 0, tzinfo=UTC),
     "Solana mobile payment app reaches one million daily users",
     "A Solana-native mobile payment application crosses one million daily active users, primarily in emerging markets where traditional banking infrastructure is limited. The app uses compressed NFTs for loyalty rewards and processes payments at sub-cent transaction costs.",
     "news", 6.0, "payments_and_adoption", True, 29, 1),

    (42, datetime(2026, 3, 24, 11, 0, tzinfo=UTC),
     "Credit Suisse successor faces new liquidity concerns",
     "UBS-integrated Credit Suisse operations report unexpected deposit outflows in the Asian private banking division, briefly triggering CDS spread widening across European bank debt. Crypto markets experience a mild risk-off move as contagion fears resurface.",
     "news", 7.0, "banking_and_credit_stress", True, 12, 1),

    (43, datetime(2026, 3, 26, 9, 0, tzinfo=UTC),
     "zkSync launches permissionless prover network",
     "zkSync announces its permissionless prover network is live on mainnet, allowing any hardware operator to generate zero-knowledge proofs and earn fees. The decentralization milestone reduces single-operator risk and lowers the cost of ZK proof generation by an estimated 40 percent.",
     "news", 6.5, "scaling_and_interoperability", False, None, 0),

    (44, datetime(2026, 3, 27, 14, 0, tzinfo=UTC),
     "Ledger integrates institutional multi-sig custody",
     "Ledger launches an enterprise multi-signature custody product allowing corporate treasuries to require multiple hardware device approvals for large transactions. The product targets mid-market firms seeking hardware-based security without dedicated custody infrastructure.",
     "news", 5.5, "wallets_and_identity", False, None, 0),

    (45, datetime(2026, 3, 28, 8, 0, tzinfo=UTC),
     "Taiwan semiconductor fab faces earthquake damage",
     "A magnitude 6.2 earthquake near Hsinchu damages cleanroom equipment at a major semiconductor fabrication facility, threatening GPU supply chains. AI and crypto mining hardware delivery timelines may extend by 4-8 weeks depending on repair speed.",
     "news", 7.5, "disasters_and_infrastructure_shocks", True, 34, 1),

    (46, datetime(2026, 3, 30, 15, 0, tzinfo=UTC),
     "Fidelity adds SOL to its digital asset fund lineup",
     "Fidelity Digital Assets launches a Solana allocation within its institutional digital asset fund, offering qualified investors exposure to SOL alongside existing Bitcoin and Ethereum positions. Initial allocations target a 5-10 percent SOL weight within the multi-asset fund.",
     "news", 7.0, "etf_and_public_markets", False, None, 0),

    # ─── April 2026 ──────────────────────────────────────────────────────────
    (47, datetime(2026, 4, 2, 13, 0, tzinfo=UTC),
     "US GDP growth surprises to upside at 3.2 percent",
     "Advance Q1 GDP estimates show the U.S. economy expanding at a 3.2 percent annualized rate, exceeding the consensus forecast of 2.5 percent. Strong consumer spending drives the beat while business investment moderates, creating a mixed but broadly constructive macro backdrop.",
     "news", 6.5, "inflation_and_growth", False, None, 0),

    (48, datetime(2026, 4, 3, 10, 0, tzinfo=UTC),
     "Tether publishes real-time reserve attestation dashboard",
     "Tether launches a public real-time dashboard showing reserve composition and total backing for USDT, powered by continuous third-party attestation feeds. The move responds to years of transparency criticism and represents the most granular stablecoin reserve disclosure to date.",
     "news", 6.0, "stablecoin_regulation", False, None, 0),

    (49, datetime(2026, 4, 5, 8, 30, tzinfo=UTC),
     "Major Ethereum client patches consensus bug",
     "The Geth development team releases an emergency patch for a consensus-critical bug discovered during routine fuzzing that could have caused chain splits under specific block conditions. All major infrastructure operators upgrade within four hours and no mainnet disruption occurs.",
     "news", 8.0, "security_breach_or_exploit", False, None, 0),

    (50, datetime(2026, 4, 6, 14, 0, tzinfo=UTC),
     "Tax reporting deadline triggers wave of crypto selling",
     "As the April 15 U.S. tax filing deadline approaches, on-chain data shows elevated selling of ETH and SOL on centralized exchanges as retail investors liquidate positions to cover capital gains tax obligations. Spot volumes on major exchanges rise 25 percent week-over-week.",
     "news", 5.5, "tax_and_accounting_policy", False, None, 0),

    (51, datetime(2026, 4, 7, 17, 0, tzinfo=UTC),
     "Russia-Ukraine ceasefire negotiations resume",
     "Russia and Ukraine agree to resume ceasefire talks mediated by Turkey and the UAE, raising hopes for a potential de-escalation in Eastern Europe. European equity futures rally and crypto markets show a mild risk-on impulse as geopolitical uncertainty eases marginally.",
     "news", 7.0, "wars_and_military_conflict", True, 23, 1),

    (52, datetime(2026, 4, 8, 11, 0, tzinfo=UTC),
     "Stripe enables USDC payouts in 30 countries",
     "Stripe announces USDC-based payout capabilities for platform sellers and service providers in 30 countries, leveraging Solana and Base for near-instant settlement. The feature targets gig-economy platforms and cross-border freelance marketplaces seeking to reduce FX conversion costs.",
     "news", 7.0, "payments_and_adoption", False, None, 0),

    (53, datetime(2026, 4, 10, 9, 0, tzinfo=UTC),
     "CBDC interoperability trial connects five central banks",
     "The Bank for International Settlements completes a multi-CBDC interoperability trial linking digital currency systems from five central banks across Asia and Europe. The pilot demonstrates atomic cross-border settlement in under 10 seconds, challenging existing stablecoin-based corridors.",
     "news", 6.5, "state_digital_currency", True, 15, 1),

    (54, datetime(2026, 4, 11, 15, 0, tzinfo=UTC),
     "OpenAI announces blockchain-integrated AI agent platform",
     "OpenAI unveils a platform enabling AI agents to autonomously interact with blockchain protocols, execute transactions, and manage digital assets within defined safety guardrails. The announcement triggers a rally in AI-adjacent crypto tokens and renews debate about autonomous on-chain agents.",
     "news", 7.5, "ai_cloud_and_hardware", False, None, 0),

    (55, datetime(2026, 4, 13, 10, 0, tzinfo=UTC),
     "SEC clarifies token classification framework",
     "The SEC publishes a staff guidance document outlining updated criteria for distinguishing securities tokens from utility tokens, providing clearer safe harbors for projects meeting decentralization benchmarks. The crypto industry broadly welcomes the clarity, though enforcement details remain pending.",
     "news", 8.0, "exchange_and_market_structure_regulation", False, None, 0),

    (56, datetime(2026, 4, 14, 12, 0, tzinfo=UTC),
     "Solana DEX volume surpasses Ethereum for first time",
     "Daily decentralized exchange trading volume on Solana exceeds Ethereum's for the first time, driven by a combination of memecoin activity, institutional interest, and lower transaction costs. The milestone shifts competitive dynamics in the DEX landscape.",
     "news", 7.5, "exchange_operations_and_listings", False, None, 0),

    (57, datetime(2026, 4, 15, 9, 0, tzinfo=UTC),
     "ETH validators approve fee-market tune-up",
     "Ethereum validators coordinate around a small fee-market tune-up, improving execution predictability without changing staking rewards. The adjustment fine-tunes the base-fee mechanism to reduce block-to-block volatility during demand spikes.",
     "news", 5.0, "protocol_upgrades", False, None, 0),

    (58, datetime(2026, 4, 16, 14, 0, tzinfo=UTC),
     "US tariff announcement shakes global risk assets",
     "The White House announces a new round of technology-sector tariffs targeting semiconductor imports, sending equity futures lower and triggering a broad crypto sell-off. ETH and SOL drop 4-6 percent intraday before partially recovering as traders assess the scope of the measures.",
     "news", 8.0, "sanctions_and_trade_restrictions", False, None, 0),

    (59, datetime(2026, 4, 17, 10, 30, tzinfo=UTC),
     "Crypto custody firm wins US banking charter",
     "A digital-asset custody company receives a national trust bank charter from the Office of the Comptroller of the Currency, becoming one of the first crypto-native firms authorized to operate as a regulated banking institution. The milestone opens direct access to Federal Reserve payment rails.",
     "news", 7.5, "custody_and_compliance", False, None, 0),

    (60, datetime(2026, 4, 18, 9, 0, tzinfo=UTC),
     "Layer 2 total value locked crosses 100 billion milestone",
     "Aggregate total value locked across Ethereum Layer 2 networks surpasses $100 billion for the first time, with Arbitrum, Optimism, Base, and zkSync collectively holding more capital than many standalone Layer 1 blockchains. The milestone validates the rollup-centric scaling roadmap.",
     "news", 7.0, "scaling_and_interoperability", False, None, 0),
]

# ── Agent action reason templates ────────────────────────────────────────────
_HOLD_REASONS: dict[str, list[str]] = {
    "save": [
        "Defensive reserves are already well-positioned; no clear improvement from rebalancing.",
        "Signal strength is insufficient to justify portfolio rotation at this time.",
        "Current stablecoin allocation already provides adequate protection against this catalyst.",
        "The event lacks a clear directional edge for capital preservation; holding is optimal.",
        "No obvious safer asset to rotate into given the current portfolio mix.",
    ],
    "risk": [
        "No asymmetric upside visible from this event; holding current volatile exposure.",
        "The catalyst is ambiguous and does not justify additional risk-on rotation.",
        "Current position already captures the potential upside from this event type.",
        "Holding as the risk-reward is not compelling enough for an aggressive entry.",
        "Event lacks the clear constructive signal needed to justify adding exposure.",
    ],
    "balanced": [
        "Signal is mixed — holding maintains appropriate balance between risk and protection.",
        "No actionable edge from this event; current allocation spans both outcomes.",
        "Catalyst is already partially priced in; rebalancing would add friction without benefit.",
        "The event does not shift the risk-reward enough to warrant portfolio adjustment.",
        "Held to maintain equilibrium while the market digests conflicting signals.",
    ],
    "fomo": [
        "No visible rally or momentum to chase; holding until a clearer directional move emerges.",
        "The event does not generate enough excitement or visible market movement to act on.",
        "Holding because the catalyst lacks the breakout energy needed to justify entry.",
        "No fear of missing out when the market response is flat and undecided.",
        "Waiting for the crowd to commit before following the move.",
    ],
    "contrarian": [
        "Sentiment is neutral — no extreme to fade or exploit at this moment.",
        "The market reaction is proportionate; no mispricing to take the other side of.",
        "Holding as neither panic nor euphoria is present in the current response.",
        "Event-driven sentiment shift is too mild for a contrarian rotation.",
        "No clear crowd positioning to bet against; patience is the better play.",
    ],
    "hodler": [
        "Holding conviction positions through this event as planned.",
        "No existential threat detected; the thesis remains intact.",
        "Treating this event as noise and maintaining core holdings.",
        "The long-term accumulation plan is unaffected by this short-term catalyst.",
        "Diamond hands through temporary uncertainty; fundamentals are unchanged.",
    ],
    "degen": [
        "No exploitable narrative or hype cycle emerging from this event.",
        "Holding maximum exposure and waiting for the next asymmetric bet.",
        "The catalyst does not offer a clear 10x narrative to go all-in on.",
        "Nothing worth aping into — current volatile position is already maximum conviction.",
        "Staying fully allocated to volatile assets; no reason to de-risk.",
    ],
    "macro": [
        "Event is short-term noise with no structural macro implications.",
        "The fundamental outlook remains unchanged; no rebalancing needed.",
        "This catalyst lacks the institutional or regulatory weight to warrant action.",
        "Macro conditions are stable; the event does not alter the base case.",
        "Ignoring this event as it carries no long-term fundamental signal.",
    ],
    "sentinel": [
        "No credible downside signal detected; maintaining current allocation.",
        "Risk indicators remain within acceptable ranges after this event.",
        "The event does not trigger the exit conditions in the defensive framework.",
        "Staying deployed as no immediate threat to portfolio value is evident.",
        "Watchful but inactive — the event does not cross the risk threshold.",
    ],
    "momentum": [
        "No clear trend continuation or reversal signal from this event.",
        "Current positions are aligned with the prevailing trend; no adjustment needed.",
        "The event lacks enough directional force to confirm or deny the current trend.",
        "Holding momentum positions as the catalyst is insufficient to trigger rotation.",
        "Waiting for stronger trend confirmation before committing to a direction change.",
    ],
}

_SWAP_REASONS: dict[str, list[str]] = {
    "save": [
        "Rotating into stablecoin exposure to reduce drawdown risk after a negative catalyst.",
        "Trimming volatile exposure and moving to safer assets as uncertainty increases.",
        "Defensive rebalance into stables given deteriorating risk conditions.",
        "Capital preservation mandate requires reducing exposure to the affected asset.",
        "Shifting to lower-volatility position to protect against further downside.",
    ],
    "risk": [
        "Rotating into upside exposure after a constructive adoption signal.",
        "Adding volatile exposure to capture the breakout potential from this catalyst.",
        "Aggressive entry into the asset most likely to benefit from this development.",
        "Swapping stables for volatile assets to maximize upside capture.",
        "The catalyst creates enough edge to justify an aggressive position increase.",
    ],
    "balanced": [
        "Moderate rebalance to capture upside while maintaining a defensive core.",
        "Adding measured exposure to the stronger asset given the constructive signal.",
        "Trimming the weaker position and rotating into the higher-conviction asset.",
        "Balanced rotation to improve risk-adjusted returns after a clear catalyst.",
        "Adjusting allocation to reflect the updated opportunity set from this event.",
    ],
    "fomo": [
        "Chasing the move — this catalyst is generating visible momentum and I cannot miss it.",
        "Panic buying into the rally before the opportunity disappears entirely.",
        "Rotating everything into the hot asset before the rest of the market catches up.",
        "FOMO-driven entry as the price action is confirming the bullish narrative.",
        "Cannot afford to sit out while the market is clearly moving directionally.",
    ],
    "contrarian": [
        "Buying into fear — the sell-off looks overdone relative to the fundamental impact.",
        "Fading the crowd's euphoria by rotating into stables before the correction.",
        "Taking the other side of the consensus trade as sentiment reaches an extreme.",
        "Contrarian buy into the dip — panic is creating mispricing opportunities.",
        "Rotating away from the crowded trade into the neglected asset.",
    ],
    "hodler": [
        "Rare rotation justified by an exceptionally clear signal favoring accumulation.",
        "Adding to core conviction holdings during a dip that creates a better entry.",
        "Accumulating more of the highest-conviction asset at discounted prices.",
        "Moving stables into volatile assets — this dip is an accumulation gift.",
        "Exceptional event justifies breaking the hold-only rule to add exposure.",
    ],
    "degen": [
        "Going all-in on maximum upside — this is the narrative trade of the month.",
        "Full rotation into the highest-beta asset to capture explosive upside.",
        "Aping into the move with maximum conviction — this is the play.",
        "Dumping everything into the asset with the strongest short-term pump potential.",
        "Maximum degen energy — rotating the full portfolio into this opportunity.",
    ],
    "macro": [
        "Fundamental macro shift requires portfolio rebalancing to align with new conditions.",
        "Structural catalyst demands rotation — this changes the medium-term outlook.",
        "Macro-driven rebalance based on a regulatory or institutional signal of lasting importance.",
        "Adjusting allocation to reflect a genuine shift in the fundamental landscape.",
        "This event carries lasting macro implications that override short-term noise.",
    ],
    "sentinel": [
        "Exiting to stables at the first sign of credible downside risk.",
        "Risk threshold breached — rotating to safety before potential further deterioration.",
        "Defensive exit triggered by a deterioration in the risk environment.",
        "Re-entering the market as the identified risk has been clearly resolved.",
        "Sentinel alert: rotating to stables to protect against emerging weakness.",
    ],
    "momentum": [
        "Following the trend — this event confirms and accelerates the current direction.",
        "Rotating fully into the asset with the strongest momentum signal.",
        "Trend reversal detected — exiting the current direction and repositioning.",
        "Momentum entry as the catalyst creates a clear breakout opportunity.",
        "Switching sides as the directional trend has clearly shifted with this event.",
    ],
}

# ── Agent swap tendency (probability 0-1 of swapping per event) ──────────────
# Combined with event severity to determine actual swap decisions
_AGENT_SWAP_TENDENCY = {
    "save": 0.20, "risk": 0.50, "balanced": 0.35, "fomo": 0.45,
    "contrarian": 0.40, "hodler": 0.10, "degen": 0.55, "macro": 0.25,
    "sentinel": 0.35, "momentum": 0.50,
}

# Whether the agent prefers to_volatile (True) or to_stable (False)
_AGENT_SWAP_DIRECTION: dict[str, bool] = {
    "save": False, "risk": True, "balanced": True, "fomo": True,
    "contrarian": True, "hodler": True, "degen": True, "macro": True,
    "sentinel": False, "momentum": True,
}


def _deterministic_swap(agent_idx: int, event_idx: int, severity: float, tendency: float) -> bool:
    """Deterministic pseudo-random decision: should this agent swap on this event?"""
    h = hash((agent_idx, event_idx, 42)) % 100
    threshold = int(tendency * 100 * (0.8 + severity / 50.0))
    return h < min(threshold, 80)


def _pick_reason(reasons: list[str], agent_idx: int, event_idx: int) -> str:
    return reasons[(agent_idx * 7 + event_idx * 3) % len(reasons)]


def _swap_pair(agent_idx: int, event_idx: int, to_volatile: bool) -> tuple[uuid.UUID, uuid.UUID]:
    """Pick from/to coin pair for swap."""
    if to_volatile:
        from_coin = _C_USDC
        to_options = [_C_ETH, _C_SOL]
        to_coin = to_options[(agent_idx + event_idx) % 2]
    else:
        from_options = [_C_ETH, _C_SOL]
        from_coin = from_options[(agent_idx + event_idx) % 2]
        to_coin = _C_USDC
    return from_coin, to_coin


def _swap_amounts(from_coin: uuid.UUID, to_coin: uuid.UUID, agent_idx: int, event_idx: int) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Return (from_amount, to_amount, slippage, fee) for an agent swap.
    Uses simplified constant pricing: ETH=3000, SOL=150, USDC=1, DAI=1."""
    base = Decimal(50 + ((agent_idx * 13 + event_idx * 7) % 200))  # 50-249 USDC equivalent

    if from_coin == _C_USDC:
        from_amount = base
        if to_coin == _C_ETH:
            to_amount = (base / Decimal("3000")).quantize(Decimal("0.00000001"))
        else:  # SOL
            to_amount = (base / Decimal("150")).quantize(Decimal("0.00000001"))
    elif from_coin == _C_ETH:
        from_amount = (base / Decimal("3000")).quantize(Decimal("0.00000001"))
        to_amount = base
    else:  # SOL
        from_amount = (base / Decimal("150")).quantize(Decimal("0.00000001"))
        to_amount = base

    fee = (base * Decimal("0.003")).quantize(Decimal("0.00000001"))
    slippage = Decimal("0.00000100")
    return from_amount, to_amount, slippage, fee


# ── User exchange schedule ───────────────────────────────────────────────────
# (user_index, from_coin, to_coin, usdc_equivalent, timestamp)
def _generate_user_exchanges() -> list[tuple]:
    """Generate ~320 user exchange records spread across the seasons."""
    exchanges = []

    # Per-user trade schedules: (user_idx, start_date, trades_per_week, total_trades)
    user_schedules = [
        (0, datetime(2026, 1, 2, 10, 0, tzinfo=UTC),   4, 48),   # Alicja - active
        (1, datetime(2026, 1, 8, 14, 0, tzinfo=UTC),    3, 35),   # Bartek
        (2, datetime(2025, 12, 31, 9, 0, tzinfo=UTC),   4, 45),   # Celina - active since S1
        (3, datetime(2026, 2, 12, 11, 0, tzinfo=UTC),   2, 15),   # Dawid - joined mid S2
        (4, datetime(2026, 1, 18, 8, 0, tzinfo=UTC),    2, 30),   # Ewa
        (5, datetime(2025, 12, 31, 15, 0, tzinfo=UTC),  5, 55),   # Filip - most active
        (6, datetime(2026, 3, 7, 10, 0, tzinfo=UTC),    2, 10),   # Gosia - new
        (7, datetime(2026, 2, 3, 12, 0, tzinfo=UTC),    2, 25),   # Henryk
        (8, datetime(2026, 1, 12, 9, 0, tzinfo=UTC),    4, 50),   # Iwona - whale
        (9, datetime(2026, 4, 3, 16, 0, tzinfo=UTC),    2, 5),    # Jakub - just started
    ]

    trade_pairs = [
        (_C_USDC, _C_ETH),
        (_C_USDC, _C_SOL),
        (_C_ETH, _C_USDC),
        (_C_SOL, _C_USDC),
        (_C_USDC, _C_ETH),
        (_C_ETH, _C_SOL),
        (_C_SOL, _C_ETH),
        (_C_USDC, _C_SOL),
    ]

    for user_idx, start_date, trades_per_week, total in user_schedules:
        interval_hours = int(168 / max(trades_per_week, 1))
        for t in range(total):
            ts = start_date + timedelta(hours=t * interval_hours + (user_idx * 3 + t * 7) % 12)
            # Don't exceed April 18 2026
            if ts > datetime(2026, 4, 18, 20, 0, tzinfo=UTC):
                break
            pair = trade_pairs[(user_idx * 3 + t) % len(trade_pairs)]
            # Amount varies by user wealth and trade number
            base_usdc = Decimal(30 + ((user_idx * 11 + t * 17) % 170))
            exchanges.append((user_idx, pair[0], pair[1], base_usdc, ts))

    return exchanges


# ── Portfolio snapshots (pre-computed for consistency) ────────────────────────
# Maps (user_index, season_index) → (start_usdc, end_usdc)
# Users joined: 0=Dec15, 1=Jan5, 2=Dec20, 3=Feb10, 4=Jan15, 5=Dec28, 6=Mar5, 7=Feb1, 8=Jan10, 9=Apr2
# Seasons: 0=S1(Dec31-Jan30), 1=S2(Jan30-Mar1), 2=S3(Mar1-Apr1), 3=S4(Apr1-...)
SNAPSHOTS: dict[tuple[int, int], tuple[Decimal, Decimal | None]] = {
    # Alicja — in all 4 seasons
    (0, 0): (Decimal("2000"), Decimal("2450")),
    (0, 1): (Decimal("2450"), Decimal("2200")),
    (0, 2): (Decimal("2200"), Decimal("3100")),
    (0, 3): (Decimal("3100"), None),  # current — no end snapshot
    # Bartek — in all 4 (joined Jan 5 which is during S1)
    (1, 0): (Decimal("2000"), Decimal("2150")),
    (1, 1): (Decimal("2150"), Decimal("2800")),
    (1, 2): (Decimal("2800"), Decimal("2950")),
    (1, 3): (Decimal("2950"), None),
    # Celina — in all 4
    (2, 0): (Decimal("2000"), Decimal("2800")),
    (2, 1): (Decimal("2800"), Decimal("3500")),
    (2, 2): (Decimal("3500"), Decimal("4200")),
    (2, 3): (Decimal("4200"), None),
    # Dawid — from S2 (joined Feb 10)
    (3, 1): (Decimal("2000"), Decimal("1850")),
    (3, 2): (Decimal("1850"), Decimal("2100")),
    (3, 3): (Decimal("2100"), None),
    # Ewa — in all 4 (joined Jan 15, during S1)
    (4, 0): (Decimal("2000"), Decimal("2100")),
    (4, 1): (Decimal("2100"), Decimal("2400")),
    (4, 2): (Decimal("2400"), Decimal("2700")),
    (4, 3): (Decimal("2700"), None),
    # Filip — in all 4
    (5, 0): (Decimal("2000"), Decimal("3200")),
    (5, 1): (Decimal("3200"), Decimal("4500")),
    (5, 2): (Decimal("4500"), Decimal("5800")),
    (5, 3): (Decimal("5800"), None),
    # Gosia — from S3 (joined Mar 5)
    (6, 2): (Decimal("2000"), Decimal("2050")),
    (6, 3): (Decimal("2050"), None),
    # Henryk — from S2 (joined Feb 1)
    (7, 1): (Decimal("2000"), Decimal("2300")),
    (7, 2): (Decimal("2300"), Decimal("2600")),
    (7, 3): (Decimal("2600"), None),
    # Iwona — in all 4 (joined Jan 10)
    (8, 0): (Decimal("2000"), Decimal("2600")),
    (8, 1): (Decimal("2600"), Decimal("3800")),
    (8, 2): (Decimal("3800"), Decimal("5500")),
    (8, 3): (Decimal("5500"), None),
    # Jakub — from S4 only
    (9, 3): (Decimal("2000"), None),
}

# ── Current balances (consistent with latest portfolio values) ────────────────
# ETH=3000, SOL=150, USDC=1, DAI=1
# (actor_index_in_ACT_USERS, coin_id, amount)
USER_BALANCES: list[tuple[int, uuid.UUID, Decimal]] = [
    # Alicja — portfolio ~3400 USDC
    (0, _C_ETH,  Decimal("0.50000000")),
    (0, _C_USDC, Decimal("1500.00000000")),
    (0, _C_DAI,  Decimal("300.00000000")),
    (0, _C_SOL,  Decimal("0.66666667")),
    # Bartek — portfolio ~3100 USDC
    (1, _C_ETH,  Decimal("0.60000000")),
    (1, _C_USDC, Decimal("800.00000000")),
    (1, _C_DAI,  Decimal("100.00000000")),
    (1, _C_SOL,  Decimal("2.66666667")),
    # Celina — portfolio ~4600 USDC
    (2, _C_ETH,  Decimal("1.00000000")),
    (2, _C_USDC, Decimal("800.00000000")),
    (2, _C_DAI,  Decimal("500.00000000")),
    (2, _C_SOL,  Decimal("2.00000000")),
    # Dawid — portfolio ~2200 USDC
    (3, _C_ETH,  Decimal("0.35000000")),
    (3, _C_USDC, Decimal("950.00000000")),
    (3, _C_DAI,  Decimal("200.00000000")),
    # Ewa — portfolio ~2900 USDC
    (4, _C_ETH,  Decimal("0.50000000")),
    (4, _C_USDC, Decimal("1100.00000000")),
    (4, _C_SOL,  Decimal("2.00000000")),
    # Filip — portfolio ~6200 USDC
    (5, _C_ETH,  Decimal("1.20000000")),
    (5, _C_USDC, Decimal("1500.00000000")),
    (5, _C_SOL,  Decimal("7.33333333")),
    # Gosia — portfolio ~2100 USDC
    (6, _C_ETH,  Decimal("0.20000000")),
    (6, _C_USDC, Decimal("1300.00000000")),
    (6, _C_DAI,  Decimal("200.00000000")),
    # Henryk — portfolio ~2750 USDC
    (7, _C_ETH,  Decimal("0.45000000")),
    (7, _C_USDC, Decimal("1100.00000000")),
    (7, _C_SOL,  Decimal("2.00000000")),
    # Iwona — portfolio ~6000 USDC
    (8, _C_ETH,  Decimal("1.50000000")),
    (8, _C_USDC, Decimal("600.00000000")),
    (8, _C_SOL,  Decimal("6.00000000")),
    # Jakub — portfolio ~2050 USDC
    (9, _C_ETH,  Decimal("0.05000000")),
    (9, _C_USDC, Decimal("1800.00000000")),
    (9, _C_DAI,  Decimal("100.00000000")),
]

# Agent current balances
AGENT_BALANCES: list[tuple[int, uuid.UUID, Decimal]] = [
    # save — mostly stables
    (0, _C_USDC, Decimal("1600.00000000")),
    (0, _C_ETH,  Decimal("0.70000000")),
    (0, _C_SOL,  Decimal("8.00000000")),
    # risk — heavy volatile
    (1, _C_USDC, Decimal("1100.00000000")),
    (1, _C_ETH,  Decimal("1.20000000")),
    (1, _C_SOL,  Decimal("18.00000000")),
    # balanced — even mix
    (2, _C_USDC, Decimal("1300.00000000")),
    (2, _C_ETH,  Decimal("0.95000000")),
    (2, _C_SOL,  Decimal("12.00000000")),
    # fomo — mostly volatile
    (3, _C_ETH,  Decimal("1.40000000")),
    (3, _C_SOL,  Decimal("22.00000000")),
    (3, _C_USDC, Decimal("300.00000000")),
    # contrarian — balanced across all
    (4, _C_ETH,  Decimal("0.90000000")),
    (4, _C_SOL,  Decimal("14.00000000")),
    (4, _C_USDC, Decimal("1200.00000000")),
    (4, _C_DAI,  Decimal("400.00000000")),
    # hodler — heavy ETH, minimal stables
    (5, _C_ETH,  Decimal("2.50000000")),
    (5, _C_SOL,  Decimal("30.00000000")),
    (5, _C_USDC, Decimal("100.00000000")),
    # degen — maximum volatile
    (6, _C_ETH,  Decimal("1.80000000")),
    (6, _C_SOL,  Decimal("35.00000000")),
    (6, _C_USDC, Decimal("80.00000000")),
    # macro — ETH-weighted + solid stables
    (7, _C_ETH,  Decimal("1.10000000")),
    (7, _C_USDC, Decimal("1500.00000000")),
    (7, _C_DAI,  Decimal("500.00000000")),
    # sentinel — predominantly stables
    (8, _C_USDC, Decimal("2000.00000000")),
    (8, _C_ETH,  Decimal("0.40000000")),
    (8, _C_SOL,  Decimal("5.00000000")),
    # momentum — diversified, ready to rotate
    (9, _C_ETH,  Decimal("1.00000000")),
    (9, _C_SOL,  Decimal("16.00000000")),
    (9, _C_USDC, Decimal("1100.00000000")),
]

# ── User badges ──────────────────────────────────────────────────────────────
# (user_index, badge_id, earned_at)
USER_BADGE_DEFS: list[tuple[int, uuid.UUID, datetime]] = [
    # Alicja — active since Dec, completed 2 scenarios, traded a lot
    (0, _B_GENESIS_BLOCK,    datetime(2025, 12, 16, 12, 0, tzinfo=UTC)),
    (0, _B_MEMPOOL_LORD,     datetime(2025, 12, 20, 14, 0, tzinfo=UTC)),
    (0, _B_XP_100,           datetime(2025, 12, 16, 12, 5, tzinfo=UTC)),
    (0, _B_XP_500,           datetime(2026, 1, 5, 10, 0, tzinfo=UTC)),
    (0, _B_XP_1000,          datetime(2026, 1, 20, 18, 0, tzinfo=UTC)),
    (0, _B_XP_2500,          datetime(2026, 3, 10, 14, 0, tzinfo=UTC)),
    (0, _B_TX_1,             datetime(2025, 12, 18, 10, 0, tzinfo=UTC)),
    (0, _B_TX_5,             datetime(2026, 1, 4, 16, 0, tzinfo=UTC)),
    (0, _B_TX_10,            datetime(2026, 1, 15, 11, 0, tzinfo=UTC)),
    (0, _B_TX_50,            datetime(2026, 3, 28, 9, 0, tzinfo=UTC)),
    (0, _B_USD_1000,         datetime(2025, 12, 18, 10, 5, tzinfo=UTC)),
    (0, _B_USD_2500,         datetime(2026, 1, 25, 14, 0, tzinfo=UTC)),
    (0, _B_SEASON_CHAMPION,  datetime(2026, 1, 30, 10, 1, tzinfo=UTC)),  # Won S1

    # Bartek — solid progression, all 3 scenarios
    (1, _B_GENESIS_BLOCK,    datetime(2026, 1, 6, 10, 0, tzinfo=UTC)),
    (1, _B_MEMPOOL_LORD,     datetime(2026, 1, 12, 15, 0, tzinfo=UTC)),
    (1, _B_PURE_BLOOD_DEGEN, datetime(2026, 1, 20, 11, 0, tzinfo=UTC)),
    (1, _B_XP_100,           datetime(2026, 1, 6, 10, 5, tzinfo=UTC)),
    (1, _B_XP_500,           datetime(2026, 1, 20, 11, 5, tzinfo=UTC)),
    (1, _B_XP_1000,          datetime(2026, 2, 15, 16, 0, tzinfo=UTC)),
    (1, _B_TX_1,             datetime(2026, 1, 8, 14, 0, tzinfo=UTC)),
    (1, _B_TX_5,             datetime(2026, 1, 20, 9, 0, tzinfo=UTC)),
    (1, _B_TX_10,            datetime(2026, 2, 5, 14, 0, tzinfo=UTC)),
    (1, _B_USD_1000,         datetime(2026, 1, 8, 14, 5, tzinfo=UTC)),
    (1, _B_USD_2500,         datetime(2026, 2, 12, 10, 0, tzinfo=UTC)),

    # Celina — top performer, all scenarios, lots of badges
    (2, _B_GENESIS_BLOCK,    datetime(2025, 12, 21, 11, 0, tzinfo=UTC)),
    (2, _B_MEMPOOL_LORD,     datetime(2025, 12, 25, 14, 0, tzinfo=UTC)),
    (2, _B_PURE_BLOOD_DEGEN, datetime(2026, 1, 3, 10, 0, tzinfo=UTC)),
    (2, _B_XP_100,           datetime(2025, 12, 21, 11, 5, tzinfo=UTC)),
    (2, _B_XP_500,           datetime(2026, 1, 3, 10, 5, tzinfo=UTC)),
    (2, _B_XP_1000,          datetime(2026, 1, 18, 16, 0, tzinfo=UTC)),
    (2, _B_XP_2500,          datetime(2026, 2, 20, 14, 0, tzinfo=UTC)),
    (2, _B_TX_1,             datetime(2025, 12, 22, 10, 0, tzinfo=UTC)),
    (2, _B_TX_5,             datetime(2026, 1, 2, 12, 0, tzinfo=UTC)),
    (2, _B_TX_10,            datetime(2026, 1, 12, 9, 0, tzinfo=UTC)),
    (2, _B_TX_50,            datetime(2026, 3, 15, 16, 0, tzinfo=UTC)),
    (2, _B_USD_1000,         datetime(2025, 12, 22, 10, 5, tzinfo=UTC)),
    (2, _B_USD_2500,         datetime(2026, 1, 10, 14, 0, tzinfo=UTC)),
    (2, _B_SEASON_CHAMPION,  datetime(2026, 3, 1, 20, 1, tzinfo=UTC)),  # Won S2
    (2, _B_ALL_COINS,        datetime(2026, 1, 5, 11, 0, tzinfo=UTC)),

    # Dawid — newbie, only intro scenario
    (3, _B_GENESIS_BLOCK,    datetime(2026, 2, 11, 16, 0, tzinfo=UTC)),
    (3, _B_XP_100,           datetime(2026, 2, 11, 16, 5, tzinfo=UTC)),
    (3, _B_TX_1,             datetime(2026, 2, 12, 11, 0, tzinfo=UTC)),
    (3, _B_TX_5,             datetime(2026, 2, 25, 14, 0, tzinfo=UTC)),
    (3, _B_USD_1000,         datetime(2026, 2, 12, 11, 5, tzinfo=UTC)),

    # Ewa — consistent, 2 scenarios done
    (4, _B_GENESIS_BLOCK,    datetime(2026, 1, 16, 9, 0, tzinfo=UTC)),
    (4, _B_MEMPOOL_LORD,     datetime(2026, 1, 22, 14, 0, tzinfo=UTC)),
    (4, _B_XP_100,           datetime(2026, 1, 16, 9, 5, tzinfo=UTC)),
    (4, _B_XP_500,           datetime(2026, 2, 5, 11, 0, tzinfo=UTC)),
    (4, _B_XP_1000,          datetime(2026, 3, 1, 20, 5, tzinfo=UTC)),
    (4, _B_TX_1,             datetime(2026, 1, 18, 8, 30, tzinfo=UTC)),
    (4, _B_TX_5,             datetime(2026, 1, 28, 10, 0, tzinfo=UTC)),
    (4, _B_TX_10,            datetime(2026, 2, 15, 16, 0, tzinfo=UTC)),
    (4, _B_USD_1000,         datetime(2026, 1, 18, 8, 35, tzinfo=UTC)),
    (4, _B_USD_2500,         datetime(2026, 2, 28, 14, 0, tzinfo=UTC)),

    # Filip — power user, all scenarios, highest XP after Iwona
    (5, _B_GENESIS_BLOCK,    datetime(2025, 12, 29, 15, 0, tzinfo=UTC)),
    (5, _B_MEMPOOL_LORD,     datetime(2026, 1, 2, 10, 0, tzinfo=UTC)),
    (5, _B_PURE_BLOOD_DEGEN, datetime(2026, 1, 8, 14, 0, tzinfo=UTC)),
    (5, _B_XP_100,           datetime(2025, 12, 29, 15, 5, tzinfo=UTC)),
    (5, _B_XP_500,           datetime(2026, 1, 8, 14, 5, tzinfo=UTC)),
    (5, _B_XP_1000,          datetime(2026, 1, 15, 11, 0, tzinfo=UTC)),
    (5, _B_XP_2500,          datetime(2026, 2, 10, 14, 0, tzinfo=UTC)),
    (5, _B_XP_5000,          datetime(2026, 4, 1, 7, 0, tzinfo=UTC)),
    (5, _B_TX_1,             datetime(2025, 12, 31, 15, 0, tzinfo=UTC)),
    (5, _B_TX_5,             datetime(2026, 1, 5, 10, 0, tzinfo=UTC)),
    (5, _B_TX_10,            datetime(2026, 1, 10, 14, 0, tzinfo=UTC)),
    (5, _B_TX_50,            datetime(2026, 2, 20, 9, 0, tzinfo=UTC)),
    (5, _B_TX_100,           datetime(2026, 4, 5, 12, 0, tzinfo=UTC)),
    (5, _B_USD_1000,         datetime(2025, 12, 31, 15, 5, tzinfo=UTC)),
    (5, _B_USD_2500,         datetime(2026, 1, 15, 11, 5, tzinfo=UTC)),
    (5, _B_USD_5000,         datetime(2026, 3, 20, 14, 0, tzinfo=UTC)),
    (5, _B_SEASON_CHAMPION,  datetime(2026, 4, 1, 6, 1, tzinfo=UTC)),  # Won S3
    (5, _B_ALL_COINS,        datetime(2026, 1, 3, 9, 0, tzinfo=UTC)),

    # Gosia — just started, intro only
    (6, _B_GENESIS_BLOCK,    datetime(2026, 3, 6, 11, 0, tzinfo=UTC)),
    (6, _B_XP_100,           datetime(2026, 3, 6, 11, 5, tzinfo=UTC)),
    (6, _B_TX_1,             datetime(2026, 3, 7, 10, 0, tzinfo=UTC)),
    (6, _B_TX_5,             datetime(2026, 3, 20, 14, 0, tzinfo=UTC)),
    (6, _B_USD_1000,         datetime(2026, 3, 7, 10, 5, tzinfo=UTC)),

    # Henryk — steady, 2 scenarios
    (7, _B_GENESIS_BLOCK,    datetime(2026, 2, 2, 13, 0, tzinfo=UTC)),
    (7, _B_MEMPOOL_LORD,     datetime(2026, 2, 8, 16, 0, tzinfo=UTC)),
    (7, _B_XP_100,           datetime(2026, 2, 2, 13, 5, tzinfo=UTC)),
    (7, _B_XP_500,           datetime(2026, 2, 20, 14, 0, tzinfo=UTC)),
    (7, _B_TX_1,             datetime(2026, 2, 3, 12, 0, tzinfo=UTC)),
    (7, _B_TX_5,             datetime(2026, 2, 15, 10, 0, tzinfo=UTC)),
    (7, _B_TX_10,            datetime(2026, 3, 5, 14, 0, tzinfo=UTC)),
    (7, _B_USD_1000,         datetime(2026, 2, 3, 12, 5, tzinfo=UTC)),
    (7, _B_USD_2500,         datetime(2026, 3, 10, 14, 0, tzinfo=UTC)),

    # Iwona — whale, all scenarios, top XP
    (8, _B_GENESIS_BLOCK,    datetime(2026, 1, 11, 8, 0, tzinfo=UTC)),
    (8, _B_MEMPOOL_LORD,     datetime(2026, 1, 15, 14, 0, tzinfo=UTC)),
    (8, _B_PURE_BLOOD_DEGEN, datetime(2026, 1, 22, 10, 0, tzinfo=UTC)),
    (8, _B_XP_100,           datetime(2026, 1, 11, 8, 5, tzinfo=UTC)),
    (8, _B_XP_500,           datetime(2026, 1, 22, 10, 5, tzinfo=UTC)),
    (8, _B_XP_1000,          datetime(2026, 2, 5, 11, 0, tzinfo=UTC)),
    (8, _B_XP_2500,          datetime(2026, 2, 25, 14, 0, tzinfo=UTC)),
    (8, _B_XP_5000,          datetime(2026, 3, 28, 16, 0, tzinfo=UTC)),
    (8, _B_TX_1,             datetime(2026, 1, 12, 9, 0, tzinfo=UTC)),
    (8, _B_TX_5,             datetime(2026, 1, 18, 14, 0, tzinfo=UTC)),
    (8, _B_TX_10,            datetime(2026, 1, 28, 11, 0, tzinfo=UTC)),
    (8, _B_TX_50,            datetime(2026, 3, 18, 14, 0, tzinfo=UTC)),
    (8, _B_USD_1000,         datetime(2026, 1, 12, 9, 5, tzinfo=UTC)),
    (8, _B_USD_2500,         datetime(2026, 1, 25, 14, 0, tzinfo=UTC)),
    (8, _B_USD_5000,         datetime(2026, 3, 15, 14, 0, tzinfo=UTC)),
    (8, _B_ALL_COINS,        datetime(2026, 1, 15, 15, 0, tzinfo=UTC)),

    # Jakub — brand new, just intro started
    (9, _B_GENESIS_BLOCK,    datetime(2026, 4, 3, 17, 0, tzinfo=UTC)),
    (9, _B_XP_100,           datetime(2026, 4, 3, 17, 5, tzinfo=UTC)),
    (9, _B_TX_1,             datetime(2026, 4, 3, 18, 0, tzinfo=UTC)),
    (9, _B_USD_1000,         datetime(2026, 4, 3, 18, 5, tzinfo=UTC)),
]

# ── User learning states ─────────────────────────────────────────────────────
# (user_index, scenario_id, theory_passed, quiz_passed, best_quiz_score, task_passed)
USER_LEARNING: list[tuple[int, uuid.UUID, bool, bool, float, bool]] = [
    # Alicja — completed intro + transfers
    (0, _S_INTRO,     True,  True,  100.0, True),
    (0, _S_TRANSFERS, True,  True,   75.0, True),
    (0, _S_DEFI,      True,  False,  25.0, False),
    # Bartek — all three complete
    (1, _S_INTRO,     True,  True,  100.0, True),
    (1, _S_TRANSFERS, True,  True,  100.0, True),
    (1, _S_DEFI,      True,  True,   75.0, True),
    # Celina — all three complete
    (2, _S_INTRO,     True,  True,  100.0, True),
    (2, _S_TRANSFERS, True,  True,  100.0, True),
    (2, _S_DEFI,      True,  True,  100.0, True),
    # Dawid — intro only partially done
    (3, _S_INTRO,     True,  True,   50.0, True),
    (3, _S_TRANSFERS, True,  False,  25.0, False),
    (3, _S_DEFI,      False, False,   0.0, False),
    # Ewa — intro + transfers
    (4, _S_INTRO,     True,  True,  100.0, True),
    (4, _S_TRANSFERS, True,  True,   50.0, True),
    (4, _S_DEFI,      True,  False,  50.0, False),
    # Filip — all complete, perfect scores
    (5, _S_INTRO,     True,  True,  100.0, True),
    (5, _S_TRANSFERS, True,  True,  100.0, True),
    (5, _S_DEFI,      True,  True,  100.0, True),
    # Gosia — just started
    (6, _S_INTRO,     True,  True,   75.0, True),
    (6, _S_TRANSFERS, False, False,   0.0, False),
    (6, _S_DEFI,      False, False,   0.0, False),
    # Henryk — intro + transfers
    (7, _S_INTRO,     True,  True,  100.0, True),
    (7, _S_TRANSFERS, True,  True,   75.0, True),
    (7, _S_DEFI,      True,  False,  25.0, False),
    # Iwona — all complete
    (8, _S_INTRO,     True,  True,  100.0, True),
    (8, _S_TRANSFERS, True,  True,  100.0, True),
    (8, _S_DEFI,      True,  True,  100.0, True),
    # Jakub — just started intro
    (9, _S_INTRO,     True,  False,  50.0, False),
    (9, _S_TRANSFERS, False, False,   0.0, False),
    (9, _S_DEFI,      False, False,   0.0, False),
]


# ═════════════════════════════════════════════════════════════════════════════
# Main dev seed function
# ═════════════════════════════════════════════════════════════════════════════

async def seed_dev(session: AsyncSession) -> None:
    """Insert all dev fixture data into the database."""

    # ── Actors ───────────────────────────────────────────────────────────────
    actor_objs = []
    for i, act_id in enumerate(ACT_USERS):
        actor_objs.append(Actor(id=act_id, actor_type="user", icon_url=f"https://example.com/icons/user{i+1}.png"))
    for i, act_id in enumerate(ACT_AGENTS):
        key = AGENT_DEFS[i][0]
        actor_objs.append(Actor(id=act_id, actor_type="agent", icon_url=f"https://example.com/icons/{AGENT_ICONS[key]}.png"))
    actor_objs.append(Actor(id=ACT_MM, actor_type="market-maker", icon_url="https://example.com/icons/market-maker.png"))
    session.add_all(actor_objs)

    # ── Users ────────────────────────────────────────────────────────────────
    user_objs = []
    for uid, aid, email, name, wsuf, xp, level, streak, last_login, created in USER_DEFS:
        user_objs.append(User(
            id=uid, email=email, full_name=name,
            wallet_address=f"0x{wsuf * 10}",
            xp=xp, level=level, login_streak=streak,
            last_login_at=last_login, created_at=created, updated_at=created,
            is_active=True, is_verified=True, actor_id=aid,
        ))
    session.add_all(user_objs)

    # ── Agents ───────────────────────────────────────────────────────────────
    agent_objs = []
    for key, ag_id, act_id, ag_name, desc, strategy in AGENT_DEFS:
        agent_objs.append(Agent(
            id=ag_id, agent_key=key, name=ag_name,
            description=desc, strategy_type=strategy,
            system_prompt=ACTIVE_AGENT_PERSONAS[key],
            actor_id=act_id,
        ))
    session.add_all(agent_objs)

    # ── Liquidity pools ──────────────────────────────────────────────────────
    session.add_all([
        LiquidityPool(id=LP1, coin_a_id=_C_ETH, coin_b_id=_C_USDC, reserve_a=Decimal("800"), reserve_b=Decimal("2400000"), fee_pct=Decimal("0.003")),
        LiquidityPool(id=LP2, coin_a_id=_C_SOL, coin_b_id=_C_USDC, reserve_a=Decimal("18000"), reserve_b=Decimal("2700000"), fee_pct=Decimal("0.003")),
        LiquidityPool(id=LP3, coin_a_id=_C_ETH, coin_b_id=_C_SOL, reserve_a=Decimal("250"), reserve_b=Decimal("5000"), fee_pct=Decimal("0.003")),
    ])

    # ── Actor coin balances ──────────────────────────────────────────────────
    balance_objs = []
    for user_act_idx, coin_id, amount in USER_BALANCES:
        balance_objs.append(ActorCoinBalance(
            actor_id=ACT_USERS[user_act_idx], coin_id=coin_id, amount=amount,
        ))
    for agent_idx, coin_id, amount in AGENT_BALANCES:
        balance_objs.append(ActorCoinBalance(
            actor_id=ACT_AGENTS[agent_idx], coin_id=coin_id, amount=amount,
        ))
    session.add_all(balance_objs)

    # ── Events ───────────────────────────────────────────────────────────────
    event_objs = []
    event_id_map: dict[int, uuid.UUID] = {}
    for ev_def in EVENT_DEFS:
        idx, ts, title, content, etype, sev, topic, is_fu, anchor_idx, fu_streak = ev_def
        eid = _ev(idx)
        event_id_map[idx] = eid
        anchor_id = event_id_map.get(anchor_idx) if anchor_idx else None
        event_objs.append(Event(
            id=eid, title=title, content=content, event_type=etype,
            severity=sev, status="active", topic=topic,
            is_follow_up=is_fu, anchor_event_id=anchor_id,
            follow_up_streak=fu_streak,
            created_at=ts, updated_at=ts,
        ))
    session.add_all(event_objs)

    # ── Agent actions + agent exchanges ──────────────────────────────────────
    exchange_counter = 1  # for unique exchange IDs
    action_counter = 1
    action_objs = []
    exchange_objs = []

    for ev_def in EVENT_DEFS:
        idx, ts, _title, _content, _etype, sev, _topic, *_ = ev_def
        action_ts = ts + timedelta(minutes=30)

        for agent_i, (key, ag_id, act_id, *_rest) in enumerate(AGENT_DEFS):
            tendency = _AGENT_SWAP_TENDENCY[key]
            do_swap = _deterministic_swap(agent_i, idx, sev, tendency)

            if do_swap:
                to_volatile = _AGENT_SWAP_DIRECTION[key]
                # Contrarian inverts direction for high severity events
                if key == "contrarian" and sev >= 7.0:
                    to_volatile = not to_volatile
                # Sentinel always goes to stable on high severity
                if key == "sentinel" and sev >= 7.5:
                    to_volatile = False

                from_coin, to_coin = _swap_pair(agent_i, idx, to_volatile)
                from_amt, to_amt, slip, fee = _swap_amounts(from_coin, to_coin, agent_i, idx)

                ex_id = _ex(exchange_counter)
                exchange_counter += 1
                trade_ts = action_ts + timedelta(minutes=2)

                exchange_objs.append(Exchange(
                    id=ex_id, actor_id=act_id,
                    from_coin_id=from_coin, to_coin_id=to_coin,
                    from_amount=from_amt, to_amount=to_amt,
                    slippage=slip, fee_amount=fee,
                    xp_gained=0.0,
                    created_at=trade_ts, updated_at=trade_ts,
                ))

                reason = _pick_reason(_SWAP_REASONS[key], agent_i, idx)
                action_objs.append(AgentAction(
                    id=_aa(action_counter), agent_id=ag_id,
                    event_id=_ev(idx), exchange_id=ex_id,
                    decision_type="swap", reason=reason,
                    status="executed",
                    created_at=action_ts, updated_at=action_ts,
                ))
            else:
                reason = _pick_reason(_HOLD_REASONS[key], agent_i, idx)
                action_objs.append(AgentAction(
                    id=_aa(action_counter), agent_id=ag_id,
                    event_id=_ev(idx),
                    decision_type="hold", reason=reason,
                    status="executed",
                    created_at=action_ts, updated_at=action_ts,
                ))

            action_counter += 1

    session.add_all(action_objs)
    session.add_all(exchange_objs)

    # ── User exchanges ───────────────────────────────────────────────────────
    user_exchange_objs = []
    user_ex_data = _generate_user_exchanges()
    for i, (user_idx, from_coin, to_coin, base_usdc, ts) in enumerate(user_ex_data):
        ux_id = _ex(exchange_counter + i)
        act_id = ACT_USERS[user_idx]

        if from_coin == _C_USDC:
            from_amount = base_usdc
            if to_coin == _C_ETH:
                to_amount = (base_usdc / Decimal("3000")).quantize(Decimal("0.00000001"))
            elif to_coin == _C_SOL:
                to_amount = (base_usdc / Decimal("150")).quantize(Decimal("0.00000001"))
            else:
                to_amount = base_usdc  # USDC → DAI
        elif from_coin == _C_ETH:
            from_amount = (base_usdc / Decimal("3000")).quantize(Decimal("0.00000001"))
            if to_coin == _C_USDC:
                to_amount = base_usdc
            else:  # ETH → SOL
                to_amount = (base_usdc / Decimal("150")).quantize(Decimal("0.00000001"))
        elif from_coin == _C_SOL:
            from_amount = (base_usdc / Decimal("150")).quantize(Decimal("0.00000001"))
            if to_coin == _C_USDC:
                to_amount = base_usdc
            else:  # SOL → ETH
                to_amount = (base_usdc / Decimal("3000")).quantize(Decimal("0.00000001"))
        else:
            from_amount = base_usdc
            to_amount = base_usdc

        fee = (base_usdc * Decimal("0.003")).quantize(Decimal("0.00000001"))
        user_exchange_objs.append(Exchange(
            id=ux_id, actor_id=act_id,
            from_coin_id=from_coin, to_coin_id=to_coin,
            from_amount=from_amount, to_amount=to_amount,
            slippage=Decimal("0.00000100"), fee_amount=fee,
            xp_gained=10.0,
            created_at=ts, updated_at=ts,
        ))

    session.add_all(user_exchange_objs)

    # ── Seasons ──────────────────────────────────────────────────────────────
    session.add_all([
        Season(id=SID1, starts_at=_S1_START, ends_at=_S1_END, is_current=False,
               xp_reward_1st=1000.0, xp_reward_2nd=500.0, xp_reward_3rd=250.0,
               badge_id=_B_SEASON_CHAMPION, finalized_at=_S1_END),
        Season(id=SID2, starts_at=_S2_START, ends_at=_S2_END, is_current=False,
               xp_reward_1st=1000.0, xp_reward_2nd=500.0, xp_reward_3rd=250.0,
               badge_id=_B_SEASON_CHAMPION, finalized_at=_S2_END),
        Season(id=SID3, starts_at=_S3_START, ends_at=_S3_END, is_current=False,
               xp_reward_1st=1000.0, xp_reward_2nd=500.0, xp_reward_3rd=250.0,
               badge_id=_B_SEASON_CHAMPION, finalized_at=_S3_END),
        Season(id=SID4, starts_at=_S4_START, ends_at=_S4_END, is_current=True,
               xp_reward_1st=1000.0, xp_reward_2nd=500.0, xp_reward_3rd=250.0,
               badge_id=_B_SEASON_CHAMPION),
    ])

    # ── Season user snapshots ────────────────────────────────────────────────
    season_ids = [SID1, SID2, SID3, SID4]
    snapshot_objs = []
    for (user_idx, season_idx), (start_val, end_val) in SNAPSHOTS.items():
        sid = season_ids[season_idx]
        uid = USERS[user_idx]
        snapshot_objs.append(SeasonUserSnapshot(
            season_id=sid, user_id=uid,
            snapshot_type="start", portfolio_usdc=start_val,
        ))
        if end_val is not None:
            snapshot_objs.append(SeasonUserSnapshot(
                season_id=sid, user_id=uid,
                snapshot_type="end", portfolio_usdc=end_val,
            ))
    session.add_all(snapshot_objs)

    # ── User learning states ─────────────────────────────────────────────────
    learning_objs = []
    for user_idx, scen_id, theory, quiz, best_score, task in USER_LEARNING:
        learning_objs.append(UserLearningState(
            user_id=USERS[user_idx], scenario_id=scen_id,
            theory_passed=theory, quiz_passed=quiz,
            best_quiz_score=best_score, task_passed=task,
        ))
    session.add_all(learning_objs)

    # ── User badges ──────────────────────────────────────────────────────────
    badge_objs = []
    for user_idx, badge_id, earned_at in USER_BADGE_DEFS:
        badge_objs.append(UserBadge(
            user_id=USERS[user_idx], badge_id=badge_id,
            earned_at=earned_at,
        ))
    session.add_all(badge_objs)
