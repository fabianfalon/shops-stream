"""Tests de casos de uso - Orders."""
import pytest
from uuid import uuid4
from src.application.use_cases import CreateOrderUseCase, GetOrderUseCase, ConfirmOrderUseCase, CancelOrderUseCase
from src.domain.entities import OrderStatus


@pytest.mark.asyncio
async def test_create_order(order_repository):
    use_case = CreateOrderUseCase(order_repository)
    user_id = uuid4()
    items = [
        {"product_id": str(uuid4()), "quantity": 2, "unit_price": 10.5},
    ]
    order = await use_case.execute(user_id=user_id, items=items)
    assert order.user_id == user_id
    assert order.status == OrderStatus.PENDING
    assert float(order.total_amount.amount) == 21.0
    assert len(order.items) == 1


@pytest.mark.asyncio
async def test_confirm_order(order_repository):
    user_id = uuid4()
    create = CreateOrderUseCase(order_repository)
    order = await create.execute(user_id=user_id, items=[{"product_id": str(uuid4()), "quantity": 1, "unit_price": 5.0}])
    confirm = ConfirmOrderUseCase(order_repository)
    updated = await confirm.execute(order.id, actor_id=user_id)
    assert updated is not None
    assert updated.status == OrderStatus.CONFIRMED


@pytest.mark.asyncio
async def test_cancel_order(order_repository):
    user_id = uuid4()
    create = CreateOrderUseCase(order_repository)
    order = await create.execute(user_id=user_id, items=[{"product_id": str(uuid4()), "quantity": 1, "unit_price": 5.0}])
    cancel = CancelOrderUseCase(order_repository)
    updated = await cancel.execute(order.id, actor_id=user_id)
    assert updated is not None
    assert updated.status == OrderStatus.CANCELLED
