from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.schemas.common import InventoryOption
from app.database.session import get_db

from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse,
)
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.warehouse_repository import WarehouseRepository

from app.schemas.common import PaginatedResponse

from app.services.inventory_service import InventoryService

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"],
)

# POST
@router.post(
    "/",
    response_model=InventoryResponse,
)
def create_inventory(
    inventory: InventoryCreate,
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    return service.create_inventory(
        inventory
    )

@router.get("/{inventory_id}")
@router.get(
    "/options",
    response_model=list[InventoryOption],
)
def get_inventory_options(
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    return service.get_inventory_options()

# GET BY ID
@router.get(
    "/{inventory_id}",
    response_model=InventoryResponse,
)
def get_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    return service.get_inventory_by_id(
        inventory_id
    )



# GET ALL
@router.get(
    "/",
    response_model=PaginatedResponse[InventoryResponse],
)
def get_inventory(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    sort: str | None = Query(default=None),
    search: str | None = Query(default=None),
    warehouse_id: int | None = Query(default=None),
    category: str | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    low_stock: bool | None = Query(default=None),
    out_of_stock: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    return service.get_inventory(
        page=page,
        page_size=page_size,
        sort=sort,
        search=search,
        warehouse_id=warehouse_id,
        category=category,
        is_active=is_active,
        low_stock=low_stock,
        out_of_stock=out_of_stock,
    )

# UPDATE
@router.put(
    "/{inventory_id}",
    response_model=InventoryResponse,
)
def update_inventory(
    inventory_id: int,
    inventory: InventoryUpdate,
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    return service.update_inventory(
        inventory_id,
        inventory,
    )

@router.delete(
    "/{inventory_id}",
    status_code=204,
)
def delete_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    product_repository = ProductRepository(db)
    warehouse_repository = WarehouseRepository(db)

    service = InventoryService(
        inventory_repository,
        product_repository,
        warehouse_repository,
    )

    service.delete_inventory(inventory_id)