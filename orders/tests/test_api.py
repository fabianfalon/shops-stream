"""Tests de API - Orders."""
import pytest
from uuid import uuid4
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.api.auth import get_current_user_id


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["service"] == "orders"


@pytest.mark.asyncio
async def test_create_order():
    fixed_user_id = uuid4()
    async def override_get_current_user_id():
        return fixed_user_id
    app.dependency_overrides[get_current_user_id] = override_get_current_user_id
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            r = await client.post(
                "/orders",
                json={
                    "items": [
                        {"product_id": str(uuid4()), "quantity": 2, "unit_price": 10.0},
                    ],
                },
            )
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "pending"
        assert data["total_amount"] == 20.0
        assert data["user_id"] == str(fixed_user_id)
    finally:
        app.dependency_overrides.pop(get_current_user_id, None)
