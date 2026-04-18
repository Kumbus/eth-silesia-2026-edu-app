from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from app.services.event_continuity import EVENT_CONTINUITY_WINDOW_SIZE, EventContinuityRecord

EVENT_TOPIC_TARGET_RECENT_WINDOW_PENALTY = 0.35

TARGETABLE_EVENT_TOPICS = (
    "security_breach_or_exploit",
    "wars_and_military_conflict",
    "monetary_policy_and_rates",
    "protocol_upgrades",
    "elections_and_domestic_politics",
    "etf_and_public_markets",
    "ai_cloud_and_hardware",
    "stablecoin_regulation",
    "banking_and_credit_stress",
    "scaling_and_interoperability",
    "sanctions_and_trade_restrictions",
    "exchange_operations_and_listings",
    "inflation_and_growth",
    "wallets_and_identity",
    "custody_and_compliance",
    "payments_and_adoption",
    "exchange_and_market_structure_regulation",
    "tax_and_accounting_policy",
    "state_digital_currency",
    "disasters_and_infrastructure_shocks",
)

EVENT_TOPIC_DESCRIPTIONS: dict[str, str] = {
    "security_breach_or_exploit": (
        "hacks, exploits, key compromise, exchange incidents, or critical operational failures"
    ),
    "wars_and_military_conflict": (
        "war, military escalation, ceasefire breakdowns, shipping disruption, or battlefield shocks"
    ),
    "monetary_policy_and_rates": (
        "central-bank decisions, rate changes, liquidity guidance, or official policy signals"
    ),
    "protocol_upgrades": (
        "Layer 1 or protocol upgrades, validator changes, forks, consensus updates, "
        "or mainnet rollouts"
    ),
    "elections_and_domestic_politics": (
        "elections, coalition shifts, executive orders, legislative fights, "
        "or domestic political turnover"
    ),
    "etf_and_public_markets": (
        "ETF approvals, public-market access, fund structures, or broker distribution"
    ),
    "ai_cloud_and_hardware": (
        "AI platforms, cloud providers, chips, hardware supply shocks, "
        "or big-tech infrastructure moves"
    ),
    "stablecoin_regulation": (
        "stablecoin reserve rules, licensing, collateral mandates, or issuer oversight"
    ),
    "banking_and_credit_stress": (
        "bank failures, funding stress, credit events, treasury-market dysfunction, "
        "or payment-rail strain"
    ),
    "scaling_and_interoperability": (
        "bridges, Layer 2s, interoperability, sequencers, rollups, or cross-chain messaging"
    ),
    "sanctions_and_trade_restrictions": (
        "sanctions, tariffs, export controls, embargoes, cross-border restrictions, "
        "or seizure policy"
    ),
    "exchange_operations_and_listings": (
        "major listings, delistings, venue launches, market-maker changes, or exchange integrations"
    ),
    "inflation_and_growth": (
        "inflation data, employment, GDP, recession risk, or growth shocks that spill into crypto"
    ),
    "wallets_and_identity": (
        "wallet releases, identity systems, signing changes, account abstraction, "
        "or key-management tooling"
    ),
    "custody_and_compliance": (
        "custody standards, audits, segregation rules, reporting, or compliance controls"
    ),
    "payments_and_adoption": (
        "merchant adoption, remittance rails, fintech integration, or enterprise payment deployment"
    ),
    "exchange_and_market_structure_regulation": (
        "exchange licensing, venue restrictions, market-structure rules, "
        "or governance-token regulation"
    ),
    "tax_and_accounting_policy": (
        "tax treatment, accounting rules, disclosures, or treasury-reporting standards "
        "for digital assets"
    ),
    "state_digital_currency": (
        "CBDCs, sovereign digital-currency pilots, or state payment-network changes"
    ),
    "disasters_and_infrastructure_shocks": (
        "earthquakes, floods, fires, extreme weather, power-grid failures, undersea cable outages, "
        "logistics shocks, or physical infrastructure disruptions affecting crypto infrastructure, "
        "mining, custody, payments, or hardware supply"
    ),
}

EVENT_TOPIC_BASE_PRIORS: dict[str, float] = {
    "security_breach_or_exploit": 1.10,
    "wars_and_military_conflict": 1.10,
    "monetary_policy_and_rates": 1.20,
    "protocol_upgrades": 1.05,
    "elections_and_domestic_politics": 1.00,
    "etf_and_public_markets": 0.90,
    "ai_cloud_and_hardware": 1.05,
    "stablecoin_regulation": 0.95,
    "banking_and_credit_stress": 0.95,
    "scaling_and_interoperability": 1.15,
    "sanctions_and_trade_restrictions": 1.05,
    "exchange_operations_and_listings": 0.95,
    "inflation_and_growth": 1.00,
    "wallets_and_identity": 0.90,
    "custody_and_compliance": 0.80,
    "payments_and_adoption": 0.85,
    "exchange_and_market_structure_regulation": 0.85,
    "tax_and_accounting_policy": 0.60,
    "state_digital_currency": 0.55,
    "disasters_and_infrastructure_shocks": 1.05,
}


def build_topic_target_payload(topic: str) -> dict[str, str]:
    if topic not in TARGETABLE_EVENT_TOPICS:
        raise ValueError(f"Unsupported event topic target: {topic}")

    return {
        "bucket": topic,
        "description": EVENT_TOPIC_DESCRIPTIONS[topic],
    }


def select_event_topic_target(
    recent_events: Sequence[EventContinuityRecord],
    *,
    rng: Any,
) -> dict[str, str]:
    standalone_topics = [
        record.topic
        for record in recent_events
        if not record.is_follow_up and record.topic in TARGETABLE_EVENT_TOPICS
    ]
    topic_counts = {topic: standalone_topics.count(topic) for topic in TARGETABLE_EVENT_TOPICS}
    recent_topic_window = standalone_topics[-EVENT_CONTINUITY_WINDOW_SIZE:]
    weighted_topics = [
        (
            topic,
            _weight_event_topic_target(
                topic=topic,
                topic_counts=topic_counts,
                recent_topic_window=recent_topic_window,
                standalone_topics=standalone_topics,
            ),
        )
        for topic in TARGETABLE_EVENT_TOPICS
    ]
    return build_topic_target_payload(
        _sample_weighted_topic_target(weighted_topics=weighted_topics, rng=rng)
    )


def _weight_event_topic_target(
    *,
    topic: str,
    topic_counts: dict[str, int],
    recent_topic_window: list[str],
    standalone_topics: list[str],
) -> float:
    distance = len(standalone_topics) + 1
    for offset, seen_topic in enumerate(reversed(standalone_topics), start=1):
        if seen_topic == topic:
            distance = offset
            break

    count_penalty = 1.0 / (1.0 + topic_counts.get(topic, 0))
    recent_penalty = (
        EVENT_TOPIC_TARGET_RECENT_WINDOW_PENALTY
        if topic in recent_topic_window
        else 1.0
    )
    distance_bonus = 1.0 + (distance / max(1, len(standalone_topics) + 1))
    return EVENT_TOPIC_BASE_PRIORS[topic] * count_penalty * recent_penalty * distance_bonus


def _sample_weighted_topic_target(
    *,
    weighted_topics: list[tuple[str, float]],
    rng: Any,
) -> str:
    total_weight = sum(weight for _, weight in weighted_topics)
    threshold = float(rng.random()) * total_weight
    cumulative = 0.0

    for topic, weight in weighted_topics:
        cumulative += weight
        if threshold <= cumulative:
            return topic

    return weighted_topics[-1][0]
