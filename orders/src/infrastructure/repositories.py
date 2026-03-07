"""Repositorio en memoria para órdenes."""
from uuid import UUID

from src.domain.entities import Order
from src.domain.repositories import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._store: dict[UUID, Order] = {}

    async def get_by_id(self, order_id: UUID) -> Order | None:
        return self._store.get(order_id)

    async def save(self, order: Order) -> Order:
        self._store[order.id] = order
        return order

    async def list_by_user(self, user_id: UUID) -> list[Order]:
        return [o for o in self._store.values() if o.user_id == user_id]

    async def list_all(self) -> list[Order]:
        return list(self._store.values())
