"""Fixtures compartidas para tests."""
import pytest
from uuid import uuid4

from src.domain.entities import User
from src.domain.repositories import UserRepository
from src.domain.value_objects import Email
from src.infrastructure.repositories import InMemoryUserRepository


@pytest.fixture
def user_repository() -> UserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def sample_user() -> User:
    from datetime import datetime
    from src.infrastructure.password import hash_password
    return User(
        id=uuid4(),
        email=Email("test@example.com"),
        full_name="Test User",
        password_hash=hash_password("testpass"),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
