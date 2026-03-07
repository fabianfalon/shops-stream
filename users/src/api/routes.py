"""Rutas HTTP del servicio users."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request

from shared.auth import create_access_token
from src.api.dto import (
    CreateUserRequest,
    LoginRequest,
    LoginResponse,
    UpdateUserRequest,
    UserResponse,
)
from src.application.event_publishers import UserEventPublisher
from src.application.use_cases import (
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from src.config import settings
from src.domain.repositories import UserRepository
from src.infrastructure.password import hash_password, verify_password
from src.infrastructure.repositories import InMemoryUserRepository

router = APIRouter(prefix="/users", tags=["users"])
auth_router = APIRouter(prefix="/auth", tags=["auth"])


def get_user_repository(request: Request) -> UserRepository:
    """Usa el repositorio compartido (app.state) para que login vea los usuarios creados."""
    return getattr(request.app.state, "user_repository", InMemoryUserRepository())


def get_user_event_publisher(request: Request) -> UserEventPublisher | None:
    """Publisher de eventos de usuario (inyectado en lifespan). La aplicación decide cuándo publicar."""
    return getattr(request.app.state, "user_event_publisher", None)


@auth_router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    repo: UserRepository = Depends(get_user_repository),
):
    user = await repo.get_by_email(body.email)
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(
        payload={"sub": str(user.id), "email": user.email.value},
        secret=settings.jwt_secret,
        expiry_sec=settings.jwt_expiry_sec,
    )
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        user_id=str(user.id),
        email=user.email.value,
    )


@router.get("", response_model=list[UserResponse])
async def list_users(repo: UserRepository = Depends(get_user_repository)):
    use_case = ListUsersUseCase(repo)
    users = await use_case.execute()
    return [UserResponse.from_entity(u) for u in users]


@router.post("", response_model=UserResponse)
async def create_user(
    body: CreateUserRequest,
    repo: UserRepository = Depends(get_user_repository),
    event_publisher: UserEventPublisher | None = Depends(get_user_event_publisher),
):
    use_case = CreateUserUseCase(repo, event_publisher=event_publisher)
    try:
        password_hash = hash_password(body.password)
        user = await use_case.execute(
            email=body.email,
            full_name=body.full_name,
            password_hash=password_hash,
        )
        return UserResponse.from_entity(user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    repo: UserRepository = Depends(get_user_repository),
):
    use_case = GetUserUseCase(repo)
    user = await use_case.execute(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.from_entity(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    body: UpdateUserRequest,
    repo: UserRepository = Depends(get_user_repository),
    event_publisher: UserEventPublisher | None = Depends(get_user_event_publisher),
):
    use_case = UpdateUserUseCase(repo, event_publisher=event_publisher)
    user = await use_case.execute(
        user_id,
        full_name=body.full_name,
        email=body.email,
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.from_entity(user)
