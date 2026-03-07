"""Casos de uso del servicio orders."""
from datetime import datetime
from uuid import UUID, uuid4

from src.application.event_publishers import OrderEventPublisher
from src.application.exceptions import OrderAccessDenied
from src.domain.entities import Order, OrderItem, OrderStatus
from src.domain.repositories import OrderRepository
from src.domain.value_objects import Money


class CreateOrderUseCase:
    """Crea una nueva orden en estado PENDING. Notifica order.created si se inyecta publisher."""

    def __init__(self, repository: OrderRepository, event_publisher: OrderEventPublisher | None = None):
        self._repo = repository
        self._events = event_publisher

    async def execute(
        self,
        user_id: UUID,
        items: list[dict],
    ) -> Order:
        """items: [{"product_id": "uuid", "quantity": 2, "unit_price": 10.5}]"""
        order_id = uuid4()
        now = datetime.utcnow()
        order_items = [
            OrderItem(
                product_id=UUID(str(it["product_id"])),
                quantity=it["quantity"],
                unit_price=Money(float(it["unit_price"])),
            )
            for it in items
        ]
        total = sum((i.subtotal for i in order_items), start=Money.zero())
        order = Order(
            id=order_id,
            user_id=user_id,
            items=order_items,
            status=OrderStatus.PENDING,
            total_amount=total,
            created_at=now,
            updated_at=now,
        )
        order = await self._repo.save(order)
        if self._events:
            await self._events.publish_order_created(order)
        return order


class GetOrderUseCase:
    """Obtiene una orden por ID. Si actor_id se indica, valida que la orden pertenezca al actor."""

    def __init__(self, repository: OrderRepository):
        self._repo = repository

    async def execute(
        self,
        order_id: UUID,
        actor_id: UUID | None = None,
    ) -> Order | None:
        order = await self._repo.get_by_id(order_id)
        if not order:
            return None
        if actor_id is not None and order.user_id != actor_id:
            raise OrderAccessDenied("Not allowed to access this order")
        return order


class ListOrdersUseCase:
    """Lista todas las órdenes."""

    def __init__(self, repository: OrderRepository):
        self._repo = repository

    async def execute(self) -> list[Order]:
        return await self._repo.list_all()


class ConfirmOrderUseCase:
    """Confirma una orden (cambia PENDING -> CONFIRMED). Notifica order.status_changed si se inyecta publisher."""

    def __init__(self, repository: OrderRepository, event_publisher: OrderEventPublisher | None = None):
        self._repo = repository
        self._events = event_publisher

    async def execute(
        self,
        order_id: UUID,
        actor_id: UUID,
    ) -> Order | None:
        order = await self._repo.get_by_id(order_id)
        if not order:
            return None
        if order.user_id != actor_id:
            raise OrderAccessDenied("Not allowed to access this order")
        order.confirm()
        order = await self._repo.save(order)
        if self._events:
            await self._events.publish_order_status_changed(order, previous_status=OrderStatus.PENDING.value)
        return order


class CancelOrderUseCase:
    """Cancela una orden. Notifica order.status_changed (cancelled) si se inyecta publisher."""

    def __init__(self, repository: OrderRepository, event_publisher: OrderEventPublisher | None = None):
        self._repo = repository
        self._events = event_publisher

    async def execute(
        self,
        order_id: UUID,
        actor_id: UUID,
    ) -> Order | None:
        order = await self._repo.get_by_id(order_id)
        if not order:
            return None
        if order.user_id != actor_id:
            raise OrderAccessDenied("Not allowed to access this order")
        previous_status = order.status.value
        order.cancel()
        order = await self._repo.save(order)
        if self._events:
            items = [{"product_id": str(i.product_id), "quantity": i.quantity} for i in order.items]
            await self._events.publish_order_status_changed(order, previous_status=previous_status, items=items)
        return order
