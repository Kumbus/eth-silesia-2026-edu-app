from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.api.websockets.manager import ROOM_EVENTS, ROOM_MARKET, manager
from app.core.exceptions import UnauthorizedError
from app.core.security import decode_access_token

router = APIRouter(prefix="/ws", tags=["websockets"])


async def _authenticate_ws(token: str) -> str:
    """Validate JWT and return user_id string. Raises UnauthorizedError on failure."""
    try:
        payload = decode_access_token(token)
        if payload.get("type") != "access":
            raise UnauthorizedError()
        return payload["sub"]
    except Exception as exc:
        raise UnauthorizedError("Invalid token") from exc


@router.websocket("/room/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    token: str = Query(..., description="Access token for authentication"),
) -> None:
    """
    Authenticated WebSocket room.

    Connect: ws://host/api/ws/room/{room_id}?token=<access_token>

    Incoming messages (JSON):
        {"type": "message", "content": "..."}

    Outgoing events (JSON):
        {"type": "presence", "event": "joined"|"left", "user_id": "..."}
        {"type": "message", "room": "...", "user_id": "...", "content": "..."}
    """
    try:
        user_id = await _authenticate_ws(token)
    except UnauthorizedError:
        await websocket.close(code=4001)
        return

    connection_id = await manager.connect(websocket, room_id)

    await manager.broadcast(
        {"type": "presence", "event": "joined", "user_id": user_id},
        room_id,
    )

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                await manager.broadcast(
                    {
                        "type": "message",
                        "room": room_id,
                        "user_id": user_id,
                        "content": str(data.get("content", "")),
                    },
                    room_id,
                )
    except WebSocketDisconnect:
        manager.disconnect(room_id, connection_id)
        await manager.broadcast(
            {"type": "presence", "event": "left", "user_id": user_id},
            room_id,
        )


@router.websocket("/market")
async def websocket_market(
    websocket: WebSocket,
    token: str = Query(..., description="Access token for authentication"),
) -> None:
    """
    Live coin price feed. Pushed after every swap (by user or agent).

    Outgoing message:
        {"type": "price_update", "coin_id": "...", "symbol": "ETH", "price": "...", "change_pct": "..."}
    """
    try:
        await _authenticate_ws(token)
    except UnauthorizedError:
        await websocket.close(code=4001)
        return

    connection_id = await manager.connect(websocket, ROOM_MARKET)
    try:
        while True:
            # Keep connection alive; server pushes via manager.broadcast_price_update()
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ROOM_MARKET, connection_id)


@router.websocket("/events")
async def websocket_events(
    websocket: WebSocket,
    token: str = Query(..., description="Access token for authentication"),
) -> None:
    """
    LLM market event feed. Pushed when backend generates a new event.

    Outgoing message:
        {"type": "market_event", "id": "...", "title": "...", "content": "...",
         "event_type": "...", "severity": 8, "status": "active", "created_at": "..."}
    """
    try:
        await _authenticate_ws(token)
    except UnauthorizedError:
        await websocket.close(code=4001)
        return

    connection_id = await manager.connect(websocket, ROOM_EVENTS)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ROOM_EVENTS, connection_id)


@router.websocket("/portfolio")
async def websocket_portfolio(
    websocket: WebSocket,
    token: str = Query(..., description="Access token for authentication"),
) -> None:
    """
    Per-user portfolio value updates. Room key = user_id (UUID).
    Pushed when coin prices change after any swap.

    Outgoing message:
        {"type": "portfolio_update",
         "balances": [{"coin_id": "...", "symbol": "ETH", "amount": "...", "value_usdc": "..."}],
         "total_value_usdc": "..."}
    """
    try:
        user_id = await _authenticate_ws(token)
    except UnauthorizedError:
        await websocket.close(code=4001)
        return

    connection_id = await manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user_id, connection_id)

