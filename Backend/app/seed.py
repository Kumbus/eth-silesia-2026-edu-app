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
        Badge(id=_B_GENESIS_BLOCK, badge_key="genesis-block", name="Genesis Block", content="You created your first wallet and learned the foundation of self-custody. Your Web3 journey has officially started.", xp=0.0, icon_url="/badges/-e-scenario1.png"),
        Badge(id=_B_MEMPOOL_LORD, badge_key="mempool-lord", name="Mempool Operator", content="You understand wallet addresses, transfers, and network fees. You can now move assets with more confidence and fewer costly mistakes.", xp=0.0, icon_url="/badges/-e-scenario2.png"),
        Badge(id=_B_PURE_BLOOD_DEGEN, badge_key="pure-blood-degen", name="DeFi Strategist", content="You have worked with swaps, liquidity pools, and smart-contract execution. You are ready to navigate DeFi with sharper instincts.", xp=0.0, icon_url="/badges/-e-scenario3.png"),

        # XP Milestones
        Badge(id=_B_XP_100, badge_key="xp100", name="Seed Phrase Rookie", content="You have the basics down: wallets, keys, and the first rules of staying safe on-chain.", xp=0.0, icon_url="/badges/-e-xp100.png"),
        Badge(id=_B_XP_500, badge_key="xp500", name="Crypto Apprentice", content="Proof of Work, Proof of Stake, wallets, and fees are starting to click. The network is no longer a black box.", xp=0.0, icon_url="/badges/-e-xp500.png"),
        Badge(id=_B_XP_1000, badge_key="xp1000", name="Cypherpunk", content="Your understanding of cryptography, ownership, and open financial networks is becoming seriously useful.", xp=0.0, icon_url="/badges/-e-xp1000.png"),
        Badge(id=_B_XP_2500, badge_key="xp2500", name="Validator Mindset", content="You understand the logic of consensus and verification. You are starting to think like the network.", xp=0.0, icon_url="/badges/-e-xp2500.png"),
        Badge(id=_B_XP_5000, badge_key="xp5000", name="Protocol Scholar", content="Blockchain is no longer just a buzzword to you. You can explain how the pieces fit together and why they matter.", xp=0.0, icon_url="/badges/-e-xp5000.png"),
        Badge(id=_B_XP_10000, badge_key="xp10000", name="Satoshi-Level Student", content="You reached the top tier of learning. With this knowledge, you can read the market, the protocol, and the risks with clarity.", xp=0.0, icon_url="/badges/-e-xp10000.png"),

        # USD Balance Milestones
        Badge(id=_B_USD_0, badge_key="usd0", name="REKT", content="Your portfolio hit zero. It hurts, but every serious trader learns that risk management matters before the market teaches it twice.", xp=0.0, icon_url="/badges/-e-usd0.png"),
        Badge(id=_B_USD_500, badge_key="usd500", name="Shrimp", content="A modest but meaningful start. Your portfolio has its first real shape, and every good strategy begins somewhere.", xp=0.0, icon_url="/badges/-e-usd500.png"),
        Badge(id=_B_USD_1000, badge_key="usd1000", name="Crab", content="Your first thousand in portfolio value. The foundation is growing one decision at a time.", xp=0.0, icon_url="/badges/-e-usd1000.png"),
        Badge(id=_B_USD_2500, badge_key="usd2500", name="Octopus", content="You are spreading exposure across the market and learning how different assets behave together.", xp=0.0, icon_url="/badges/-e-usd2500.png"),
        Badge(id=_B_USD_5000, badge_key="usd5000", name="Fish", content="You are swimming with a more serious portfolio now. Your decisions are starting to carry weight.", xp=0.0, icon_url="/badges/-e-usd5000.png"),
        Badge(id=_B_USD_10000, badge_key="usd10000", name="Dolphin", content="Five figures unlocked. You are making visible waves and building a portfolio that deserves attention.", xp=0.0, icon_url="/badges/-e-usd10000.png"),
        Badge(id=_B_USD_50000, badge_key="usd50000", name="Shark", content="You have learned to move with conviction and spot opportunities before the crowd catches up.", xp=0.0, icon_url="/badges/-e-usd50000.png"),
        Badge(id=_B_USD_100000, badge_key="usd100000", name="Market Bull", content="Six figures in portfolio value. You have built momentum and survived enough volatility to earn respect.", xp=0.0, icon_url="/badges/-e-usd100000.png"),
        Badge(id=_B_USD_250000, badge_key="usd250000", name="Whale", content="Your trades are large enough to matter. You are no longer just reacting to the market; you are part of its movement.", xp=0.0, icon_url="/badges/-e-usd250000.png"),
        Badge(id=_B_USD_500000, badge_key="usd500000", name="Crypto Magnate", content="Half a million in portfolio value. Your strategy has scaled from experiment to serious capital allocation.", xp=0.0, icon_url="/badges/-e-usd500000.png"),
        Badge(id=_B_USD_1M, badge_key="usd1000000", name="Million-Dollar Wallet", content="You crossed the million mark. At this level, discipline matters more than hype, and every allocation tells a story.", xp=0.0, icon_url="/badges/-e-usd1000000.png"),

        # Transaction Milestones
        Badge(id=_B_TX_1, badge_key="tx1", name="First Hash", content="Your first transaction is confirmed and written into the ledger. You have crossed from theory into action.", xp=0.0, icon_url="/badges/-e-tx1.png"),
        Badge(id=_B_TX_5, badge_key="tx5", name="Active Wallet", content="Five successful on-chain operations. You are getting comfortable with confirmations, fees, and transaction flow.", xp=0.0, icon_url="/badges/-e-tx5.png"),
        Badge(id=_B_TX_10, badge_key="tx10", name="Gas Veteran", content="Ten transactions completed. You know that every network action has a cost, and you are learning to manage it.", xp=0.0, icon_url="/badges/-e-tx10.png"),
        Badge(id=_B_TX_50, badge_key="tx50", name="On-Chain Regular", content="Fifty transfers completed. You are becoming a steady participant in the rhythm of the network.", xp=0.0, icon_url="/badges/-e-tx50.png"),
        Badge(id=_B_TX_100, badge_key="tx100", name="Transaction Specialist", content="One hundred operations recorded. You can move between wallets, assets, and strategies with confidence.", xp=0.0, icon_url="/badges/-e-tx100.png"),
        Badge(id=_B_TX_500, badge_key="tx500", name="High Frequency Trader", content="Five hundred operations completed. Your transaction history looks like a professional trading desk.", xp=0.0, icon_url="/badges/-e-tx500.png"),

        # Special Tasks
        Badge(id=_B_ALL_COINS,       badge_key="all-coins",       name="Full Spectrum Portfolio", content="You hold every token available in the game. That is broad exposure, strong curiosity, and a portfolio ready for multiple market paths.", xp=0.0, icon_url="/badges/-e-allcoins.png"),
        Badge(id=_B_QUIZ_ZERO,       badge_key="quiz-zero",       name="Not Financial Advice", content="Zero points is not the end of the story. Review the lesson, sharpen the basics, and come back with stronger conviction.", xp=0.0, icon_url="/badges/-e-0quiz.png"),
        Badge(id=_B_SEASON_CHAMPION, badge_key="season-champion", name="Season Champion", content="You won the season. Your learning, timing, and portfolio decisions outperformed every other player.", xp=500.0, icon_url="/badges/-e-season-champion.png"),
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
        Scenario(id=_S_INTRO,     slug="intro",     title="UFO (Wallet)",                    order=1, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01"), badge_id=_B_GENESIS_BLOCK),
        Scenario(id=_S_TRANSFERS, slug="transfers", title="Mine (Transfers)",                   order=2, xp_reward=150.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.01"), badge_id=_B_MEMPOOL_LORD),
        Scenario(id=_S_DEFI,      slug="defi",      title="Market (Trading)",                     order=3, xp_reward=200.0, token_reward_coin_id=_C_ETH, token_reward_amount=Decimal("0.02"), badge_id=_B_PURE_BLOOD_DEGEN),
    ])

    # ── Theory slides ────────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        TheorySlide(id=_TS[0], scenario_id=_S_INTRO, title="What Is a Blockchain? 🌐", content="A blockchain is a shared digital ledger: a record of transactions kept by many computers at once. Because no single company controls the ledger, every participant can verify the same history, and attempts to rewrite past records are quickly rejected by the network.", order=1),
        TheorySlide(id=_TS[1], scenario_id=_S_INTRO, title="Non-Custodial Wallets 👛", content="A non-custodial wallet gives you direct control over your private keys. That control is powerful: no bank, exchange, or app support team can freeze your funds for you, but they also cannot recover them if you lose your recovery phrase.", order=2),
        TheorySlide(id=_TS[2], scenario_id=_S_INTRO, title="Your Recovery Phrase 🗝️", content="Your recovery phrase is the master backup for your wallet. Never store it as a screenshot, cloud note, or chat message. Write it down offline, keep the words in the exact order, and store the copy somewhere private and durable.", order=3),
        TheorySlide(id=_TS[3], scenario_id=_S_INTRO, title="Recovering Access ♻️", content="If your phone is lost or your wallet app is reset, the recovery phrase can restore your wallet on another device. Anyone with that phrase can do the same, so treat it like the keys to your vault.", order=4),

        # _S_TRANSFERS
        TheorySlide(id=_TS[4], scenario_id=_S_TRANSFERS, title="Reading Wallet Addresses 📬", content="A public address works like an account number for receiving assets. When sending crypto, copy and paste the address instead of typing it by hand, then compare the first and last characters with the original before you confirm.", order=1),
        TheorySlide(id=_TS[5], scenario_id=_S_TRANSFERS, title="Network Fees ⛽", content="Blockchain transfers require a network fee, often called gas. The fee pays validators for processing the transaction and depends mainly on network demand, not on how much money you are sending.", order=2),
        TheorySlide(id=_TS[6], scenario_id=_S_TRANSFERS, title="Network Compatibility 🚧", content="Different blockchains are separate systems. Sending BTC directly to an Ethereum-only address will not magically convert it, and using the wrong network can make funds unrecoverable.", order=3),
        TheorySlide(id=_TS[7], scenario_id=_S_TRANSFERS, title="Block Explorers 🔍", content="Crypto transactions are publicly verifiable. Block explorers such as Etherscan let you check transaction status, wallet activity, fees, and confirmations for any public address.", order=4),

        # _S_DEFI
        TheorySlide(id=_TS[8],  scenario_id=_S_DEFI, title="Smart Contracts 🤖", content="DeFi replaces many intermediaries with smart contracts: programs that run on a blockchain and execute rules automatically. When you trade on a DEX, you interact with code that settles the swap according to transparent conditions.", order=1),
        TheorySlide(id=_TS[9],  scenario_id=_S_DEFI, title="Understanding Stablecoins 💵", content="Stablecoins are tokens designed to track the value of another asset, usually a fiat currency such as the US dollar. Traders often use them to reduce exposure to market volatility without leaving the crypto ecosystem.", order=2),
        TheorySlide(id=_TS[10], scenario_id=_S_DEFI, title="Connecting a Wallet 🔌", content="When a DEX asks you to connect your wallet, it is asking permission to see your public address and request transaction approvals. It should never need your recovery phrase or private key.", order=3),
        TheorySlide(id=_TS[11], scenario_id=_S_DEFI, title="Swaps and Slippage 🔄", content="A swap exchanges one token for another through a liquidity pool. Because prices can move while your transaction is pending, slippage tolerance defines how much price movement you are willing to accept before the swap fails.", order=4),
    ])

    # ── Quiz questions ───────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        QuizQuestion(id=_QQ[0], scenario_id=_S_INTRO, content="What is the safest way to store your recovery phrase?", order=1),
        QuizQuestion(id=_QQ[1], scenario_id=_S_INTRO, content="What can you do if you lose access to your wallet app but still have your recovery phrase?", order=2),
        QuizQuestion(id=_QQ[2], scenario_id=_S_INTRO, content="Why is a blockchain difficult to rewrite or tamper with?", order=3),
        QuizQuestion(id=_QQ[3], scenario_id=_S_INTRO, content="What does it mean when a wallet is non-custodial?", order=4),

        # _S_TRANSFERS
        QuizQuestion(id=_QQ[4], scenario_id=_S_TRANSFERS, content="What mainly determines the gas fee for a blockchain transaction?", order=1),
        QuizQuestion(id=_QQ[5], scenario_id=_S_TRANSFERS, content="What should you check before pressing Send?", order=2),
        QuizQuestion(id=_QQ[6], scenario_id=_S_TRANSFERS, content="Can you send BTC directly to an Ethereum-only wallet address?", order=3),
        QuizQuestion(id=_QQ[7], scenario_id=_S_TRANSFERS, content="What is a block explorer such as Etherscan used for?", order=4),

        # _S_DEFI
        QuizQuestion(id=_QQ[8],  scenario_id=_S_DEFI, content="What is a smart contract in DeFi?", order=1),
        QuizQuestion(id=_QQ[9],  scenario_id=_S_DEFI, content="What is a stablecoin such as USDC?", order=2),
        QuizQuestion(id=_QQ[10], scenario_id=_S_DEFI, content="What does Connect Wallet mean on a DEX?", order=3),
        QuizQuestion(id=_QQ[11], scenario_id=_S_DEFI, content="Why can a token swap fail?", order=4),
    ])

    # ── Quiz answers ─────────────────────────────────────────────────────────
    session.add_all([
        # _QQ[0] - recovery phrase storage
        QuizAnswer(id=_QA[0],  question_id=_QQ[0], content="In a file named \"Passwords\" on your computer.", is_correct=False, order=1),
        QuizAnswer(id=_QA[1],  question_id=_QQ[0], content="In an email sent to yourself.", is_correct=False, order=2),
        QuizAnswer(id=_QA[2],  question_id=_QQ[0], content="Written offline on paper and stored in a private, secure place.", is_correct=True, order=3),
        QuizAnswer(id=_QA[3],  question_id=_QQ[0], content="As a screenshot in your phone's photo gallery.", is_correct=False, order=4),

        # _QQ[1] - wallet recovery
        QuizAnswer(id=_QA[4],  question_id=_QQ[1], content="You permanently lose access to the funds.", is_correct=False, order=1),
        QuizAnswer(id=_QA[5],  question_id=_QQ[1], content="You must ask the blockchain support team to reset your account.", is_correct=False, order=2),
        QuizAnswer(id=_QA[6],  question_id=_QQ[1], content="You can restore the wallet on another device using the recovery phrase.", is_correct=True, order=3),
        QuizAnswer(id=_QA[7],  question_id=_QQ[1], content="You must pay an unlock fee in tokens before the wallet works again.", is_correct=False, order=4),

        # _QQ[2] - blockchain security
        QuizAnswer(id=_QA[8],  question_id=_QQ[2], content="Because it is controlled by an internet police department.", is_correct=False, order=1),
        QuizAnswer(id=_QA[9],  question_id=_QQ[2], content="Because nobody can access it.", is_correct=False, order=2),
        QuizAnswer(id=_QA[10], question_id=_QQ[2], content="Because many computers verify the same ledger, making unauthorized changes easy to detect and reject.", is_correct=True, order=3),
        QuizAnswer(id=_QA[11], question_id=_QQ[2], content="Because every transaction requires a national ID number.", is_correct=False, order=4),

        # _QQ[3] - non-custodial wallets
        QuizAnswer(id=_QA[12], question_id=_QQ[3], content="You control the private keys yourself, so no custodian holds or freezes the wallet for you.", is_correct=True, order=1),
        QuizAnswer(id=_QA[13], question_id=_QQ[3], content="The wallet is free and never charges any fees.", is_correct=False, order=2),
        QuizAnswer(id=_QA[14], question_id=_QQ[3], content="The wallet must be connected to a bank account.", is_correct=False, order=3),
        QuizAnswer(id=_QA[15], question_id=_QQ[3], content="The wallet automatically invests your funds for you.", is_correct=False, order=4),

        # _QQ[4] - gas fees
        QuizAnswer(id=_QA[16], question_id=_QQ[4], content="The amount of money you are sending.", is_correct=False, order=1),
        QuizAnswer(id=_QA[17], question_id=_QQ[4], content="Current network demand and how many transactions are competing for block space.", is_correct=True, order=2),
        QuizAnswer(id=_QA[18], question_id=_QQ[4], content="The time of day in your local timezone.", is_correct=False, order=3),
        QuizAnswer(id=_QA[19], question_id=_QQ[4], content="How long ago your wallet was created.", is_correct=False, order=4),

        # _QQ[5] - sending safely
        QuizAnswer(id=_QA[20], question_id=_QQ[5], content="Restart your phone.", is_correct=False, order=1),
        QuizAnswer(id=_QA[21], question_id=_QQ[5], content="Compare the pasted recipient address with the original, especially the beginning and end.", is_correct=True, order=2),
        QuizAnswer(id=_QA[22], question_id=_QQ[5], content="Change your wallet password.", is_correct=False, order=3),
        QuizAnswer(id=_QA[23], question_id=_QQ[5], content="Call the recipient to confirm they are currently online.", is_correct=False, order=4),

        # _QQ[6] - network compatibility
        QuizAnswer(id=_QA[24], question_id=_QQ[6], content="Yes, the network will automatically convert it.", is_correct=False, order=1),
        QuizAnswer(id=_QA[25], question_id=_QQ[6], content="No. Sending assets to an incompatible network can make them unrecoverable.", is_correct=True, order=2),
        QuizAnswer(id=_QA[26], question_id=_QQ[6], content="Yes, but the gas fee will be higher.", is_correct=False, order=3),
        QuizAnswer(id=_QA[27], question_id=_QQ[6], content="Only if the amount is smaller than 1 ETH.", is_correct=False, order=4),

        # _QQ[7] - block explorers
        QuizAnswer(id=_QA[28], question_id=_QQ[7], content="Buying new tokens directly from the network.", is_correct=False, order=1),
        QuizAnswer(id=_QA[29], question_id=_QQ[7], content="Chatting with other crypto users.", is_correct=False, order=2),
        QuizAnswer(id=_QA[30], question_id=_QQ[7], content="Checking transaction status, confirmations, fees, and public address history.", is_correct=True, order=3),
        QuizAnswer(id=_QA[31], question_id=_QQ[7], content="Deleting mistaken transactions from the blockchain.", is_correct=False, order=4),

        # _QQ[8] - smart contracts
        QuizAnswer(id=_QA[32], question_id=_QQ[8], content="A paper contract signed by a notary and uploaded to a USB drive.", is_correct=False, order=1),
        QuizAnswer(id=_QA[33], question_id=_QQ[8], content="Code on a blockchain that executes agreed rules without a traditional intermediary.", is_correct=True, order=2),
        QuizAnswer(id=_QA[34], question_id=_QQ[8], content="A faster type of wallet.", is_correct=False, order=3),
        QuizAnswer(id=_QA[35], question_id=_QQ[8], content="Antivirus software that protects an exchange.", is_correct=False, order=4),

        # _QQ[9] - stablecoins
        QuizAnswer(id=_QA[36], question_id=_QQ[9], content="A token whose price is guaranteed to rise 1% every day.", is_correct=False, order=1),
        QuizAnswer(id=_QA[37], question_id=_QQ[9], content="A cryptocurrency that cannot be sold for one year.", is_correct=False, order=2),
        QuizAnswer(id=_QA[38], question_id=_QQ[9], content="A token designed to track the value of another asset, such as the US dollar.", is_correct=True, order=3),
        QuizAnswer(id=_QA[39], question_id=_QQ[9], content="An app that never crashes.", is_correct=False, order=4),

        # _QQ[10] - connecting a wallet
        QuizAnswer(id=_QA[40], question_id=_QQ[10], content="Sending all your funds to the website.", is_correct=False, order=1),
        QuizAnswer(id=_QA[41], question_id=_QQ[10], content="Giving your private key or recovery phrase to the website.", is_correct=False, order=2),
        QuizAnswer(id=_QA[42], question_id=_QQ[10], content="Allowing the app to see your public address and request transaction approvals.", is_correct=True, order=3),
        QuizAnswer(id=_QA[43], question_id=_QQ[10], content="Creating an account with an email address and password.", is_correct=False, order=4),

        # _QQ[11] - failed swaps
        QuizAnswer(id=_QA[44], question_id=_QQ[11], content="Because your Wi-Fi briefly disconnected after the trade was submitted.", is_correct=False, order=1),
        QuizAnswer(id=_QA[45], question_id=_QQ[11], content="Because the price moved beyond the slippage tolerance you accepted.", is_correct=True, order=2),
        QuizAnswer(id=_QA[46], question_id=_QQ[11], content="Because the DEX closes for holiday breaks.", is_correct=False, order=3),
        QuizAnswer(id=_QA[47], question_id=_QQ[11], content="Because swaps are not allowed after 10:00 PM.", is_correct=False, order=4),
    ])

    # ── Task slides ──────────────────────────────────────────────────────────
    session.add_all([
        # _S_INTRO
        TaskSlide(id=_TSK[0], scenario_id=_S_INTRO, title="Create Your Wallet 👛 (1/3)", 
                  content="Your first mission is to create a wallet. This is where ownership starts: the wallet will hold your assets and prove which transactions are yours.", 
                  order=1),
        TaskSlide(id=_TSK[1], scenario_id=_S_INTRO, title="Create Your Wallet 👛 (2/3)", 
                  content="Open the Wallet app and create a new wallet. You will receive a recovery phrase. Write every word down in the exact order shown and keep it somewhere private.", 
                  order=2),
        TaskSlide(id=_TSK[2], scenario_id=_S_INTRO, title="Create Your Wallet 👛 (3/3)", 
                  content="After the phrase is hidden, you will be asked to enter it again. This check confirms that your backup is accurate before the wallet becomes active.", 
                  order=3),
        
        # _S_TRANSFERS
        TaskSlide(id=_TSK[3], scenario_id=_S_TRANSFERS, title="Send ETH 📬 (1/3)", 
                  content="Your wallet is funded with test ETH. Now you will send a small transaction and learn how address checks protect real funds.", 
                  order=1),
        TaskSlide(id=_TSK[4], scenario_id=_S_TRANSFERS, title="Send ETH 📬 (2/3)", 
                  content="Copy the recipient address carefully. Before sending, compare the pasted address with the original so you know it was not mistyped or changed.", 
                  order=2),
        TaskSlide(id=_TSK[5], scenario_id=_S_TRANSFERS, title="Send ETH 📬 (3/3)", 
                  content="Open Send in your wallet, paste the address, review the details, and confirm the ETH transfer.", 
                  order=3),
        
        # _S_DEFI
        TaskSlide(id=_TSK[6], scenario_id=_S_DEFI, title="Make a Swap 🔄 (1/3)", 
                  content="Time to enter the DEX. A decentralized exchange lets you trade directly through liquidity pools instead of placing an order with a broker.", 
                  order=1),
        TaskSlide(id=_TSK[7], scenario_id=_S_DEFI, title="Make a Swap 🔄 (2/3)", 
                  content="Your task is to swap some ETH into another available token. Watch how the quote changes and remember that market prices can move while a transaction is pending.", 
                  order=2),
        TaskSlide(id=_TSK[8], scenario_id=_S_DEFI, title="Make a Swap 🔄 (3/3)", 
                  content="Open EthDEX, choose the token pair, enter an amount, review the expected output, and confirm the swap.", 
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
