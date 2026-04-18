from datetime import datetime, timezone
from uuid import UUID

from app.core.exceptions import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


def update_login_streak(user: User) -> None:
    """Update the user's login streak based on the last login date (UTC)."""
    now = datetime.now(timezone.utc)
    today = now.date()

    if user.last_login_at is None:
        user.login_streak = 1
    else:
        delta = (today - user.last_login_at.date()).days
        if delta == 0:
            return  # already logged in today, no change
        elif delta == 1:
            user.login_streak += 1
        else:
            user.login_streak = 1  # streak broken

    user.last_login_at = now


class UserService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def get_by_id(self, user_id: UUID) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user

    async def update(self, user: User, data: UserUpdate) -> User:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.user_repo.db.flush()
        await self.user_repo.db.refresh(user)
        return user

    async def deactivate(self, user: User) -> None:
        user.is_active = False
        await self.user_repo.db.flush()
