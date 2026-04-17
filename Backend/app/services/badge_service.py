import uuid

from app.models.badge import Badge, UserBadge
from app.repositories.badge_repository import BadgeRepository


class BadgeService:
    def __init__(self, repo: BadgeRepository) -> None:
        self._repo = repo

    async def list_all(self) -> list[Badge]:
        return await self._repo.get_all()

    async def get_user_badges(self, user_id: uuid.UUID) -> list[UserBadge]:
        return await self._repo.get_user_badges(user_id)
