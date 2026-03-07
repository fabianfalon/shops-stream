"""Casos de uso del servicio users."""
from datetime import datetime
from uuid import UUID, uuid4

from src.application.event_publishers import UserEventPublisher
from src.domain.entities import User
from src.domain.repositories import UserRepository
from src.domain.value_objects import Email


class CreateUserUseCase:
    """Crea un nuevo usuario con password hasheado. Notifica user.created si se inyecta publisher."""

    def __init__(self, repository: UserRepository, event_publisher: UserEventPublisher | None = None):
        self._repo = repository
        self._events = event_publisher

    async def execute(self, email: str, full_name: str, password_hash: str) -> User:
        email_vo = Email(email)
        existing = await self._repo.get_by_email(email_vo.value)
        if existing:
            raise ValueError(f"User with email {email} already exists")
        now = datetime.utcnow()
        user = User(
            id=uuid4(),
            email=email_vo,
            full_name=full_name,
            password_hash=password_hash,
            created_at=now,
            updated_at=now,
        )
        user = await self._repo.save(user)
        if self._events:
            await self._events.publish_user_created(user)
        return user


class GetUserUseCase:
    """Obtiene un usuario por ID."""

    def __init__(self, repository: UserRepository):
        self._repo = repository

    async def execute(self, user_id: UUID) -> User | None:
        return await self._repo.get_by_id(user_id)


class ListUsersUseCase:
    """Lista todos los usuarios."""

    def __init__(self, repository: UserRepository):
        self._repo = repository

    async def execute(self) -> list[User]:
        return await self._repo.list_all()


class UpdateUserUseCase:
    """Actualiza un usuario existente. Notifica user.updated si se inyecta publisher."""

    def __init__(self, repository: UserRepository, event_publisher: UserEventPublisher | None = None):
        self._repo = repository
        self._events = event_publisher

    async def execute(
        self,
        user_id: UUID,
        full_name: str | None = None,
        email: str | None = None,
    ) -> User | None:
        user = await self._repo.get_by_id(user_id)
        if not user:
            return None
        user.update_profile(full_name=full_name, email=email)  # Email validado en entity
        user = await self._repo.save(user)
        if self._events:
            await self._events.publish_user_updated(user)
        return user
