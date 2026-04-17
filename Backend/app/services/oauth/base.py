from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class OAuthUserInfo:
    """Normalised user data returned by any OAuth provider."""

    provider: str
    provider_user_id: str
    email: str
    email_verified: bool
    full_name: str | None = None
    avatar_url: str | None = None


class OAuthProvider(ABC):
    """
    Abstract base for OAuth 2.0 providers.

    Each concrete provider implements:
    - get_authorization_url: build the consent-screen redirect URL
    - exchange_code: server-side code flow (backend redirect)
    - verify_id_token: frontend-driven flow (SDK gives us an ID token)
                       Providers that don't support this should raise NotImplementedError.
    """

    name: str  # lowercase slug, e.g. "google", "facebook"

    @abstractmethod
    def get_authorization_url(self, state: str) -> str:
        """Return the URL to redirect the user to for consent."""

    @abstractmethod
    async def exchange_code(self, code: str) -> OAuthUserInfo:
        """Exchange an authorization code for user info."""

    async def verify_id_token(self, id_token: str) -> OAuthUserInfo:
        """
        Verify a provider-issued ID token (frontend-driven flow).
        Override in providers that support this flow.
        """
        raise NotImplementedError(
            f"Provider '{self.name}' does not support the ID-token flow"
        )
