"""Interfaces de repositorios (puertos)."""
from abc import ABC, abstractmethod
from uuid import UUID

from .entities import User


class UserRepository(ABC):
    """Contrato para persistencia de usuarios."""

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        ...

    @abstractmethod
    async def save(self, user: User) -> User:
        ...

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        ...

    @abstractmethod
    async def list_all(self) -> list[User]:
        ...
