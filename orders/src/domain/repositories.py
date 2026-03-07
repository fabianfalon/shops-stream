"""Interfaces de repositorios."""
from abc import ABC, abstractmethod
from uuid import UUID

from .entities import Order


class OrderRepository(ABC):
    """Contrato para persistencia de órdenes."""

    @abstractmethod
    async def get_by_id(self, order_id: UUID) -> Order | None:
        ...

    @abstractmethod
    async def save(self, order: Order) -> Order:
        ...

    @abstractmethod
    async def list_by_user(self, user_id: UUID) -> list[Order]:
        ...

    @abstractmethod
    async def list_all(self) -> list[Order]:
        ...
