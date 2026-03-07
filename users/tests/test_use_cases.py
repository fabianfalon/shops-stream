"""Tests de casos de uso - Users."""
import pytest
from src.application.use_cases import CreateUserUseCase, GetUserUseCase, UpdateUserUseCase


@pytest.mark.asyncio
async def test_create_user(user_repository):
    use_case = CreateUserUseCase(user_repository)
    user = await use_case.execute(
        email="nuevo@test.com",
        full_name="Nuevo Usuario",
        password_hash="$2b$12$dummy",
    )
    assert user.email.value == "nuevo@test.com"
    assert user.full_name == "Nuevo Usuario"
    assert user.id is not None


@pytest.mark.asyncio
async def test_create_user_duplicate_email_fails(user_repository):
    use_case = CreateUserUseCase(user_repository)
    await use_case.execute(email="dup@test.com", full_name="Uno", password_hash="$2b$12$dummy")
    with pytest.raises(ValueError, match="already exists"):
        await use_case.execute(email="dup@test.com", full_name="Dos", password_hash="$2b$12$dummy")


@pytest.mark.asyncio
async def test_get_user(user_repository, sample_user):
    await user_repository.save(sample_user)
    use_case = GetUserUseCase(user_repository)
    found = await use_case.execute(sample_user.id)
    assert found is not None
    assert found.id == sample_user.id
    assert found.email == sample_user.email


@pytest.mark.asyncio
async def test_get_user_not_found(user_repository):
    from uuid import UUID
    use_case = GetUserUseCase(user_repository)
    found = await use_case.execute(UUID("00000000-0000-0000-0000-000000000000"))
    assert found is None


@pytest.mark.asyncio
async def test_update_user(user_repository, sample_user):
    await user_repository.save(sample_user)
    use_case = UpdateUserUseCase(user_repository)
    updated = await use_case.execute(sample_user.id, full_name="Nombre Actualizado")
    assert updated is not None
    assert updated.full_name == "Nombre Actualizado"
