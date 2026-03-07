"""Entidades del dominio Order."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from uuid import UUID

from .value_objects import Money


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


@dataclass
class OrderItem:
    product_id: UUID
    quantity: int
    unit_price: Money

    @property
    def subtotal(self) -> Money:
        return self.unit_price * self.quantity


@dataclass
class Order:
    """Agregado raíz: Orden."""

    id: UUID
    user_id: UUID
    items: list[OrderItem]
    status: OrderStatus
    total_amount: Money
    created_at: datetime
    updated_at: datetime

    def confirm(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise ValueError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED
        self.updated_at = datetime.utcnow()

    def cancel(self) -> None:
        if self.status in (OrderStatus.SHIPPED,):
            raise ValueError("Shipped orders cannot be cancelled")
        self.status = OrderStatus.CANCELLED
        self.updated_at = datetime.utcnow()
