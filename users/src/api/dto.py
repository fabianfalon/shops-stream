"""DTOs para la API."""
from pydantic import BaseModel, EmailStr


class CreateUserRequest(BaseModel):
    email: EmailStr
    full_name: str
    password: str  # mínimo 8 caracteres en validación si se desea


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str


class UpdateUserRequest(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    created_at: str
    updated_at: str

    @classmethod
    def from_entity(cls, user) -> "UserResponse":
        return cls(
            id=str(user.id),
            email=user.email.value,
            full_name=user.full_name,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat(),
        )
