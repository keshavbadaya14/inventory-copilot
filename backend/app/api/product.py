from fastapi import APIRouter, Depends, Query

from app.schemas.common import SelectOption

from app.dependencies import get_product_service

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate
)

from app.services.product_service import ProductService

from app.schemas.common import PaginatedResponse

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
    response_model=PaginatedResponse[ProductResponse],
)
def get_products(

    page: int = Query(
        default=1,
        ge=1,
        description="Page number",
    ),

    page_size: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Items per page",
    ),

    sort: str | None = Query(
        default=None,
        description="Sort field. Prefix with '-' for descending order.",
    ),

    search: str | None = Query(
        default=None,
        description="Search by name, SKU or description.",
    ),

    category: str | None = Query(
        default=None,
        description="Filter by category",
    ),

    is_active: bool | None = Query(
        default=None,
        description="Filter by active status",
    ),

    service: ProductService = Depends(
        get_product_service
    ),

):
    return service.get_products(

        page=page,

        page_size=page_size,

        sort=sort,

        search=search,

        category=category,
        
        is_active=is_active,
    )

@router.get(
    "/options",
    response_model=list[SelectOption],
)
def get_product_options(
    service: ProductService = Depends(
        get_product_service
    ),
):

    return service.get_product_options()

# GET CATEGORIES
@router.get(
    "/categories",
    response_model=list[str],
)
def get_categories(
    service: ProductService = Depends(get_product_service),
):

    return service.get_categories()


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

# UPDATE
@router.put(
    "/{product_id}",
    response_model=ProductResponse,
)
def update_product(
    product_id: int,
    product: ProductUpdate,
    service: ProductService = Depends(get_product_service),
):
    return service.update_product(
        product_id,
        product,
    )

# DELETE
@router.delete(
    "/{product_id}",
    status_code=204,
)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):

    service.delete_product(product_id)

# TOGGLE STATUS
@router.patch(
    "/{product_id}/status",
    response_model=ProductResponse,
)
def toggle_product_status(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):

    return service.toggle_product_status(product_id)

