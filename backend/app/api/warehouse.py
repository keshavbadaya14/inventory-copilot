from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.warehouse import (
    WarehouseCreate,
    WarehouseResponse,
)
from app.services.warehouse_service import WarehouseService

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
    db: Session = Depends(get_db),
):
    service = WarehouseService(db)

    return service.create_warehouse(warehouse)

# GET ALL
@router.get(
    "",
    response_model=list[WarehouseResponse],
)
def list_warehouses(
    db: Session = Depends(get_db),
):
    service = WarehouseService(db)

    return service.list_warehouses()

# GET BY ID
@router.get(
    "/{warehouse_id}",
    response_model=WarehouseResponse,
)
def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
):
    service = WarehouseService(db)

    return service.get_warehouse(warehouse_id)