from app.config import settings
from app.services.oauth.base import OAuthProvider
from app.services.oauth.facebook import FacebookOAuthProvider
from app.services.oauth.google import GoogleOAuthProvider

# Registry is built at import time from settings.
# A provider is only registered if its client_id is configured.
_registry: dict[str, OAuthProvider] = {}

if settings.GOOGLE_CLIENT_ID:
    _registry["google"] = GoogleOAuthProvider(
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )

if settings.FACEBOOK_CLIENT_ID:
    _registry["facebook"] = FacebookOAuthProvider(
        client_id=settings.FACEBOOK_CLIENT_ID,
        client_secret=settings.FACEBOOK_CLIENT_SECRET,
        redirect_uri=settings.FACEBOOK_REDIRECT_URI,
    )


def get_provider(name: str) -> OAuthProvider | None:
    return _registry.get(name.lower())


def available_providers() -> list[str]:
    return list(_registry.keys())
