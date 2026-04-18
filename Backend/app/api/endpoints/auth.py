from fastapi import APIRouter, Cookie, Request, Response
from fastapi.responses import RedirectResponse

from app.api.deps import AuthServiceDep, CurrentUserDep, OAuthServiceDep
from app.config import settings
from app.core.audit import AuditAction, audit_log
from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.limiter import limiter
from app.core.security import generate_state_token
from app.schemas.auth import (
    OAuthTokenRequest,
    RefreshRequest,
    TokenResponse,
)
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="refresh_token",
        value=token,
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/auth",
    )


def _token_response(
    access_token: str, refresh_token: str, response: Response
) -> TokenResponse:
    _set_refresh_cookie(response, refresh_token)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


# ── OAuth — redirect to provider consent screen ───────────────────────────────


@router.get("/{provider}", summary="Redirect to OAuth provider consent screen")
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def oauth_login(
    request: Request,
    provider: str,
    response: Response,
    oauth_service: OAuthServiceDep,
) -> RedirectResponse:
    state = generate_state_token()
    auth_url = oauth_service.get_authorization_url(provider, state)

    redirect = RedirectResponse(url=auth_url)
    redirect.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="lax",
        max_age=600,
    )
    return redirect


# ── OAuth — authorization code callback ──────────────────────────────────────


@router.get("/{provider}/callback", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def oauth_callback(
    request: Request,
    response: Response,
    provider: str,
    oauth_service: OAuthServiceDep,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    oauth_state: str | None = Cookie(None, alias="oauth_state"),
) -> TokenResponse:
    if error:
        raise BadRequestError(f"OAuth error from {provider}: {error}")
    if not code or not state:
        raise BadRequestError("Missing code or state parameter")
    if not oauth_state or oauth_state != state:
        raise BadRequestError("Invalid OAuth state — possible CSRF attack")

    response.delete_cookie("oauth_state")

    access_token, refresh_token = await oauth_service.handle_callback(
        provider_name=provider,
        code=code,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )

    redirect = RedirectResponse(url=f"{settings.FRONTEND_URL}/map")

    redirect.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.ENVIRONMENT != "development",
        samesite="lax",
    )
    audit_log(AuditAction.LOGIN_SUCCESS, request=request, details={"provider": provider, "flow": "callback"})
    return redirect


# ── OAuth — frontend ID token flow (e.g. Google Sign-In SDK) ─────────────────


@router.post("/{provider}/token", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def oauth_id_token(
    request: Request,
    provider: str,
    data: OAuthTokenRequest,
    response: Response,
    oauth_service: OAuthServiceDep,
) -> TokenResponse:
    """
    Accept an ID token obtained by the frontend via the provider's JavaScript SDK
    and exchange it for application tokens.
    Not all providers support this flow; unsupported ones return 501.
    """
    access_token, refresh_token = await oauth_service.handle_id_token(
        provider_name=provider,
        id_token=data.id_token,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    audit_log(AuditAction.LOGIN_SUCCESS, request=request, details={"provider": provider, "flow": "id_token"})
    return _token_response(access_token, refresh_token, response)


# ── Token refresh ─────────────────────────────────────────────────────────────


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def refresh_token(
    request: Request,
    response: Response,
    auth_service: AuthServiceDep,
    body: RefreshRequest | None = None,
    refresh_token_cookie: str | None = Cookie(None, alias="refresh_token"),
) -> TokenResponse:
    raw_token = (body.refresh_token if body else None) or refresh_token_cookie
    if not raw_token:
        raise UnauthorizedError("No refresh token provided")
    access_token, new_refresh = await auth_service.refresh(raw_token)
    audit_log(AuditAction.TOKEN_REFRESH, request=request)
    return _token_response(access_token, new_refresh, response)


# ── Logout ────────────────────────────────────────────────────────────────────


@router.post("/logout", response_model=MessageResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def logout(
    request: Request,
    response: Response,
    auth_service: AuthServiceDep,
    _: CurrentUserDep,
    body: RefreshRequest | None = None,
    refresh_token_cookie: str | None = Cookie(None, alias="refresh_token"),
) -> dict:
    raw_token = (body.refresh_token if body else None) or refresh_token_cookie
    if raw_token:
        await auth_service.logout(raw_token)
    response.delete_cookie("refresh_token", path="/api/auth")
    audit_log(AuditAction.LOGOUT, request=request)
    return {"message": "Logged out successfully"}


@router.post("/logout-all", response_model=MessageResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
async def logout_all(
    request: Request,
    response: Response,
    auth_service: AuthServiceDep,
    current_user: CurrentUserDep,
) -> dict:
    await auth_service.logout_all(current_user.id)
    response.delete_cookie("refresh_token", path="/api/auth")
    audit_log(AuditAction.LOGOUT_ALL, user_id=str(current_user.id), request=request)
    return {"message": "Logged out from all devices"}
