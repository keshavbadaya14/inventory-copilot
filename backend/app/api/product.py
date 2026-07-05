from fastapi import APIRouter, Depends

from app.dependencies import get_product_service

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
)

from app.services.product_service import ProductService

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

# POST
@router.post(
    "",
    response_model=ProductResponse,
)
def create_product(
    product: ProductCreate,
    service: ProductService = Depends(get_product_service),
):

    return service.create_product(product)

# GET ALL
@router.get(
    "",
    response_model=list[ProductResponse],
)
def get_products(
    service: ProductService = Depends(get_product_service),
):

    return service.list_products()


# GET BY ID
@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):

    return service.get_product(product_id)