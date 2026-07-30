from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.orm import Session
from app.dependencies import get_warehouse_service
from app.database.session import get_db
from app.schemas.warehouse import (
    WarehouseCreate,
    WarehouseResponse,
)
from app.services.warehouse_service import WarehouseService
from app.schemas.common import PaginatedResponse, SelectOption

router = APIRouter(
    prefix="/warehouses",
    tags=["Warehouses"],
)


# POST
@router.post(
    "",
    response_model=WarehouseResponse,
    status_code=201,
)
def create_warehouse(
    warehouse: WarehouseCreate,
    service: WarehouseService = Depends(
        get_warehouse_service
    )
):

    return service.create_warehouse(warehouse)


# GET ALL
@router.get(
    "",
    response_model=PaginatedResponse[WarehouseResponse],
)
def get_warehouses(
    page: int = Query(
        default=1,
        ge=1,
    ),
    page_size: int = Query(
        default=10,
        ge=1,
        le=100,
    ),
    sort: str | None = Query(
        default=None,
        description="Sort by field. Prefix with '-' for descending.",
    ),
    search: str | None = Query(
        default=None,
        description="Search by warehouse name or city.",
    ),
    city: str | None = Query(
        default=None,
        description="Filter by city.",
    ),
    is_active: bool | None = Query(
        default=None,
        description="Filter by active status.",
    ),
    service: WarehouseService = Depends(
        get_warehouse_service
    ),
):
    

    return service.get_warehouses(
        page=page,
        page_size=page_size,
        sort=sort,
        search=search,
        city=city,
        is_active=is_active,
    )

@router.get(
    "/options",
    response_model=list[SelectOption],
)
def get_warehouse_options(
    service: WarehouseService = Depends(
        get_warehouse_service
    ),
):

    return service.get_warehouse_options()

# GET BY ID
@router.get(
    "/{warehouse_id}",
    response_model=WarehouseResponse,
)
def get_warehouse(
    warehouse_id: int,
    service: WarehouseService = Depends(
        get_warehouse_service
    )
):

    return service.get_warehouse(warehouse_id)

# DELETE WAREHOUSE
@router.delete(
    "/{warehouse_id}",
    status_code=204,
)
def delete_warehouse(
    warehouse_id: int,
    service: WarehouseService = Depends(
        get_warehouse_service
    ),
):

    service.delete_warehouse(warehouse_id)

# UPDATE STATUS OF WAREHOUSE
@router.patch(
    "/{warehouse_id}/status",
    response_model=WarehouseResponse,
)
def update_warehouse_status(
    warehouse_id: int,
    is_active: bool = Body(..., embed=True),
    service: WarehouseService = Depends(
        get_warehouse_service,
    ),
):

    return service.set_warehouse_status(
        warehouse_id,
        is_active,
    )

