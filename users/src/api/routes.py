from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from shared.auth import create_access_token_rs256
from src.api.dependencies import (
    get_create_user_use_case,
    get_get_user_use_case,
    get_list_users_use_case,
    get_update_user_use_case,
    get_user_repository,
)
from src.api.dto import (
    CreateUserRequest,
    LoginRequest,
    LoginResponse,
    UpdateUserRequest,
    UserResponse,
)
from src.application.use_cases import (
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from src.config import settings
from src.domain.repositories import UserRepository
from src.infrastructure.password import hash_password, verify_password

router = APIRouter(prefix="/users", tags=["users"])
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    repo: UserRepository = Depends(get_user_repository),
):
    user = await repo.get_by_email(body.email)
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token_rs256(
        payload={"sub": str(user.id), "email": user.email.value},
        private_key_pem_or_path=settings.jwt_private_key_path,
        expiry_sec=settings.jwt_expiry_sec,
    )
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        user_id=str(user.id),
        email=user.email.value,
    )


@router.get("", response_model=list[UserResponse])
async def list_users(
    use_case: ListUsersUseCase = Depends(get_list_users_use_case),
):
    users = await use_case.execute()
    return [UserResponse.from_entity(u) for u in users]


@router.post("", response_model=UserResponse)
async def create_user(
    body: CreateUserRequest,
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
):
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
    use_case: GetUserUseCase = Depends(get_get_user_use_case),
):
    user = await use_case.execute(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.from_entity(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    body: UpdateUserRequest,
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
):
    user = await use_case.execute(
        user_id,
        full_name=body.full_name,
        email=body.email,
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.from_entity(user)
