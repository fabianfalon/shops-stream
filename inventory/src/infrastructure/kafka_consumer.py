"""
Consumidor de eventos Kafka para la capa de aplicación de inventario.
Siguiendo principios DDD, coordina entre infraestructura (Kafka) y aplicación (handlers).
Logs estructurados para Loki (event_type, order_id, event_id).
"""
from typing import Any

from shared.kafka import KafkaClient
from shared.observability import get_logger

from src.domain.repositories import ProductRepository

from .event_handlers import setup_event_handlers

logger = get_logger(__name__)


class InventoryEventConsumer:
    """Consumidor de eventos para el dominio de inventario."""

    def __init__(
        self,
        kafka_client: KafkaClient,
        topic: str,
        group_id: str,
        repo: ProductRepository,
    ):
        self.kafka_client = kafka_client
        self.topic = topic
        self.group_id = group_id
        self.repo = repo
        self.event_handlers: dict[str, Any] | None = None

    async def setup(self) -> None:
        """Configura los handlers de eventos."""
        self.event_handlers = await setup_event_handlers(self.repo)

    async def start_consuming(self) -> None:
        """Inicia el consumo de eventos de Kafka."""
        if self.event_handlers is None:
            await self.setup()
        try:
            topics = [self.topic]
            logger.info("Iniciando consumo de eventos en topics: %s", topics)
            await self.kafka_client.consume_events_async(
                topics,
                self.group_id,
                self._event_handler,
            )
        except Exception as e:
            logger.error("Error consumiendo eventos de Kafka: %s", e)
            raise

    async def _event_handler(self, event_data: dict[str, Any]) -> None:
        """Handler genérico: despacha por event_type al handler registrado. Log estructurado para Loki."""
        try:
            event_type = event_data.get("event_type")
            order_id = event_data.get("order_id")
            event_id = event_data.get("event_id")
            logger.info(
                "event_consumed",
                event_type=event_type,
                order_id=order_id,
                event_id=event_id,
                new_status=event_data.get("new_status"),
            )

            # Clave compuesta para order.status_changed cuando es cancelación
            handler_key = event_type
            if event_type == "order.status_changed" and event_data.get("new_status") == "cancelled":
                handler_key = "order.status_changed:cancelled"

            handler = self.event_handlers.get(handler_key) if self.event_handlers else None

            if handler:
                await handler(event_data)
                logger.info("event_handled", handler_key=handler_key, event_type=event_type, order_id=order_id)
            else:
                logger.debug("no_handler_for_event", event_type=event_type)

        except Exception as e:
            logger.exception(
                "event_processing_error",
                event_type=event_data.get("event_type"),
                order_id=event_data.get("order_id"),
                error=str(e),
            )


async def create_inventory_event_consumer(
    kafka_client: KafkaClient,
    topic: str,
    group_id: str,
    repo: ProductRepository,
) -> InventoryEventConsumer:
    """Factory para crear el consumidor de eventos de inventario."""
    consumer = InventoryEventConsumer(kafka_client, topic, group_id, repo)
    await consumer.setup()
    return consumer
