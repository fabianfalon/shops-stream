"""DTOs para la API de inventory."""
from pydantic import BaseModel
from uuid import UUID

from src.domain.entities import Product


class CreateProductRequest(BaseModel):
    name: str
    sku: str
    quantity_available: int


class ProductResponse(BaseModel):
    id: str
    name: str
    sku: str
    quantity_available: int
    quantity_reserved: int
    quantity_free: int

    @classmethod
    def from_entity(cls, product: Product) -> "ProductResponse":
        return cls(
            id=str(product.id),
            name=product.name,
            sku=product.sku,
            quantity_available=product.quantity_available,
            quantity_reserved=product.quantity_reserved,
            quantity_free=product.quantity_free,
        )
