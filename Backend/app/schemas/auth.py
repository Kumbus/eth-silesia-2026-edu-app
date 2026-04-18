from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class OAuthTokenRequest(BaseModel):
    """Frontend-driven flow: pass an ID token obtained from the provider's JavaScript SDK."""

    id_token: str
