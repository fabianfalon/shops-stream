"""Adapter: publicación de eventos de órdenes a Kafka (implementa el port de aplicación)."""
import uuid
from typing import TYPE_CHECKING

from shared.observability import get_logger
from src.application.event_publishers import OrderEventPublisher
from src.config import settings
from src.domain.entities import Order

if TYPE_CHECKING:
    from shared.kafka import KafkaClient

logger = get_logger(__name__)


class KafkaOrderEventPublisher(OrderEventPublisher):
    """Implementa OrderEventPublisher enviando eventos a Kafka. No-op si Kafka no está disponible."""

    def __init__(self, kafka: "KafkaClient | None"):
        self._kafka = kafka

    async def publish_order_created(self, order: Order) -> None:
        if not self._kafka:
            return
        from shared.events import OrderCreatedEvent

        items = [
            {"product_id": str(i.product_id), "quantity": i.quantity, "unit_price": float(i.unit_price.amount)}
            for i in order.items
        ]
        event = OrderCreatedEvent(
            event_id=str(uuid.uuid4()),
            event_type="order.created",
            source=settings.app_name,
            order_id=str(order.id),
            user_id=str(order.user_id),
            items=items,
            total_amount=float(order.total_amount.amount),
            status=order.status.value,
        )
        await self._kafka.publish(
            settings.kafka_topic_orders,
            event.model_dump(mode="json"),
            key=str(order.id),
        )
        logger.info(
            "event_published",
            event_type="order.created",
            topic=settings.kafka_topic_orders,
            order_id=str(order.id),
            user_id=str(order.user_id),
            event_id=event.event_id,
        )

    async def publish_order_status_changed(
        self,
        order: Order,
        previous_status: str,
        items: list[dict] | None = None,
    ) -> None:
        if not self._kafka:
            return
        from shared.events import OrderStatusChangedEvent

        event = OrderStatusChangedEvent(
            event_id=str(uuid.uuid4()),
            event_type="order.status_changed",
            source=settings.app_name,
            order_id=str(order.id),
            previous_status=previous_status,
            new_status=order.status.value,
            user_id=str(order.user_id),
            items=items,
        )
        await self._kafka.publish(
            settings.kafka_topic_orders,
            event.model_dump(mode="json"),
            key=str(order.id),
        )
        logger.info(
            "event_published",
            event_type="order.status_changed",
            topic=settings.kafka_topic_orders,
            order_id=str(order.id),
            previous_status=previous_status,
            new_status=order.status.value,
            event_id=event.event_id,
        )
