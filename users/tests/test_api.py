"""Tests de API HTTP - Users."""
import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["service"] == "users"


@pytest.mark.asyncio
async def test_create_and_get_user():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create = await client.post(
            "/users",
            json={"email": "api@test.com", "full_name": "API User", "password": "secret123"},
        )
        assert create.status_code == 200
        data = create.json()
        assert data["email"] == "api@test.com"
        user_id = data["id"]
        get_r = await client.get(f"/users/{user_id}")
        assert get_r.status_code == 200
        assert get_r.json()["email"] == "api@test.com"
