"""Entidades del dominio Inventory."""
from dataclasses import dataclass
from uuid import UUID


@dataclass
class Product:
    """Producto con stock disponible."""

    id: UUID
    name: str
    sku: str
    quantity_available: int
    quantity_reserved: int = 0

    @property
    def quantity_free(self) -> int:
        return self.quantity_available - self.quantity_reserved

    def reserve(self, quantity: int) -> None:
        if quantity <= 0 or quantity > self.quantity_free:
            raise ValueError(f"Cannot reserve {quantity}. Available: {self.quantity_free}")
        self.quantity_reserved += quantity

    def release(self, quantity: int) -> None:
        if quantity <= 0 or quantity > self.quantity_reserved:
            raise ValueError(f"Cannot release {quantity}. Reserved: {self.quantity_reserved}")
        self.quantity_reserved -= quantity
