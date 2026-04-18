from fastapi import APIRouter, Query

from app.api.deps import CurrentUserDep, EventRepositoryDep
from app.schemas.agent_loop import EventLoopEventOut

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventLoopEventOut], summary="List all events")
async def list_events(
    _: CurrentUserDep,
    event_repo: EventRepositoryDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[EventLoopEventOut]:
    events = await event_repo.get_all(page, page_size)
    return [EventLoopEventOut.model_validate(e) for e in events]
