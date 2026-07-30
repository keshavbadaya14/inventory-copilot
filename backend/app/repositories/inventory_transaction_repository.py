from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.inventory_transaction import InventoryTransaction
from app.repositories.base_repository import BaseRepository

from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse

from app.utils.search import apply_search
from app.utils.filtering import apply_filters
from app.utils.sorting import apply_sorting
from app.utils.pagination import paginate

class InventoryTransactionRepository(
    BaseRepository[InventoryTransaction]
):

    def __init__(
        self,
        db: Session,
    ):
        super().__init__(
            InventoryTransaction,
            db,
        )

    def get_by_inventory(
        self,
        inventory_id: int,
    ):

        statement = (

            select(

                InventoryTransaction.id,

                InventoryTransaction.transaction_type,

                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                InventoryTransaction.quantity,

                InventoryTransaction.remarks,

                InventoryTransaction.created_at,

            )

            .select_from(InventoryTransaction)

            .join(
                Inventory,
                InventoryTransaction.inventory_id == Inventory.id,
            )

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

            .where(
                InventoryTransaction.inventory_id == inventory_id
            )

            .order_by(
                InventoryTransaction.created_at.desc()
            )

        )

        return self.db.execute(statement).all()
    
    def _build_transaction_query(
        self,
        statement,
        search: str | None = None,
        transaction_type: str | None = None,
        warehouse_id: int | None = None,
    ):
        
        statement = apply_search(

            statement,

            search,

            Product.name,
            Product.sku,
            Warehouse.name,

        )

        statement = apply_filters(

            statement,

            transaction_type=(
                transaction_type,
                InventoryTransaction.transaction_type,
            ),

            warehouse_id=(
                warehouse_id,
                Warehouse.id,
            ),

        )

        return statement

    def get_transactions(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        transaction_type: str | None = None,
        warehouse_id: int | None = None,
    ):

        statement = (

            select(

                InventoryTransaction.id,

                InventoryTransaction.transaction_type,

                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                InventoryTransaction.quantity,

                InventoryTransaction.remarks,

                InventoryTransaction.created_at,

            )

            .select_from(InventoryTransaction)

            .join(
                Inventory,
                InventoryTransaction.inventory_id == Inventory.id,
            )

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

        )

        statement = self._build_transaction_query(
            statement,
            search,
            transaction_type,
            warehouse_id,
        )

        sort_columns = {

            "product_name": Product.name,

            "sku": Product.sku,

            "warehouse_name": Warehouse.name,

            "quantity": InventoryTransaction.quantity,

            "created_at": InventoryTransaction.created_at,

            "transaction_type": InventoryTransaction.transaction_type,
        }

        statement = apply_sorting(
            statement,
            sort_columns,
            sort,
        )

        statement = paginate(
            statement,
            page,
            page_size,
        )

        return self.db.execute(statement).all()
    
    def count_transactions(
        self,
        search: str | None = None,
        transaction_type: str | None = None,
        warehouse_id: int | None = None,
    ):

        statement = (

            select(
                func.count(
                    InventoryTransaction.id
                )
            )

            .select_from(InventoryTransaction)

            .join(
                Inventory,
                InventoryTransaction.inventory_id == Inventory.id,
            )

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

        )

        statement = self._build_transaction_query(
            statement,
            search,
            transaction_type,
            warehouse_id,
        )

        return self.db.scalar(statement) or 0
            

