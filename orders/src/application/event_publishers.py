"""Interfaces para publicar eventos de órdenes. La aplicación decide cuándo; la infra implementa cómo."""
from abc import ABC, abstractmethod

from src.domain.entities import Order


class OrderEventPublisher(ABC):
    """Notificar eventos de orden a otros contextos (ej. Kafka)."""

    @abstractmethod
    async def publish_order_created(self, order: Order) -> None:
        ...

    @abstractmethod
    async def publish_order_status_changed(
        self,
        order: Order,
        previous_status: str,
        items: list[dict] | None = None,
    ) -> None:
        ...
