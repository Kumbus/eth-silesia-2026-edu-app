import urllib.parse

import httpx

from app.core.exceptions import BadRequestError, UnauthorizedError
from app.services.oauth.base import OAuthProvider, OAuthUserInfo


class FacebookOAuthProvider(OAuthProvider):
    name = "facebook"

    _AUTH_URL = "https://www.facebook.com/v19.0/dialog/oauth"
    _TOKEN_URL = "https://graph.facebook.com/v19.0/oauth/access_token"
    _USERINFO_URL = "https://graph.facebook.com/v19.0/me"

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect_uri = redirect_uri

    def get_authorization_url(self, state: str) -> str:
        params = {
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "state": state,
            "scope": "email,public_profile",
            "response_type": "code",
        }
        return self._AUTH_URL + "?" + urllib.parse.urlencode(params)

    async def exchange_code(self, code: str) -> OAuthUserInfo:
        async with httpx.AsyncClient(timeout=10.0) as client:
            token_resp = await client.get(
                self._TOKEN_URL,
                params={
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "redirect_uri": self._redirect_uri,
                    "code": code,
                },
            )

        if token_resp.status_code != 200:
            raise UnauthorizedError("Failed to exchange Facebook authorization code")

        access_token: str | None = token_resp.json().get("access_token")
        if not access_token:
            raise UnauthorizedError("Missing access_token in Facebook response")

        async with httpx.AsyncClient(timeout=10.0) as client:
            userinfo_resp = await client.get(
                self._USERINFO_URL,
                params={
                    "fields": "id,name,email,picture.type(large)",
                    "access_token": access_token,
                },
            )

        if userinfo_resp.status_code != 200:
            raise UnauthorizedError("Failed to fetch Facebook user info")

        data = userinfo_resp.json()
        email: str = data.get("email", "").lower()
        if not email:
            raise BadRequestError(
                "Facebook account has no email. "
                "Please grant email permission or use a different login method."
            )

        avatar_url: str | None = None
        if picture := data.get("picture"):
            avatar_url = picture.get("data", {}).get("url")

        return OAuthUserInfo(
            provider=self.name,
            provider_user_id=data["id"],
            email=email,
            # Facebook only returns verified accounts; email itself isn't separately verified
            email_verified=True,
            full_name=data.get("name"),
            avatar_url=avatar_url,
        )

    # Facebook does not issue standard OIDC ID tokens — no verify_id_token override needed.
