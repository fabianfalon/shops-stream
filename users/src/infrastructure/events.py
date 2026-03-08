"""Adapter: publicación de eventos de usuario a Kafka (implementa el port de aplicación)."""
import uuid
from typing import TYPE_CHECKING

from shared.events import UserCreatedEvent, UserUpdatedEvent
from shared.observability import get_logger
from src.application.event_publishers import UserEventPublisher
from src.config import settings
from src.domain.entities import User

if TYPE_CHECKING:
    from shared.kafka import KafkaClient

logger = get_logger(__name__)


class KafkaUserEventPublisher(UserEventPublisher):
    """Implementa UserEventPublisher enviando eventos a Kafka. No-op si Kafka no está disponible."""

    def __init__(self, kafka: "KafkaClient | None"):
        self._kafka = kafka

    async def publish_user_created(self, user: User) -> None:
        if not self._kafka:
            return
        event = UserCreatedEvent(
            event_id=str(uuid.uuid4()),
            event_type="user.created",
            source=settings.app_name,
            user_id=str(user.id),
            email=user.email.value,
            full_name=user.full_name,
        )
        await self._kafka.publish(
            settings.kafka_topic_users,
            event.model_dump(mode="json"),
            key=str(user.id),
        )
        logger.info(
            "event_published",
            event_type="user.created",
            topic=settings.kafka_topic_users,
            user_id=str(user.id),
            event_id=event.event_id,
        )

    async def publish_user_updated(
        self,
        user: User,
        email: str | None = None,
        full_name: str | None = None,
    ) -> None:
        if not self._kafka:
            return
        event = UserUpdatedEvent(
            event_id=str(uuid.uuid4()),
            event_type="user.updated",
            source=settings.app_name,
            user_id=str(user.id),
            email=email or user.email.value,
            full_name=full_name or user.full_name,
        )
        await self._kafka.publish(
            settings.kafka_topic_users,
            event.model_dump(mode="json"),
            key=str(user.id),
        )
        logger.info(
            "event_published",
            event_type="user.updated",
            topic=settings.kafka_topic_users,
            user_id=str(user.id),
            event_id=event.event_id,
        )
