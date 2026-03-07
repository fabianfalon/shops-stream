"""Casos de uso del servicio orders."""
from datetime import datetime
from uuid import UUID, uuid4

from src.application.exceptions import OrderAccessDenied
from src.domain.entities import Order, OrderItem, OrderStatus
from src.domain.repositories import OrderRepository


class CreateOrderUseCase:
    """Crea una nueva orden en estado PENDING."""

    def __init__(self, repository: OrderRepository):
        self._repo = repository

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
                unit_price=float(it["unit_price"]),
            )
            for it in items
        ]
        total = sum(i.subtotal for i in order_items)
        order = Order(
            id=order_id,
            user_id=user_id,
            items=order_items,
            status=OrderStatus.PENDING,
            total_amount=total,
            created_at=now,
            updated_at=now,
        )
        return await self._repo.save(order)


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
    """Confirma una orden (cambia PENDING -> CONFIRMED). Requiere actor_id dueño de la orden."""

    def __init__(self, repository: OrderRepository):
        self._repo = repository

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
        return await self._repo.save(order)


class CancelOrderUseCase:
    """Cancela una orden. Requiere actor_id dueño de la orden."""

    def __init__(self, repository: OrderRepository):
        self._repo = repository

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
        order.cancel()
        return await self._repo.save(order)
