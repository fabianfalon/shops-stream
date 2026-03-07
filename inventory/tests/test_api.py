"""Tests de API - Inventory."""
import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.api.routes import get_product_repository
from src.infrastructure.repositories import InMemoryProductRepository


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["service"] == "inventory"


@pytest.mark.asyncio
async def test_create_and_get_product():
    # Un solo repositorio para que create y get compartan datos
    repo = InMemoryProductRepository()
    app.dependency_overrides[get_product_repository] = lambda request: repo
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            create = await client.post(
                "/products",
                json={"name": "Monitor", "sku": "MON-001", "quantity_available": 30},
            )
            assert create.status_code == 200
            data = create.json()
            assert data["name"] == "Monitor"
            assert data["quantity_free"] == 30
            product_id = data["id"]
            get_r = await client.get(f"/products/{product_id}")
            assert get_r.status_code == 200
            assert get_r.json()["sku"] == "MON-001"
    finally:
        app.dependency_overrides.pop(get_product_repository, None)
