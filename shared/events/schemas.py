"""
Schemas de eventos compartidos entre microservicios.
Formato simple para que sea fácil de entender y extender.
"""
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class EventBase(BaseModel):
    """Base para todos los eventos."""
    event_id: str
    event_type: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: str  # nombre del servicio que emitió el evento


# --- Eventos de Users ---
class UserCreatedEvent(EventBase):
    event_type: str = "user.created"
    user_id: str
    email: str
    full_name: str


class UserUpdatedEvent(EventBase):
    event_type: str = "user.updated"
    user_id: str
    email: Optional[str] = None
    full_name: Optional[str] = None


# --- Eventos de Orders ---
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


class OrderCreatedEvent(EventBase):
    event_type: str = "order.created"
    order_id: str
    user_id: str
    items: list[dict]  # [{"product_id": "...", "quantity": 2}]
    total_amount: float
    status: str = OrderStatus.PENDING.value


class OrderStatusChangedEvent(EventBase):
    event_type: str = "order.status_changed"
    order_id: str
    previous_status: str
    new_status: str
    user_id: str
    items: list[dict] | None = None  # Para cancelación: liberar stock


# --- Eventos de Inventory ---
class StockReservedEvent(EventBase):
    event_type: str = "inventory.stock_reserved"
    order_id: str
    product_id: str
    quantity: int
    reserved_at: datetime = Field(default_factory=datetime.utcnow)


class StockReleasedEvent(EventBase):
    event_type: str = "inventory.stock_released"
    order_id: str
    product_id: str
    quantity: int
