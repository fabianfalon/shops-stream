"""Interfaces para publicar eventos de usuario. La aplicación decide cuándo; la infra implementa cómo."""
from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities import User


class UserEventPublisher(ABC):
    """Notificar eventos de usuario a otros contextos (ej. Kafka)."""

    @abstractmethod
    async def publish_user_created(self, user: User) -> None:
        ...

    @abstractmethod
    async def publish_user_updated(
        self,
        user: User,
        email: Optional[str] = None,
        full_name: Optional[str] = None,
    ) -> None:
        ...
