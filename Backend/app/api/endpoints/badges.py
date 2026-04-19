from fastapi import APIRouter, Request

from app.api.deps import BadgeServiceDep, CurrentUserDep
from app.config import settings
from app.core.limiter import limiter
from app.schemas.badge import BadgeOut, UserBadgeOut

router = APIRouter(prefix="/badges", tags=["badges"])


@router.get("", response_model=list[BadgeOut], summary="List all available badges")
@limiter.limit(settings.RATE_LIMIT_DEFAULT)
async def list_badges(
    request: Request,
    current_user: CurrentUserDep,
    service: BadgeServiceDep,
) -> list[BadgeOut]:
    badges = await service.list_all()
    return [BadgeOut.model_validate(b) for b in badges]
