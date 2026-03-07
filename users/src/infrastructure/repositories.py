"""Repositorio en memoria."""
from uuid import UUID

from src.domain.entities import User
from src.domain.repositories import UserRepository


class InMemoryUserRepository(UserRepository):
    """Repositorio en memoria."""

    def __init__(self):
        self._store: dict[UUID, User] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._store.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        for u in self._store.values():
            if u.email.value == email:
                return u
        return None

    async def save(self, user: User) -> User:
        self._store[user.id] = user
        return user

    async def delete(self, user_id: UUID) -> bool:
        if user_id in self._store:
            del self._store[user_id]
            return True
        return False

    async def list_all(self) -> list[User]:
        return list(self._store.values())
