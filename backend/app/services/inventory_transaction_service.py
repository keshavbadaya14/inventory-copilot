from sqlalchemy.orm import Session

from app.models.inventory_transaction import InventoryTransaction
from app.models.enums import TransactionType

from app.repositories.inventory_repository import (
    InventoryRepository,
)

from app.repositories.inventory_transaction_repository import (
    InventoryTransactionRepository,
)

from app.schemas.inventory_transaction import (
    InventoryTransactionCreate,
)

from app.exceptions.inventory import (
    InventoryNotFoundError,
)

from app.exceptions.inventory_transaction import (
    InsufficientStockError,
    InvalidTransactionError
)

class InventoryTransactionService:

    def __init__(self, db: Session):

        self.db = db

        self.inventory_repository = InventoryRepository(db)

        self.transaction_repository = InventoryTransactionRepository(db)

    def create_transaction(
        self,
        transaction_data: InventoryTransactionCreate,
    ) -> InventoryTransaction:
        
        inventory = self.inventory_repository.get_by_id(
            transaction_data.inventory_id
        )

        if inventory is None:
            raise InventoryNotFoundError(
                transaction_data.inventory_id
            )
        
        if transaction_data.transaction_type in [
            TransactionType.PURCHASE,
            TransactionType.RETURN,
            TransactionType.TRANSFER_IN,
            TransactionType.INITIAL_STOCK,
        ]:
            inventory.quantity += transaction_data.quantity

        elif transaction_data.transaction_type in [
            TransactionType.SALE,
            TransactionType.DAMAGE,
            TransactionType.TRANSFER_OUT,
        ]:
            inventory.quantity -= transaction_data.quantity

        else:
            raise InvalidTransactionError(
                transaction_data.transaction_type
            )

        if inventory.quantity < 0:
            raise InsufficientStockError(
                available=inventory.quantity + transaction_data.quantity,
                requested=transaction_data.quantity,
            )
        
        inventory.available_quantity = (
            inventory.quantity
            - inventory.reserved_quantity
        )

        transaction = InventoryTransaction(
            inventory_id=transaction_data.inventory_id,
            transaction_type=transaction_data.transaction_type,
            quantity=transaction_data.quantity,
            remarks=transaction_data.remarks,
        )

        try:

            self.db.add(transaction)

            self.db.commit()

            self.db.refresh(transaction)

            return transaction

        except Exception:

            self.db.rollback()

            raise

    def get_inventory_history(
        self,
        inventory_id: int,
    ):

        inventory = self.inventory_repository.get_by_id(
            inventory_id
        )

        if inventory is None:
            raise InventoryNotFoundError(
                inventory_id
            )

        return self.transaction_repository.get_by_inventory(
            inventory_id
        )