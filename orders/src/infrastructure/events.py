"""Publicación de eventos de órdenes a Kafka."""
import uuid
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.kafka import KafkaClient

from src.config import settings


async def publish_order_created(
    kafka: "KafkaClient | None",
    order_id: str,
    user_id: str,
    items: list[dict],
    total_amount: float,
) -> None:
    if not kafka:
        return
    from shared.events import OrderCreatedEvent

    event = OrderCreatedEvent(
        event_id=str(uuid.uuid4()),
        event_type="order.created",
        source=settings.app_name,
        order_id=order_id,
        user_id=user_id,
        items=items,
        total_amount=total_amount,
        status="pending",
    )
    await kafka.publish(
        settings.kafka_topic_orders,
        event.model_dump(mode="json"),
        key=order_id,
    )


async def publish_order_status_changed(
    kafka: "KafkaClient | None",
    order_id: str,
    previous_status: str,
    new_status: str,
    user_id: str,
    items: list[dict] | None = None,
) -> None:
    if not kafka:
        return
    from shared.events import OrderStatusChangedEvent

    event = OrderStatusChangedEvent(
        event_id=str(uuid.uuid4()),
        event_type="order.status_changed",
        source=settings.app_name,
        order_id=order_id,
        previous_status=previous_status,
        new_status=new_status,
        user_id=user_id,
        items=items,
    )
    await kafka.publish(
        settings.kafka_topic_orders,
        event.model_dump(mode="json"),
        key=order_id,
    )
