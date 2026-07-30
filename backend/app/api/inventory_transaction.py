from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.models.enums import TransactionType
from app.schemas.common import PaginatedResponse
from app.database.session import get_db

from app.schemas.inventory_transaction import (
    InventoryTransactionCreate,
    InventoryTransactionResponse,
)

from app.repositories.inventory_repository import InventoryRepository
from app.repositories.inventory_transaction_repository import InventoryTransactionRepository

from app.services.inventory_transaction_service import (
    InventoryTransactionService,
)
from app.schemas.inventory_transaction import (
    InventoryTransactionCreateResponse
)

router = APIRouter(
    prefix="/inventory-transactions",
    tags=["Inventory Transactions"],
)

# POST
@router.post(
    "",
    response_model=InventoryTransactionCreateResponse,
    status_code=201,
)
def create_transaction(
    transaction: InventoryTransactionCreate,
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    transaction_repository = InventoryTransactionRepository(db)

    service = InventoryTransactionService(
        db,
        inventory_repository,
        transaction_repository,
    )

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

    inventory_repository = InventoryRepository(db)
    transaction_repository = InventoryTransactionRepository(db)

    service = InventoryTransactionService(
        db,
        inventory_repository,
        transaction_repository,
    )

    return service.get_inventory_history(
        inventory_id
    )

# GET ALL

@router.get(
    "",
    response_model=PaginatedResponse[InventoryTransactionResponse],
)

def get_transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    sort: str | None = Query(default=None),
    search: str | None = Query(default=None),
    transaction_type: TransactionType | None = Query(default=None),
    warehouse_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):

    inventory_repository = InventoryRepository(db)
    transaction_repository = InventoryTransactionRepository(db)

    service = InventoryTransactionService(
        db,
        inventory_repository,
        transaction_repository,
    )

    return service.get_transactions(
        page=page,
        page_size=page_size,
        sort=sort,
        search=search,
        transaction_type=transaction_type,
        warehouse_id=warehouse_id,
    )

