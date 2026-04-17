from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import DBDep
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=MessageResponse, summary="Liveness probe")
async def health_check() -> dict:
    return {"message": "OK"}


@router.get("/db", response_model=MessageResponse, summary="Readiness probe")
async def db_health_check(db: DBDep) -> dict:
    await db.execute(text("SELECT 1"))
    return {"message": "Database OK"}
