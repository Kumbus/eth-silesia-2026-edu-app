import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.badge import Badge, UserBadge
from app.repositories.base import BaseRepository


class BadgeRepository(BaseRepository[Badge]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Badge, db)

    async def get_all(self) -> list[Badge]:
        result = await self.db.execute(select(Badge).order_by(Badge.name))
        return list(result.scalars().all())

    async def get_by_key(self, badge_key: str) -> Badge | None:
        result = await self.db.execute(
            select(Badge).where(Badge.badge_key == badge_key)
        )
        return result.scalar_one_or_none()

    async def get_user_badges(self, user_id: uuid.UUID) -> list[UserBadge]:
        result = await self.db.execute(
            select(UserBadge)
            .where(UserBadge.user_id == user_id)
            .options(selectinload(UserBadge.badge))
        )
        return list(result.scalars().all())

    async def user_has_badge(self, user_id: uuid.UUID, badge_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(UserBadge).where(
                UserBadge.user_id == user_id,
                UserBadge.badge_id == badge_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def award_badge(self, user_id: uuid.UUID, badge_id: uuid.UUID) -> UserBadge:
        user_badge = UserBadge(user_id=user_id, badge_id=badge_id)
        self.db.add(user_badge)
        await self.db.flush()
        return user_badge
