from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse,
)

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

    service = InventoryService(db)

    return service.create_inventory(
        inventory
    )

# GET BY ID
@router.get(
    "/{inventory_id}",
    response_model=InventoryResponse,
)
def get_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
):

    service = InventoryService(db)

    return service.get_inventory(
        inventory_id
    )

# GET ALL
@router.get(
    "/",
    response_model=list[InventoryResponse],
)
def list_inventory(
    db: Session = Depends(get_db),
):

    service = InventoryService(db)

    return service.list_inventory()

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

    service = InventoryService(db)

    return service.update_inventory(
        inventory_id,
        inventory,
    )