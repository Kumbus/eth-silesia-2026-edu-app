from fastapi import APIRouter

from app.api.deps import BadgeServiceDep, CurrentUserDep
from app.schemas.badge import BadgeOut, UserBadgeOut

router = APIRouter(prefix="/badges", tags=["badges"])


@router.get("", response_model=list[BadgeOut], summary="List all available badges")
async def list_badges(
    current_user: CurrentUserDep,
    service: BadgeServiceDep,
) -> list[BadgeOut]:
    badges = await service.list_all()
    return [BadgeOut.model_validate(b) for b in badges]
