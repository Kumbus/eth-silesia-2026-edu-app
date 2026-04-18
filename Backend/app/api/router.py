from fastapi import APIRouter

from app.api.endpoints import auth, badges, events, health, leaderboard, market, scenarios, seasons, users
from app.api.websockets import router as ws_router

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(scenarios.router)
api_router.include_router(badges.router)
api_router.include_router(market.router)
api_router.include_router(leaderboard.router)
api_router.include_router(seasons.router)
api_router.include_router(events.router)
api_router.include_router(ws_router.router)
