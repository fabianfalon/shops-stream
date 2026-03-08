"""
Interface Adapters: wiring de dependencias para FastAPI.

"""
from fastapi import Depends, Request

from src.application.event_publishers import UserEventPublisher
from src.application.use_cases import (
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from src.domain.repositories import UserRepository
from src.infrastructure.repositories import InMemoryUserRepository


def get_user_repository(request: Request) -> UserRepository:
    """Repositorio (adapter) compartido, creado en lifespan desde bootstrap."""
    return getattr(
        request.app.state,
        "user_repository",
        InMemoryUserRepository(),  # fallback tests sin lifespan
    )


def get_user_event_publisher(request: Request) -> UserEventPublisher | None:
    """Publisher de eventos (adapter), opcional si Kafka no está disponible."""
    return getattr(request.app.state, "user_event_publisher", None)


def get_create_user_use_case(
    repo: UserRepository = Depends(get_user_repository),
    event_publisher: UserEventPublisher | None = Depends(get_user_event_publisher),
) -> CreateUserUseCase:
    return CreateUserUseCase(repo, event_publisher=event_publisher)


def get_get_user_use_case(
    repo: UserRepository = Depends(get_user_repository),
) -> GetUserUseCase:
    return GetUserUseCase(repo)


def get_list_users_use_case(
    repo: UserRepository = Depends(get_user_repository),
) -> ListUsersUseCase:
    return ListUsersUseCase(repo)


def get_update_user_use_case(
    repo: UserRepository = Depends(get_user_repository),
    event_publisher: UserEventPublisher | None = Depends(get_user_event_publisher),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(repo, event_publisher=event_publisher)
