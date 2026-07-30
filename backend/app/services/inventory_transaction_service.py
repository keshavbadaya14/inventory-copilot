from sqlalchemy.orm import Session

from app.models.inventory_transaction import InventoryTransaction
from app.models.enums import TransactionType

from app.repositories.inventory_repository import (
    InventoryRepository,
)

from app.utils.pagination import create_pagination_info

from app.repositories.inventory_transaction_repository import (
    InventoryTransactionRepository,
)

from app.schemas.inventory_transaction import (
    InventoryTransactionCreate,
    InventoryTransactionResponse,
    InventoryTransactionCreateResponse
)
from app.schemas.common import PaginatedResponse, PaginationInfo

from app.exceptions.inventory import (
    InventoryNotFoundError,
)

from app.exceptions.inventory_transaction import (
    InsufficientStockError,
    InvalidTransactionError
)

class InventoryTransactionService:

    def __init__(
        self,
        db: Session,
        inventory_repository: InventoryRepository,
        transaction_repository: InventoryTransactionRepository,
    ):
        self.db = db
        self.inventory_repository = inventory_repository
        self.transaction_repository = transaction_repository

    def create_transaction(
        self,
        transaction_data: InventoryTransactionCreate,
    ) -> InventoryTransactionCreateResponse:
        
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

            return InventoryTransactionCreateResponse.model_validate(transaction)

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

        transactions = self.transaction_repository.get_by_inventory(
            inventory_id
        )

        return [

            InventoryTransactionResponse(

                id=row.id,

                transaction_type=row.transaction_type,

                product_id=row.product_id,
                product_name=row.product_name,
                sku=row.sku,

                warehouse_id=row.warehouse_id,
                warehouse_name=row.warehouse_name,

                quantity=row.quantity,

                remarks=row.remarks,

                created_at=row.created_at,

            )

            for row in transactions

        ]
    
    def get_transactions(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        transaction_type: TransactionType | None = None,
        warehouse_id: int | None = None,
    ) -> PaginatedResponse[InventoryTransactionResponse]:
        
        transactions = self.transaction_repository.get_transactions(
            page=page,
            page_size=page_size,
            sort=sort,
            search=search,
            transaction_type=transaction_type,
            warehouse_id=warehouse_id,
        )

        total_items = self.transaction_repository.count_transactions(
            search=search,
            transaction_type=transaction_type,
            warehouse_id=warehouse_id,
        )

        pagination = PaginationInfo(
            **create_pagination_info(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )
        )

        items = [

            InventoryTransactionResponse(

                id=row.id,

                transaction_type=row.transaction_type,

                product_id=row.product_id,
                product_name=row.product_name,
                sku=row.sku,

                warehouse_id=row.warehouse_id,
                warehouse_name=row.warehouse_name,

                quantity=row.quantity,

                remarks=row.remarks,

                created_at=row.created_at,

            )

            for row in transactions

        ]

        return PaginatedResponse[InventoryTransactionResponse](

            items=items,

            pagination=pagination,

        )