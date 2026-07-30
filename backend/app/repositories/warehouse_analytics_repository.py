from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction

class WarehouseAnalyticsRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_warehouse(
        self,
        warehouse_id: int,
    ):
        """
        Returns warehouse details.
        """

        statement = (

            select(Warehouse)

            .where(
                Warehouse.id == warehouse_id
            )

        )

        return self.db.scalar(statement)
    

    # SQL Query use :-

    '''
        SELECT * 
        FROM Warehouse
        WHERE Warehouse.id == ?
    '''

    def get_summary(
        self,
        warehouse_id: int,
    ):
        """
        Returns warehouse summary statistics.
        """

        statement = (

            select(

                func.count(
                    func.distinct(Inventory.product_id)
                ).label("total_products"),

                func.sum(
                    Inventory.quantity
                ).label("total_units"),

                func.sum(
                    Inventory.reserved_quantity
                ).label("reserved_units"),

                func.sum(
                    Inventory.available_quantity
                ).label("available_units"),

                func.sum(
                    Inventory.quantity *
                    Product.unit_price
                ).label("inventory_value"),

                func.count(
                    InventoryTransaction.id
                ).label("transaction_count"),

                func.max(
                    InventoryTransaction.created_at
                ).label("last_transaction"),

            )

            .select_from(Inventory)

            .join(
                Product,
                Inventory.product_id == Product.id,
            )

            .outerjoin(
                InventoryTransaction,
                Inventory.id == InventoryTransaction.inventory_id,
            )

            .where(
                Inventory.warehouse_id == warehouse_id
            )

        )

        return self.db.execute(statement).one()
    
    def get_top_products(
        self,
        warehouse_id: int,
    ):
        """
        Returns top products in a warehouse by inventory value.
        """

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Product.category,

                Inventory.available_quantity,

                (
                    Inventory.available_quantity *
                    Product.unit_price
                ).label("inventory_value"),

            )

            .select_from(Inventory)

            .join(

                Product,

                Inventory.product_id == Product.id,

            )

            .where(

                Inventory.warehouse_id == warehouse_id

            )

            .order_by(

                (
                    Inventory.available_quantity *
                    Product.unit_price
                ).desc()

            )

            .limit(5)

        )

        return self.db.execute(statement).all()
    
    def get_low_stock_products(
        self,
        warehouse_id: int,
    ):
        """
        Returns low stock products for a warehouse.
        """

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Inventory.available_quantity,

                Product.reorder_level,

            )

            .select_from(Inventory)

            .join(

                Product,

                Inventory.product_id == Product.id,

            )

            .where(

                Inventory.warehouse_id == warehouse_id,

                Inventory.available_quantity < Product.reorder_level,

            )

            .order_by(

                Inventory.available_quantity.asc()

            )

        )

        return self.db.execute(statement).all()
    

    def get_recent_transactions(
        self,
        warehouse_id: int,
    ):
        """
        Returns recent transactions for a warehouse.
        """

        statement = (

            select(

                InventoryTransaction.id.label("transaction_id"),

                Product.name.label("product_name"),

                InventoryTransaction.transaction_type,

                InventoryTransaction.quantity,

                InventoryTransaction.remarks,

                InventoryTransaction.created_at,

            )

            .select_from(InventoryTransaction)

            .join(

                Inventory,

                Inventory.id == InventoryTransaction.inventory_id,

            )

            .join(

                Product,

                Product.id == Inventory.product_id,

            )

            .where(

                Inventory.warehouse_id == warehouse_id,

            )

            .order_by(

                InventoryTransaction.created_at.desc()

            )

            .limit(10)

        )

        return self.db.execute(statement).all()