from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any


def format_decimal(value: Any) -> str:
    rendered = format(Decimal(str(value)), "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.isoformat()


def build_available_pairs_from_pools(pools: list[Any]) -> list[dict[str, str]]:
    pairs: list[dict[str, str]] = []
    for pool in pools:
        pairs.append(
            {
                "from_symbol": pool.coin_a.symbol,
                "to_symbol": pool.coin_b.symbol,
            }
        )
        pairs.append(
            {
                "from_symbol": pool.coin_b.symbol,
                "to_symbol": pool.coin_a.symbol,
            }
        )

    return sorted(
        pairs,
        key=lambda row: (row["from_symbol"], row["to_symbol"]),
    )


def build_agent_prompt_context(
    *,
    event: Any,
    balances: list[Any],
    recent_actions: list[Any],
    available_pairs: list[dict[str, str]],
    recent_trades: list[Any],
    pools: list[Any],
) -> dict[str, Any]:
    portfolio_balances = _serialize_balances(balances)
    known_symbols = _collect_known_symbols(
        balances=portfolio_balances,
        available_pairs=available_pairs,
    )

    return {
        "market_event": {
            "title": event.title,
            "content": event.content,
        },
        "portfolio": {
            "balances": portfolio_balances,
            "known_symbols": known_symbols,
        },
        "self_history": {
            "recent_actions": _serialize_recent_actions(recent_actions),
        },
        "trade_routes": {
            "available_pairs": available_pairs,
        },
        "market_activity": {
            "recent_trades": _serialize_recent_trades(recent_trades),
        },
        "market_state": {
            "pools": _serialize_pools(pools),
        },
    }


def _serialize_balances(balances: list[Any]) -> list[dict[str, str]]:
    serialized = [
        {
            "symbol": balance.coin.symbol,
            "name": balance.coin.name,
            "amount": format_decimal(balance.amount),
        }
        for balance in balances
        if Decimal(str(balance.amount)) > Decimal("0")
    ]
    return sorted(serialized, key=lambda row: row["symbol"])


def _serialize_recent_actions(recent_actions: list[Any]) -> list[dict[str, str | None]]:
    ordered_actions = sorted(
        recent_actions,
        key=lambda action: (action.created_at, str(action.id)),
        reverse=True,
    )
    return [
        {
            "action_id": str(action.id),
            "decision_type": action.decision_type,
            "status": action.status,
            "reason": action.reason,
            "exchange_id": str(action.exchange_id) if action.exchange_id is not None else None,
            "created_at": format_datetime(action.created_at),
        }
        for action in ordered_actions
    ]


def _serialize_recent_trades(recent_trades: list[Any]) -> list[dict[str, str | None]]:
    ordered_trades = sorted(
        recent_trades,
        key=lambda trade: (trade.created_at, str(trade.id)),
        reverse=True,
    )
    return [
        {
            "exchange_id": str(trade.id),
            "actor_id": str(trade.actor_id),
            "from_symbol": trade.from_coin.symbol,
            "to_symbol": trade.to_coin.symbol,
            "from_amount": format_decimal(trade.from_amount),
            "to_amount": format_decimal(trade.to_amount),
            "fee_amount": format_decimal(trade.fee_amount),
            "created_at": format_datetime(trade.created_at),
        }
        for trade in ordered_trades
    ]


def _serialize_pools(pools: list[Any]) -> list[dict[str, str]]:
    ordered_pools = sorted(
        pools,
        key=lambda pool: (pool.coin_a.symbol, pool.coin_b.symbol, str(pool.id)),
    )
    return [
        {
            "pool_id": str(pool.id),
            "coin_a_symbol": pool.coin_a.symbol,
            "coin_b_symbol": pool.coin_b.symbol,
            "reserve_a": format_decimal(pool.reserve_a),
            "reserve_b": format_decimal(pool.reserve_b),
            "fee_pct": format_decimal(pool.fee_pct),
        }
        for pool in ordered_pools
    ]


def _collect_known_symbols(
    *,
    balances: list[dict[str, str]],
    available_pairs: list[dict[str, str]],
) -> list[str]:
    known_symbols = {
        row["symbol"]
        for row in balances
        if row.get("symbol")
    }
    known_symbols.update(
        row["from_symbol"]
        for row in available_pairs
        if row.get("from_symbol")
    )
    known_symbols.update(
        row["to_symbol"]
        for row in available_pairs
        if row.get("to_symbol")
    )
    return sorted(known_symbols)
