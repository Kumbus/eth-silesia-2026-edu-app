import unittest
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from app.services.agent_loop_prompts import render_agent_decision_messages, render_event_messages
from app.services.agent_prompt_context import (
    build_agent_prompt_context,
    build_available_pairs_from_pools,
)
from app.services.prompt_service import PromptService


@dataclass
class Coin:
    symbol: str
    name: str


@dataclass
class Balance:
    coin: Coin
    amount: Decimal


@dataclass
class Event:
    title: str
    content: str


@dataclass
class Action:
    id: uuid.UUID
    decision_type: str
    status: str
    reason: str
    exchange_id: uuid.UUID | None
    created_at: datetime


@dataclass
class Pool:
    id: uuid.UUID
    coin_a: Coin
    coin_b: Coin
    reserve_a: Decimal
    reserve_b: Decimal
    fee_pct: Decimal


@dataclass
class Trade:
    id: uuid.UUID
    actor_id: uuid.UUID
    from_coin: Coin
    to_coin: Coin
    from_amount: Decimal
    to_amount: Decimal
    fee_amount: Decimal
    created_at: datetime


class PromptRenderingTests(unittest.TestCase):
    def _prompt_service(self) -> PromptService:
        return PromptService(Path(__file__).resolve().parents[1] / "app" / "prompts")

    def test_event_prompt_renders_continuity_sections(self) -> None:
        messages = render_event_messages(
            prompt_service=self._prompt_service(),
            continuity={
                "follow_up_selected": True,
                "anchor_event_ref": "b0000000-0000-0000-0000-000000000002",
            },
            recent_events=[
                {
                    "event_ref": "b0000000-0000-0000-0000-000000000001",
                    "title": "Security incident",
                    "content": "A wallet provider disclosed a signing vulnerability.",
                }
            ],
            anchor_event={
                "event_ref": "b0000000-0000-0000-0000-000000000002",
                "title": "Patch rollout",
                "content": "The affected wallet provider started a staged patch rollout.",
            },
        )
        rendered = "\n".join(message["content"] for message in messages)

        self.assertIn("<role>", rendered)
        self.assertIn("<continuity>", rendered)
        self.assertIn("<topic_target>\nnull\n</topic_target>", rendered)
        self.assertIn("catalyst-first", rendered)
        self.assertIn('"follow_up_selected":true', rendered)

    def test_event_prompt_renders_topic_target(self) -> None:
        messages = render_event_messages(
            prompt_service=self._prompt_service(),
            continuity={
                "follow_up_selected": False,
                "anchor_event_ref": None,
            },
            topic_target={
                "bucket": "disasters_and_infrastructure_shocks",
                "description": "power-grid failures affecting crypto mining",
            },
            recent_events=[],
            anchor_event=None,
        )
        rendered = "\n".join(message["content"] for message in messages)

        self.assertIn('"bucket":"disasters_and_infrastructure_shocks"', rendered)
        self.assertIn("power-grid failures affecting crypto mining", rendered)

    def test_agent_prompt_renders_tagged_context_sections(self) -> None:
        prompt_payload = {
            "market_event": {"title": "Event", "content": "Market context"},
            "portfolio": {"balances": [{"symbol": "ETH", "amount": "1"}], "known_symbols": ["ETH"]},
            "self_history": {"recent_actions": []},
            "trade_routes": {"available_pairs": [{"from_symbol": "ETH", "to_symbol": "USDC"}]},
            "market_activity": {"recent_trades": []},
            "market_state": {"pools": []},
        }

        messages = render_agent_decision_messages(
            prompt_service=self._prompt_service(),
            agent_persona="Stay cautious.",
            prompt_payload=prompt_payload,
        )
        rendered = "\n".join(message["content"] for message in messages)

        self.assertIn("<persona>\nStay cautious.\n</persona>", rendered)
        self.assertIn("<market_event>", rendered)
        self.assertIn("<portfolio>", rendered)
        self.assertIn("<self_history>", rendered)
        self.assertIn("<trade_routes>", rendered)
        self.assertIn("<market_activity>", rendered)
        self.assertIn("<market_state>", rendered)
        self.assertNotIn("context_json", rendered)


class AgentPromptContextTests(unittest.TestCase):
    def test_prompt_context_is_sorted_and_uses_runtime_sections(self) -> None:
        eth = Coin(symbol="ETH", name="Ethereum")
        usdc = Coin(symbol="USDC", name="USD Coin")
        dai = Coin(symbol="DAI", name="Dai")
        now = datetime(2026, 4, 16, 12, 0, tzinfo=UTC)
        pool_id = uuid.UUID("c0000000-0000-0000-0000-000000000001")
        trade_id = uuid.UUID("d0000000-0000-0000-0000-000000000001")
        action_id = uuid.UUID("e0000000-0000-0000-0000-000000000001")
        actor_id = uuid.UUID("80000000-0000-0000-0000-000000000001")

        pools = [
            Pool(
                id=pool_id,
                coin_a=eth,
                coin_b=usdc,
                reserve_a=Decimal("100"),
                reserve_b=Decimal("320000"),
                fee_pct=Decimal("0.003"),
            )
        ]
        available_pairs = build_available_pairs_from_pools(pools)
        context = build_agent_prompt_context(
            event=Event(title="Security reminder", content="Wallet teams rotate signing keys."),
            balances=[
                Balance(coin=usdc, amount=Decimal("1200")),
                Balance(coin=eth, amount=Decimal("1.5")),
            ],
            recent_actions=[
                Action(
                    id=action_id,
                    decision_type="hold",
                    status="executed",
                    reason="No clear edge.",
                    exchange_id=None,
                    created_at=now,
                )
            ],
            available_pairs=available_pairs,
            recent_trades=[
                Trade(
                    id=trade_id,
                    actor_id=actor_id,
                    from_coin=dai,
                    to_coin=eth,
                    from_amount=Decimal("63.6"),
                    to_amount=Decimal("0.02"),
                    fee_amount=Decimal("0.19"),
                    created_at=now,
                )
            ],
            pools=pools,
        )

        expected_sections = {
            "market_event",
            "portfolio",
            "self_history",
            "trade_routes",
            "market_activity",
            "market_state",
        }
        self.assertEqual(expected_sections, set(context))
        self.assertEqual(
            ["ETH", "USDC"],
            [row["symbol"] for row in context["portfolio"]["balances"]],
        )
        self.assertEqual(["ETH", "USDC"], context["portfolio"]["known_symbols"])
        self.assertEqual(
            [
                {"from_symbol": "ETH", "to_symbol": "USDC"},
                {"from_symbol": "USDC", "to_symbol": "ETH"},
            ],
            context["trade_routes"]["available_pairs"],
        )
        self.assertEqual(str(action_id), context["self_history"]["recent_actions"][0]["action_id"])
        self.assertEqual(
            str(trade_id),
            context["market_activity"]["recent_trades"][0]["exchange_id"],
        )
        self.assertEqual(str(pool_id), context["market_state"]["pools"][0]["pool_id"])


if __name__ == "__main__":
    unittest.main()
