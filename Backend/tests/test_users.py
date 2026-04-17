import pytest
from httpx import AsyncClient

_AUTH_BASE = "/api/auth"
_USERS_BASE = "/api/users"

_USER = {
    "email": "users_test@example.com",
    "password": "SecurePass1!",
    "full_name": "Users Test",
    "accept_terms": True,
}


async def _auth_header(client: AsyncClient) -> dict:
    await client.post(f"{_AUTH_BASE}/register", json=_USER)
    resp = await client.post(
        f"{_AUTH_BASE}/login",
        json={"email": _USER["email"], "password": _USER["password"]},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient):
    headers = await _auth_header(client)
    resp = await client.get(f"{_USERS_BASE}/me", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == _USER["email"]
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_get_me_no_auth(client: AsyncClient):
    resp = await client.get(f"{_USERS_BASE}/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_update_me(client: AsyncClient):
    headers = await _auth_header(client)
    resp = await client.patch(
        f"{_USERS_BASE}/me",
        json={"full_name": "Updated Name"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_deactivate_me(client: AsyncClient):
    headers = await _auth_header(client)
    resp = await client.delete(f"{_USERS_BASE}/me", headers=headers)
    assert resp.status_code == 204

    # Subsequent requests should be rejected
    resp = await client.get(f"{_USERS_BASE}/me", headers=headers)
    assert resp.status_code == 401
