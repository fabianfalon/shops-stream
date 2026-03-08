"""
Composition root (Frameworks & Drivers - Clean Architecture).

Único lugar que conoce las implementaciones concretas de los puertos (adapters).
El dominio y los use cases solo dependen de las interfaces (UserRepository).
"""
from src.config import Settings
from src.domain.repositories import UserRepository
from src.infrastructure.repositories import InMemoryUserRepository


def create_user_repository(settings: Settings) -> UserRepository:
    """
    Factory del puerto UserRepository según configuración.

    Al añadir Postgres: crear PostgresUserRepository(pool) en lifespan y
    devolverlo cuando settings.repository_backend == "postgres".
    """
    if settings.repository_backend == "memory":
        return InMemoryUserRepository()
    # when adding: if settings.repository_backend == "postgres": return PostgresUserRepository(pool)
    # when adding: if settings.repository_backend == "mongo": return MongoUserRepository(client)
    # fail fast instead of silently defaulting to memory
    raise ValueError(f"Unsupported repository_backend: {settings.repository_backend!r}")
