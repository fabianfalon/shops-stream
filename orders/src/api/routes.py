"""Rutas HTTP del servicio orders."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request

from src.api.auth import get_current_user_id
from src.api.dto import CreateOrderRequest, OrderResponse
from src.application.event_publishers import OrderEventPublisher
from src.application.exceptions import OrderAccessDenied
from src.application.use_cases import (
    CancelOrderUseCase,
    ConfirmOrderUseCase,
    CreateOrderUseCase,
    GetOrderUseCase,
    ListOrdersUseCase,
)
from src.domain.repositories import OrderRepository
from src.infrastructure.repositories import InMemoryOrderRepository


def get_order_repository(request: Request) -> OrderRepository:
    """Usa el repositorio compartido (app.state) para que las órdenes persistan entre requests."""
    return getattr(request.app.state, "order_repository", InMemoryOrderRepository())


def get_order_event_publisher(request: Request) -> OrderEventPublisher | None:
    """Publisher de eventos de órdenes (inyectado en lifespan). La aplicación decide cuándo publicar."""
    return getattr(request.app.state, "order_event_publisher", None)


router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=list[OrderResponse])
async def list_orders(repo: OrderRepository = Depends(get_order_repository)):
    use_case = ListOrdersUseCase(repo)
    orders = await use_case.execute()
    return [OrderResponse.from_entity(o) for o in orders]


@router.post("", response_model=OrderResponse)
async def create_order(
    body: CreateOrderRequest,
    user_id: UUID = Depends(get_current_user_id),
    repo: OrderRepository = Depends(get_order_repository),
    event_publisher: OrderEventPublisher | None = Depends(get_order_event_publisher),
):
    use_case = CreateOrderUseCase(repo, event_publisher=event_publisher)
    items = [
        {"product_id": str(i.product_id), "quantity": i.quantity, "unit_price": i.unit_price}
        for i in body.items
    ]
    order = await use_case.execute(user_id=user_id, items=items)
    return OrderResponse.from_entity(order)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    repo: OrderRepository = Depends(get_order_repository),
):
    use_case = GetOrderUseCase(repo)
    try:
        order = await use_case.execute(order_id, actor_id=user_id)
    except OrderAccessDenied as e:
        raise HTTPException(status_code=403, detail=str(e))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.from_entity(order)


@router.post("/{order_id}/confirm", response_model=OrderResponse)
async def confirm_order(
    order_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    repo: OrderRepository = Depends(get_order_repository),
    event_publisher: OrderEventPublisher | None = Depends(get_order_event_publisher),
):
    use_case = ConfirmOrderUseCase(repo, event_publisher=event_publisher)
    try:
        order = await use_case.execute(order_id, actor_id=user_id)
    except OrderAccessDenied as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.from_entity(order)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    repo: OrderRepository = Depends(get_order_repository),
    event_publisher: OrderEventPublisher | None = Depends(get_order_event_publisher),
):
    use_case = CancelOrderUseCase(repo, event_publisher=event_publisher)
    try:
        order = await use_case.execute(order_id, actor_id=user_id)
    except OrderAccessDenied as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.from_entity(order)
