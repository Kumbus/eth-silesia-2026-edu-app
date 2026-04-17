from datetime import datetime, timedelta, timezone
from uuid import UUID

from app.config import settings
from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, create_refresh_token, hash_token
from app.models.token import RefreshToken
from app.models.user import User
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    """Pure token lifecycle — no provider logic lives here."""

    def __init__(self, user_repo: UserRepository, token_repo: TokenRepository) -> None:
        self.user_repo = user_repo
        self.token_repo = token_repo

    async def create_tokens(
        self,
        user: User,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> tuple[str, str]:
        """Return (access_token, raw_refresh_token)."""
        access_token = create_access_token(user.id)
        raw_refresh = create_refresh_token()
        record = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            user_agent=user_agent,
            ip_address=ip_address,
        )
        await self.token_repo.create(record)
        return access_token, raw_refresh

    async def refresh(self, raw_refresh_token: str) -> tuple[str, str]:
        """Token rotation: revoke old token, issue new pair."""
        token_hash = hash_token(raw_refresh_token)
        record = await self.token_repo.get_valid_token(token_hash)
        if not record:
            raise UnauthorizedError("Invalid or expired refresh token")

        record.revoked = True
        await self.token_repo.db.flush()

        user = await self.user_repo.get_by_id(record.user_id)
        if not user or not user.is_active:
            raise UnauthorizedError("Account not found or disabled")
        return await self.create_tokens(user, record.user_agent, record.ip_address)

    async def logout(self, raw_refresh_token: str) -> None:
        token_hash = hash_token(raw_refresh_token)
        record = await self.token_repo.get_valid_token(token_hash)
        if record:
            record.revoked = True
            await self.token_repo.db.flush()

    async def logout_all(self, user_id: UUID) -> None:
        await self.token_repo.revoke_all_for_user(user_id)
