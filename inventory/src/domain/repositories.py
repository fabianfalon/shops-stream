"""Interfaces de repositorios."""
from abc import ABC, abstractmethod
from uuid import UUID

from .entities import Product


class ProductRepository(ABC):
    """Contrato para persistencia de productos e inventario."""

    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Product | None:
        ...

    @abstractmethod
    async def save(self, product: Product) -> Product:
        ...

    @abstractmethod
    async def list_all(self) -> list[Product]:
        ...
