import pytest
from uuid import uuid4
from src.domain.entities import Product
from src.domain.repositories import ProductRepository
from src.infrastructure.repositories import InMemoryProductRepository


@pytest.fixture
def product_repository() -> ProductRepository:
    return InMemoryProductRepository()


@pytest.fixture
def sample_product() -> Product:
    return Product(
        id=uuid4(),
        name="Test Product",
        sku="SKU-001",
        quantity_available=100,
        quantity_reserved=0,
    )
