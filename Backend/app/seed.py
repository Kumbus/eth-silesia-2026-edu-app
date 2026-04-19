import logging
import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models import (
    Badge,
    Coin,
    QuizAnswer,
    QuizQuestion,
    Scenario,
    TaskSlide,
    TheorySlide,
)
from app.seed_dev import seed_dev as _seed_dev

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
