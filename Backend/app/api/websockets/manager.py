import uuid
from collections import defaultdict
from decimal import Decimal

from fastapi import WebSocket

# ── Well-known room names ─────────────────────────────────────────────────────
ROOM_MARKET = "__market__"
ROOM_EVENTS = "__events__"


class ConnectionManager:
    """
    Manages authenticated WebSocket connections grouped into rooms.

    Well-known broadcast rooms:
      ROOM_MARKET  — live coin price updates
      ROOM_EVENTS  — LLM-generated market events
      user UUID    — per-user portfolio updates
    """

    def __init__(self) -> None:
        self._rooms: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    async def connect(self, websocket: WebSocket, room: str) -> str:
        await websocket.accept()
        connection_id = str(uuid.uuid4())
        self._rooms[room][connection_id] = websocket
        return connection_id

    def disconnect(self, room: str, connection_id: str) -> None:
        self._rooms[room].pop(connection_id, None)
        if not self._rooms[room]:
            del self._rooms[room]

    async def send_personal(self, message: dict, websocket: WebSocket) -> None:
        await websocket.send_json(message)

    async def broadcast(self, message: dict, room: str) -> None:
        """Broadcast to all connections in a room; silently drops dead sockets."""
        dead: list[str] = []
        for conn_id, ws in list(self._rooms.get(room, {}).items()):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(conn_id)
        for conn_id in dead:
            self.disconnect(room, conn_id)

    def room_size(self, room: str) -> int:
        return len(self._rooms.get(room, {}))

    def active_rooms(self) -> list[str]:
        return list(self._rooms.keys())

    # ── Domain-specific broadcast helpers ────────────────────────────────────

    async def broadcast_price_update(
        self,
        coin_id: uuid.UUID,
        symbol: str,
        price: Decimal,
        change_pct: Decimal,
    ) -> None:
        await self.broadcast(
            {
                "type": "price_update",
                "coin_id": str(coin_id),
                "symbol": symbol,
                "price": str(price),
                "change_pct": str(change_pct),
            },
            ROOM_MARKET,
        )

    async def broadcast_market_event(
        self,
        event_id: uuid.UUID,
        title: str,
        content: str,
        event_type: str,
        severity: float,
        status: str,
        created_at: str,
    ) -> None:
        await self.broadcast(
            {
                "type": "market_event",
                "id": str(event_id),
                "title": title,
                "content": content,
                "event_type": event_type,
                "severity": severity,
                "status": status,
                "created_at": created_at,
            },
            ROOM_EVENTS,
        )

    async def send_portfolio_update(
        self,
        user_id: uuid.UUID,
        balances: list[dict],
        total_value_usdc: Decimal,
    ) -> None:
        await self.broadcast(
            {
                "type": "portfolio_update",
                "balances": balances,
                "total_value_usdc": str(total_value_usdc),
            },
            str(user_id),
        )


manager = ConnectionManager()
