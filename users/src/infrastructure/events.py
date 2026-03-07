"""Publicación de eventos a Kafka."""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from shared.events import UserCreatedEvent, UserUpdatedEvent
from src.config import settings

if TYPE_CHECKING:
    from shared.kafka import KafkaClient


async def publish_user_created(
    kafka: "KafkaClient | None",
    user_id: str,
    email: str,
    full_name: str,
) -> None:
    """Publica evento user.created."""
    if not kafka:
        return
    event = UserCreatedEvent(
        event_id=str(uuid.uuid4()),
        event_type="user.created",
        source=settings.app_name,
        user_id=user_id,
        email=email,
        full_name=full_name,
    )
    await kafka.publish(
        settings.kafka_topic_users,
        event.model_dump(mode="json"),
        key=user_id,
    )


async def publish_user_updated(
    kafka: "KafkaClient | None",
    user_id: str,
    email: str | None = None,
    full_name: str | None = None,
) -> None:
    """Publica evento user.updated."""
    if not kafka:
        return
    event = UserUpdatedEvent(
        event_id=str(uuid.uuid4()),
        event_type="user.updated",
        source=settings.app_name,
        user_id=user_id,
        email=email,
        full_name=full_name,
    )
    await kafka.publish(
        settings.kafka_topic_users,
        event.model_dump(mode="json"),
        key=user_id,
    )
