"""Casos de uso del servicio inventory."""
from uuid import UUID

from src.domain.entities import Product
from src.domain.repositories import ProductRepository


class GetProductUseCase:
    """Obtiene un producto por ID."""

    def __init__(self, repository: ProductRepository):
        self._repo = repository

    async def execute(self, product_id: UUID) -> Product | None:
        return await self._repo.get_by_id(product_id)


class ListProductsUseCase:
    """Lista todos los productos."""

    def __init__(self, repository: ProductRepository):
        self._repo = repository

    async def execute(self) -> list[Product]:
        return await self._repo.list_all()


class ReserveStockUseCase:
    """Reserva stock para una orden."""

    def __init__(self, repository: ProductRepository):
        self._repo = repository

    async def execute(
        self,
        product_id: UUID,
        quantity: int,
        order_id: UUID,
    ) -> Product | None:
        product = await self._repo.get_by_id(product_id)
        if not product:
            return None
        product.reserve(quantity)
        return await self._repo.save(product)


class ReleaseStockUseCase:
    """Libera stock reservado (ej. orden cancelada)."""

    def __init__(self, repository: ProductRepository):
        self._repo = repository

    async def execute(
        self,
        product_id: UUID,
        quantity: int,
    ) -> Product | None:
        product = await self._repo.get_by_id(product_id)
        if not product:
            return None
        product.release(quantity)
        return await self._repo.save(product)


class CreateProductUseCase:
    """Crea un producto con stock inicial."""

    def __init__(self, repository: ProductRepository):
        self._repo = repository

    async def execute(
        self,
        product_id: UUID,
        name: str,
        sku: str,
        quantity_available: int,
    ) -> Product:
        product = Product(
            id=product_id,
            name=name,
            sku=sku,
            quantity_available=quantity_available,
            quantity_reserved=0,
        )
        return await self._repo.save(product)
