from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.repositories.product_repository import ProductRepository
from app.repositories.warehouse_repository import WarehouseRepository
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.inventory_transaction_repository import (
    InventoryTransactionRepository,
)

from app.services.product_service import ProductService
from app.services.warehouse_service import WarehouseService
from app.services.inventory_service import InventoryService
from app.services.inventory_transaction_service import (
    InventoryTransactionService,
)

def get_product_service(
    db: Session = Depends(get_db),
) -> ProductService:

    repository = ProductRepository(db)

    return ProductService(repository)

def get_warehouse_service(
    db: Session = Depends(get_db),
) -> WarehouseService:
    
    repository = WarehouseRepository(db)
    return WarehouseService(repository)

def get_inventory_service(
    db: Session = Depends(get_db),
) -> InventoryService:

    inventory_repository = InventoryRepository(db)

    product_repository = ProductRepository(db)

    warehouse_repository = WarehouseRepository(db)

    return InventoryService(
        inventory_repository=inventory_repository,
        product_repository=product_repository,
        warehouse_repository=warehouse_repository,
    )

def get_inventory_transaction_service(
    db: Session = Depends(get_db),
) -> InventoryTransactionService:

    inventory_repository = InventoryRepository(db)

    transaction_repository = InventoryTransactionRepository(db)

    return InventoryTransactionService(
        db=db,
        inventory_repository=inventory_repository,
        transaction_repository=transaction_repository,
    )