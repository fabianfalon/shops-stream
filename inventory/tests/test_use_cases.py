"""Tests de casos de uso - Inventory."""
import pytest
from uuid import uuid4
from src.application.use_cases import (
    CreateProductUseCase,
    GetProductUseCase,
    ReserveStockUseCase,
    ReleaseStockUseCase,
)


@pytest.mark.asyncio
async def test_create_product(product_repository):
    use_case = CreateProductUseCase(product_repository)
    product_id = uuid4()
    product = await use_case.execute(
        product_id=product_id,
        name="Laptop",
        sku="LAP-001",
        quantity_available=50,
    )
    assert product.name == "Laptop"
    assert product.quantity_available == 50
    assert product.quantity_reserved == 0


@pytest.mark.asyncio
async def test_reserve_stock(product_repository, sample_product):
    await product_repository.save(sample_product)
    use_case = ReserveStockUseCase(product_repository)
    updated = await use_case.execute(
        product_id=sample_product.id,
        quantity=10,
        order_id=uuid4(),
    )
    assert updated is not None
    assert updated.quantity_reserved == 10
    assert updated.quantity_free == 90


@pytest.mark.asyncio
async def test_reserve_stock_insufficient_fails(product_repository, sample_product):
    await product_repository.save(sample_product)
    use_case = ReserveStockUseCase(product_repository)
    with pytest.raises(ValueError, match="Cannot reserve"):
        await use_case.execute(
            product_id=sample_product.id,
            quantity=200,
            order_id=uuid4(),
        )


@pytest.mark.asyncio
async def test_release_stock(product_repository, sample_product):
    sample_product.quantity_reserved = 20
    await product_repository.save(sample_product)
    use_case = ReleaseStockUseCase(product_repository)
    updated = await use_case.execute(
        product_id=sample_product.id,
        quantity=5,
    )
    assert updated is not None
    assert updated.quantity_reserved == 15
