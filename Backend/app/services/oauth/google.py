import urllib.parse

import httpx

from app.core.exceptions import BadRequestError, UnauthorizedError
from app.services.oauth.base import OAuthProvider, OAuthUserInfo


class GoogleOAuthProvider(OAuthProvider):
    name = "google"

    _AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    _TOKEN_URL = "https://oauth2.googleapis.com/token"
    _USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
    _TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect_uri = redirect_uri

    def get_authorization_url(self, state: str) -> str:
        params = {
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "state": state,
            "prompt": "select_account",
        }
        return self._AUTH_URL + "?" + urllib.parse.urlencode(params)

    async def exchange_code(self, code: str) -> OAuthUserInfo:
        async with httpx.AsyncClient(timeout=10.0) as client:
            token_resp = await client.post(
                self._TOKEN_URL,
                data={
                    "code": code,
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "redirect_uri": self._redirect_uri,
                    "grant_type": "authorization_code",
                },
            )

        if token_resp.status_code != 200:
            raise UnauthorizedError("Failed to exchange Google authorization code")

        token_data = token_resp.json()
        access_token: str | None = token_data.get("access_token")
        if not access_token:
            raise UnauthorizedError("Missing access_token in Google response")

        # Fetch user info using the access token
        async with httpx.AsyncClient(timeout=10.0) as client:
            userinfo_resp = await client.get(
                self._USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )

        if userinfo_resp.status_code != 200:
            raise UnauthorizedError("Failed to fetch Google user info")

        return self._parse_userinfo(userinfo_resp.json())

    async def verify_id_token(self, id_token: str) -> OAuthUserInfo:
        """
        Verify a Google ID token via Google's tokeninfo endpoint.
        This validates the signature and standard claims server-side.
        We additionally verify the 'aud' claim to prevent token substitution attacks.
        """
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                self._TOKENINFO_URL,
                params={"id_token": id_token},
            )

        if resp.status_code != 200:
            raise UnauthorizedError("Invalid Google ID token")

        data = resp.json()

        # Verify the token was issued for our application
        if data.get("aud") != self._client_id:
            raise UnauthorizedError("Google ID token audience mismatch")

        return self._parse_userinfo(data)

    def _parse_userinfo(self, data: dict) -> OAuthUserInfo:
        email: str = data.get("email", "").lower()
        if not email:
            raise BadRequestError("Google account has no email address")

        return OAuthUserInfo(
            provider=self.name,
            provider_user_id=data["sub"],
            email=email,
            email_verified=bool(data.get("email_verified", False)),
            full_name=data.get("name"),
            avatar_url=data.get("picture"),
        )
