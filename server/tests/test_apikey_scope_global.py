from __future__ import annotations

import pytest
from app.main import app
from httpx import ASGITransport, AsyncClient


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def register(client, email):
    r = await client.post("/auth/register", json={"email": email, "password": "LongPassw0rd!x"})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def make_key(client, headers, **fields):
    r = await client.post("/api-keys", json={"name": "k", **fields}, headers=headers)
    assert r.status_code == 201, r.text
    key = r.json()
    return {"Authorization": f"Bearer {key['key']}"}, key["id"]


async def make_list(client, headers, title):
    r = await client.post("/lists", json={"title": title}, headers=headers)
    assert r.status_code == 201, r.text
    return r.json()["id"]


@pytest.mark.asyncio
async def test_read_only_key_refused_on_all_mutation_routes(client):
    """A read_only credential is refused on EVERY non-GET route (Strix
    vuln-0001) — centrally, not per route: account settings, 2FA setup,
    2FA enable, and a generic list mutation all return 403."""
    tokens = await register(client, "roglobal@example.com")
    h = auth_headers(tokens)
    kh = await make_key(client, h, read_only=True)

    assert (
        await client.patch("/auth/me", json={"settings": {"a": 1}}, headers=kh)
    ).status_code == 403
    assert (await client.post("/auth/totp/setup", headers=kh)).status_code == 403
    assert (
        await client.post("/auth/totp/enable", json={"code": "000000"}, headers=kh)
    ).status_code == 403
    # a generic mutation route: proves the guard is global, not per-route
    assert (
        await client.post("/lists", json={"title": "X"}, headers=kh)
    ).status_code == 403

    # reads remain allowed
    assert (await client.get("/auth/me", headers=kh)).status_code == 200


@pytest.mark.asyncio
async def test_admin_api_key_never_inherits_admin(client):
    from app.config import settings
    from app.main import ensure_admin_user

    old = settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD
    try:
        settings.ADMIN_EMAIL = "admin-key-boundary@example.com"
        settings.ADMIN_PASSWORD = "AdminLongPass1!"
        assert await ensure_admin_user()
        r = await client.post("/auth/login", json={"email": settings.ADMIN_EMAIL,
                                                   "password": settings.ADMIN_PASSWORD})
        assert r.status_code == 200, r.text
        h = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert (await client.get("/admin/users", headers=h)).status_code == 200
        assert (await client.get("/admin/audit", headers=h)).status_code == 200
        for read_only in (True, False):
            kh, _ = await make_key(client, h, read_only=read_only)
            assert (await client.get("/admin/users", headers=kh)).status_code == 403
            assert (await client.get("/admin/audit", headers=kh)).status_code == 403
            assert (await client.post("/admin/users", headers=kh, json={
                "email": "never-created@example.com", "password": "NeverCreated123!"
            })).status_code == 403
    finally:
        settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD = old

    assert (
        await client.patch("/auth/me", json={"settings": {"a": 1}}, headers=kh)
    ).status_code == 200
    r = await client.post("/auth/totp/setup", headers=kh)
    assert r.status_code == 200, r.text
    secret = r.json()["secret"]
    token = r.json()["token"]
    assert (
        await client.post(
            "/auth/totp/enable",
            json={"code": pyotp.TOTP(secret).now(), "token": token},
            headers=kh,
        )
    ).status_code == 204
    assert (
        await client.post("/lists", json={"title": "X"}, headers=kh)
    ).status_code == 201
