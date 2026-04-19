import uuid

from fastapi import APIRouter, Query, Request

from app.api.deps import CurrentUserDep, SeasonServiceDep
from app.config import settings
from app.core.limiter import limiter
from app.schemas.season import SeasonDetailOut, SeasonSummary

router = APIRouter(prefix="/seasons", tags=["seasons"])


@router.get("/current", response_model=SeasonDetailOut, summary="Current season with live gain ranking")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_current_season(
    request: Request,
    current_user: CurrentUserDep,
    service: SeasonServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> SeasonDetailOut:
    return await service.get_current_season(page, page_size)


@router.get("/", response_model=list[SeasonSummary], summary="List all seasons (current + past)")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def list_seasons(
    request: Request,
    current_user: CurrentUserDep,
    service: SeasonServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> list[SeasonSummary]:
    return await service.get_all_seasons(page, page_size)


@router.get("/{season_id}", response_model=SeasonDetailOut, summary="Full season detail with paginated ranking")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def get_season_by_id(
    request: Request,
    season_id: uuid.UUID,
    current_user: CurrentUserDep,
    service: SeasonServiceDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
) -> SeasonDetailOut:
    return await service.get_season_by_id(season_id, page, page_size)
