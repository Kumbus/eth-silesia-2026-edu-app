from datetime import datetime, timezone

from app.core.exceptions import BadRequestError, NotFoundError, UnauthorizedError
from app.models.actor import Actor
from app.models.oauth_account import OAuthAccount
from app.models.user import User
from app.repositories.oauth_account_repository import OAuthAccountRepository
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.oauth.base import OAuthUserInfo
from app.services.oauth.registry import get_provider
from app.services.user_service import update_login_streak


class OAuthService:
    """
    Orchestrates the full OAuth flow:
      1. Resolves the provider from the registry
      2. Exchanges a code or verifies an ID token
      3. Upserts the user + oauth_account rows
      4. Issues application tokens via AuthService
    """

    def __init__(
        self,
        user_repo: UserRepository,
        oauth_account_repo: OAuthAccountRepository,
        auth_service: AuthService,
    ) -> None:
        self._user_repo = user_repo
        self._oauth_account_repo = oauth_account_repo
        self._auth_service = auth_service

    # ── Public entry points ───────────────────────────────────────────────────

    def get_authorization_url(self, provider_name: str, state: str) -> str:
        provider = self._require_provider(provider_name)
        return provider.get_authorization_url(state)

    async def handle_callback(
        self,
        provider_name: str,
        code: str,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str]:
        provider = self._require_provider(provider_name)
        info = await provider.exchange_code(code)
        return await self._upsert_and_tokenize(info, user_agent, ip_address)

    async def handle_id_token(
        self,
        provider_name: str,
        id_token: str,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str]:
        provider = self._require_provider(provider_name)
        info = await provider.verify_id_token(id_token)
        return await self._upsert_and_tokenize(info, user_agent, ip_address)

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _require_provider(self, name: str):
        provider = get_provider(name)
        if not provider:
            raise NotFoundError(f"OAuth provider '{name}' is not configured")
        return provider

    async def _upsert_and_tokenize(
        self,
        info: OAuthUserInfo,
        user_agent: str | None,
        ip_address: str | None,
    ) -> tuple[str, str]:
        user = await self._upsert_user(info)
        return await self._auth_service.create_tokens(user, user_agent, ip_address)

    async def _upsert_user(self, info: OAuthUserInfo) -> User:
        if not info.email_verified:
            raise BadRequestError(
                f"Your {info.provider.capitalize()} account's email is not verified."
            )

        # 1. Look up by provider account (fastest — direct match)
        account = await self._oauth_account_repo.get_by_provider(
            info.provider, info.provider_user_id
        )

        if account:
            user = await self._user_repo.get_by_id(account.user_id)
            if not user:
                raise UnauthorizedError("Linked user account not found")
        else:
            # 2. Try to find an existing user by email (link accounts automatically)
            user = await self._user_repo.get_by_email(info.email)

            if user is None:
                # 3. First time — create actor + user
                actor = Actor(actor_type="user")
                self._user_repo.db.add(actor)
                await self._user_repo.db.flush()

                user = User(
                    email=info.email,
                    full_name=info.full_name,
                    avatar_url=info.avatar_url,
                    is_verified=True,
                    accepted_terms_at=datetime.now(timezone.utc),
                    actor_id=actor.id,
                )
                await self._user_repo.create(user)

            # Create the oauth_account link
            account = OAuthAccount(
                user_id=user.id,
                provider=info.provider,
                provider_user_id=info.provider_user_id,
                provider_email=info.email,
            )
            await self._oauth_account_repo.create(account)

        if not user.is_active:
            raise UnauthorizedError("Account is disabled")

        # Keep profile data fresh (name/avatar may change on provider side)
        user.avatar_url = info.avatar_url or user.avatar_url
        if not user.full_name and info.full_name:
            user.full_name = info.full_name
        if not user.is_verified:
            user.is_verified = True
        update_login_streak(user)
        await self._user_repo.db.flush()

        return user
