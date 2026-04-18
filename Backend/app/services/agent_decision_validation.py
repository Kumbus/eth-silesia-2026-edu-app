from __future__ import annotations

from collections import deque
from collections.abc import Collection
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.schemas.agent_loop import HoldDecision, SwapDecision


@dataclass(frozen=True)
class AgentDecisionValidationResult:
    is_valid: bool
    error_detail: str | None
    amount: Decimal | None = None
    route_symbols: list[str] | None = None


def find_swap_route(
    *,
    from_symbol: str,
    to_symbol: str,
    available_pairs: list[dict[str, Any]],
) -> list[str] | None:
    if from_symbol == to_symbol:
        return [from_symbol]

    graph: dict[str, set[str]] = {}
    for row in available_pairs:
        graph.setdefault(str(row["from_symbol"]), set()).add(str(row["to_symbol"]))

    if from_symbol not in graph:
        return None

    queue: deque[list[str]] = deque([[from_symbol]])
    visited = {from_symbol}

    while queue:
        route = queue.popleft()
        current = route[-1]

        for neighbor in sorted(graph.get(current, set())):
            if neighbor == to_symbol:
                return [*route, neighbor]
            if neighbor in visited:
                continue
            visited.add(neighbor)
            queue.append([*route, neighbor])

    return None


def validate_agent_decision_for_context(
    decision: HoldDecision | SwapDecision,
    *,
    balances: list[dict[str, Any]],
    available_pairs: list[dict[str, Any]],
    known_symbols: Collection[str] | None = None,
) -> AgentDecisionValidationResult:
    if isinstance(decision, HoldDecision):
        return AgentDecisionValidationResult(is_valid=True, error_detail=None)

    amount = Decimal(str(decision.amount))
    if amount <= Decimal("0"):
        return AgentDecisionValidationResult(
            is_valid=False,
            error_detail="Amount must be greater than zero.",
            amount=amount,
        )

    if decision.from_symbol == decision.to_symbol:
        return AgentDecisionValidationResult(
            is_valid=False,
            error_detail="Swap requires two different coins.",
            amount=amount,
        )

    symbol_set = set(known_symbols) if known_symbols is not None else _derive_known_symbols(
        balances=balances,
        available_pairs=available_pairs,
    )
    if decision.from_symbol not in symbol_set or decision.to_symbol not in symbol_set:
        return AgentDecisionValidationResult(
            is_valid=False,
            error_detail="Unknown coin symbol in swap decision.",
            amount=amount,
        )

    route_symbols = find_swap_route(
        from_symbol=decision.from_symbol,
        to_symbol=decision.to_symbol,
        available_pairs=available_pairs,
    )
    if route_symbols is None:
        return AgentDecisionValidationResult(
            is_valid=False,
            error_detail="Requested pair or routed path is not available.",
            amount=amount,
        )

    balance_by_symbol = {
        str(row["symbol"]): Decimal(str(row["amount"]))
        for row in balances
        if row.get("symbol")
    }
    if balance_by_symbol.get(decision.from_symbol, Decimal("0")) < amount:
        return AgentDecisionValidationResult(
            is_valid=False,
            error_detail="Insufficient balance for requested swap amount.",
            amount=amount,
            route_symbols=route_symbols,
        )

    return AgentDecisionValidationResult(
        is_valid=True,
        error_detail=None,
        amount=amount,
        route_symbols=route_symbols,
    )


def _derive_known_symbols(
    *,
    balances: list[dict[str, Any]],
    available_pairs: list[dict[str, Any]],
) -> set[str]:
    symbols = {
        str(row["symbol"])
        for row in balances
        if row.get("symbol")
    }
    symbols.update(
        str(row["from_symbol"])
        for row in available_pairs
        if row.get("from_symbol")
    )
    symbols.update(
        str(row["to_symbol"])
        for row in available_pairs
        if row.get("to_symbol")
    )
    return symbols
