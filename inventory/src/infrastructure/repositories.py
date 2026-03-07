"""Repositorio en memoria para productos."""
from uuid import UUID

from src.domain.entities import Product
from src.domain.repositories import ProductRepository


class InMemoryProductRepository(ProductRepository):
    def __init__(self):
        self._store: dict[UUID, Product] = {}

    async def get_by_id(self, product_id: UUID) -> Product | None:
        return self._store.get(product_id)

    async def save(self, product: Product) -> Product:
        self._store[product.id] = product
        return product

    async def list_all(self) -> list[Product]:
        return list(self._store.values())
