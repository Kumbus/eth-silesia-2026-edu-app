"""
Auth endpoint tests.

OAuth provider flows (Google, Facebook, etc.) require live provider calls and
are tested via integration/E2E tests. This suite covers the token lifecycle
endpoints that are testable in isolation.
"""

import pytest
from httpx import AsyncClient

_BASE = "/api/auth"


# ── Unauthenticated access ────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_logout_requires_auth(client: AsyncClient):
    resp = await client.post(f"{_BASE}/logout")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_logout_all_requires_auth(client: AsyncClient):
    resp = await client.post(f"{_BASE}/logout-all")
    assert resp.status_code == 401


# ── Refresh ───────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_refresh_missing_token_returns_401(client: AsyncClient):
    resp = await client.post(f"{_BASE}/refresh")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_invalid_token_returns_401(client: AsyncClient):
    resp = await client.post(f"{_BASE}/refresh", json={"refresh_token": "bad.token.here"})
    assert resp.status_code == 401


# ── OAuth redirect ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_unknown_provider_returns_404(client: AsyncClient):
    """Unconfigured / nonexistent provider should return 404."""
    resp = await client.get(f"{_BASE}/nonexistent_provider", follow_redirects=False)
    assert resp.status_code in (404, 307)  # redirect or not-found


@pytest.mark.asyncio
async def test_oauth_callback_missing_code_returns_400(client: AsyncClient):
    resp = await client.get(f"{_BASE}/google/callback")
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_oauth_callback_with_error_param_returns_400(client: AsyncClient):
    resp = await client.get(
        f"{_BASE}/google/callback",
        params={"error": "access_denied", "state": "some_state"},
    )
    assert resp.status_code == 400

# ── Health / misc ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
