from fastapi import APIRouter, Query, Request

from app.api.deps import CurrentUserDep, EventRepositoryDep
from app.config import settings
from app.core.limiter import limiter
from app.schemas.agent_loop import EventLoopEventOut

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventLoopEventOut], summary="List all events")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def list_events(
    request: Request,
    _: CurrentUserDep,
    event_repo: EventRepositoryDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[EventLoopEventOut]:
    events = await event_repo.get_all(page, page_size)
    return [EventLoopEventOut.model_validate(e) for e in events]
