"""Rutas HTTP del servicio inventory."""
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Depends, Request

from src.domain.entities import Product
from src.api.dto import CreateProductRequest, ProductResponse
from src.application.use_cases import GetProductUseCase, ListProductsUseCase, CreateProductUseCase
from src.domain.repositories import ProductRepository
from src.infrastructure.repositories import InMemoryProductRepository


def get_product_repository(request: Request) -> ProductRepository:
    """Usa el mismo repositorio que el consumer Kafka (app.state)."""
    return getattr(
        request.app.state,
        "product_repository",
        InMemoryProductRepository(),
    )


router = APIRouter(prefix="/products", tags=["inventory"])


@router.get("", response_model=list[ProductResponse])
async def list_products(
    repo: ProductRepository = Depends(get_product_repository),
):
    use_case = ListProductsUseCase(repo)
    products = await use_case.execute()
    return [ProductResponse.from_entity(p) for p in products]


@router.post("", response_model=ProductResponse)
async def create_product(
    body: CreateProductRequest,
    repo: ProductRepository = Depends(get_product_repository),
):
    use_case = CreateProductUseCase(repo)
    product = await use_case.execute(
        product_id=uuid4(),
        name=body.name,
        sku=body.sku,
        quantity_available=body.quantity_available,
    )
    return ProductResponse.from_entity(product)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    repo: ProductRepository = Depends(get_product_repository),
):
    use_case = GetProductUseCase(repo)
    product = await use_case.execute(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse.from_entity(product)
