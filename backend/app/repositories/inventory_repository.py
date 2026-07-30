from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.inventory import Inventory
from app.repositories.base_repository import BaseRepository
from app.utils.search import apply_search
from app.utils.filtering import apply_filters
from app.models.warehouse import Warehouse
from app.utils.search import apply_search
from app.utils.filtering import apply_filters
from app.utils.sorting import apply_sorting
from app.utils.pagination import paginate

class InventoryRepository(BaseRepository[Inventory]):

    def __init__(self, db: Session):
        super().__init__(Inventory, db)

    def get_inventory_by_product_and_warehouse(
        self,
        product_id: int,
        warehouse_id: int,
    ) -> Inventory | None:

        statement = (
            select(Inventory)
            .where(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
        )

        return self.db.scalar(statement)
    
    def _build_inventory_query(
        self,
        statement,
        search: str | None = None,
        warehouse_id: int | None = None,
        category: str | None = None,
        is_active: bool | None = None,
        low_stock: bool | None = None,
        out_of_stock: bool | None = None,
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

            warehouse_id=(
                warehouse_id,
                Inventory.warehouse_id,
            ),

            category=(
                category,
                Product.category,
            ),

            is_active=(
                is_active,
                Product.is_active,
            ),

        )

        if low_stock:
            statement = statement.where(
                Inventory.available_quantity < Product.reorder_level
            )

        if out_of_stock:
            statement = statement.where(
                Inventory.available_quantity == 0
            )

        return statement

    def get_inventory(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        warehouse_id: int | None = None,
        category: str | None = None,
        is_active: bool | None = None,
        low_stock: bool | None = None,
        out_of_stock: bool | None = None,
    ):

        statement = (

            select(

                Inventory.id,

                Inventory.product_id,
                Product.name.label("product_name"),
                Product.sku,
                Product.category,

                Inventory.warehouse_id,
                Warehouse.name.label("warehouse_name"),

                Inventory.quantity,
                Inventory.reserved_quantity,
                Inventory.available_quantity,

            )

            .select_from(Inventory)

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

        )

        statement = self._build_inventory_query(
            statement,
            search,
            warehouse_id,
            category,
            is_active,
            low_stock,
            out_of_stock,
        )

        sort_columns = {

            "product_name": Product.name,

            "sku": Product.sku,

            "category": Product.category,

            "warehouse_name": Warehouse.name,

            "quantity": Inventory.quantity,

            "reserved_quantity": Inventory.reserved_quantity,

            "available_quantity": Inventory.available_quantity,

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
    
    def count_inventory(
        self,
        search: str | None = None,
        warehouse_id: int | None = None,
        category: str | None = None,
        is_active: bool | None = None,
        low_stock: bool | None = None,
        out_of_stock: bool | None = None,
    ):

        statement = (

            select(
                func.count(Inventory.id)
            )

            .select_from(Inventory)

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

        )

        statement = self._build_inventory_query(
            statement,
            search,
            warehouse_id,
            category,
            is_active,
            low_stock,
            out_of_stock,
        )

        return self.db.scalar(statement) or 0
    
    def get_inventory_by_id(
        self,
        inventory_id: int,
    ):
        
        statement = (

            select(

                Inventory.id,

                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Product.category,

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                Inventory.quantity,
                Inventory.reserved_quantity,
                Inventory.available_quantity,

            )

            .select_from(Inventory)

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

            .where(
                Inventory.id == inventory_id
            )

        )

        return self.db.execute(statement).first()

    def delete_inventory(
        self,
        inventory: Inventory,
    ) -> None:

        self.delete(inventory)

    def get_inventory_options(self):

        statement = (

            select(

                Inventory.id,

                Product.sku,

                Product.name.label("product_name"),

                Warehouse.name.label("warehouse_name"),

            )

            .select_from(Inventory)

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )

            .order_by(
                Product.name,
                Warehouse.name,
            )

        )

        return self.db.execute(statement).all()