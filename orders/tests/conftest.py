import pytest
from src.domain.repositories import OrderRepository
from src.infrastructure.repositories import InMemoryOrderRepository


@pytest.fixture
def order_repository() -> OrderRepository:
    return InMemoryOrderRepository()
