"""DTOs para la API de orders."""
from pydantic import BaseModel
from uuid import UUID


class OrderItemRequest(BaseModel):
    product_id: UUID
    quantity: int
    unit_price: float


class CreateOrderRequest(BaseModel):
    """user_id se obtiene del JWT (usuario autenticado)."""
    items: list[OrderItemRequest]


class OrderItemResponse(BaseModel):
    product_id: str
    quantity: int
    unit_price: float
    subtotal: float


class OrderResponse(BaseModel):
    id: str
    user_id: str
    items: list[OrderItemResponse]
    status: str
    total_amount: float
    created_at: str
    updated_at: str

    @classmethod
    def from_entity(cls, order) -> "OrderResponse":
        return cls(
            id=str(order.id),
            user_id=str(order.user_id),
            items=[
                OrderItemResponse(
                    product_id=str(i.product_id),
                    quantity=i.quantity,
                    unit_price=float(i.unit_price.amount),
                    subtotal=float(i.subtotal.amount),
                )
                for i in order.items
            ],
            status=order.status.value,
            total_amount=float(order.total_amount.amount),
            created_at=order.created_at.isoformat(),
            updated_at=order.updated_at.isoformat(),
        )
