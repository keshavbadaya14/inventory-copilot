from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.schemas.inventory_transaction import (
    InventoryTransactionCreate,
    InventoryTransactionResponse,
)

from app.services.inventory_transaction_service import (
    InventoryTransactionService,
)

router = APIRouter(
    prefix="/inventory-transactions",
    tags=["Inventory Transactions"],
)

# POST
@router.post(
    "",
    response_model=InventoryTransactionResponse,
    status_code=201,
)
def create_transaction(
    transaction: InventoryTransactionCreate,
    db: Session = Depends(get_db),
):

    service = InventoryTransactionService(db)

    return service.create_transaction(transaction)

# GET BY ID
@router.get(
    "/inventory/{inventory_id}",
    response_model=list[InventoryTransactionResponse],
)
def get_inventory_history(
    inventory_id: int,
    db: Session = Depends(get_db),
):

    service = InventoryTransactionService(db)

    return service.get_inventory_history(
        inventory_id
    )


