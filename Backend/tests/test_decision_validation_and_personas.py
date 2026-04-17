import unittest
from decimal import Decimal

from app.schemas.agent_loop import HoldDecision, SwapDecision
from app.services.agent_decision_validation import validate_agent_decision_for_context
from app.services.agent_personas import get_persona_snapshot, resolve_agent_persona


class DecisionValidationTests(unittest.TestCase):
    def test_hold_decision_is_valid(self) -> None:
        result = validate_agent_decision_for_context(
            HoldDecision(decision_type="hold", reason="No strong edge."),
            balances=[{"symbol": "ETH", "amount": "1"}],
            available_pairs=[{"from_symbol": "ETH", "to_symbol": "USDC"}],
        )

        self.assertTrue(result.is_valid)
        self.assertIsNone(result.error_detail)

    def test_swap_decision_accepts_multi_hop_route(self) -> None:
        result = validate_agent_decision_for_context(
            SwapDecision(
                decision_type="swap",
                from_symbol="USDC",
                to_symbol="ETH",
                amount=Decimal("50"),
                reason="Use the routed market path.",
            ),
            balances=[{"symbol": "USDC", "amount": "100"}],
            available_pairs=[
                {"from_symbol": "USDC", "to_symbol": "DAI"},
                {"from_symbol": "DAI", "to_symbol": "ETH"},
            ],
        )

        self.assertTrue(result.is_valid)
        self.assertEqual(["USDC", "DAI", "ETH"], result.route_symbols)

    def test_swap_decision_rejects_insufficient_balance(self) -> None:
        result = validate_agent_decision_for_context(
            SwapDecision(
                decision_type="swap",
                from_symbol="USDC",
                to_symbol="ETH",
                amount=Decimal("250"),
                reason="Buy the dip.",
            ),
            balances=[{"symbol": "USDC", "amount": "100"}],
            available_pairs=[{"from_symbol": "USDC", "to_symbol": "ETH"}],
        )

        self.assertFalse(result.is_valid)
        self.assertEqual("Insufficient balance for requested swap amount.", result.error_detail)

    def test_swap_decision_rejects_unknown_symbol(self) -> None:
        result = validate_agent_decision_for_context(
            SwapDecision(
                decision_type="swap",
                from_symbol="BTC",
                to_symbol="ETH",
                amount=Decimal("0.1"),
                reason="Rotate defensively.",
            ),
            balances=[{"symbol": "ETH", "amount": "1"}],
            available_pairs=[{"from_symbol": "ETH", "to_symbol": "USDC"}],
        )

        self.assertFalse(result.is_valid)
        self.assertEqual("Unknown coin symbol in swap decision.", result.error_detail)


class PersonaResolutionTests(unittest.TestCase):
    def test_active_persona_overrides_fallback(self) -> None:
        persona = resolve_agent_persona(
            agent_key="risk",
            fallback_persona="Fallback prompt.",
        )

        self.assertEqual(get_persona_snapshot()["risk"], persona)
        self.assertNotEqual("Fallback prompt.", persona)

    def test_unknown_agent_uses_fallback(self) -> None:
        persona = resolve_agent_persona(
            agent_key="custom",
            fallback_persona="Use the custom strategy.",
        )

        self.assertEqual("Use the custom strategy.", persona)


if __name__ == "__main__":
    unittest.main()
