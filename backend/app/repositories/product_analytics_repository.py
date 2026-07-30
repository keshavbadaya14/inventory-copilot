from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.inventory import Inventory
from app.models.warehouse import Warehouse
from app.models.inventory_transaction import InventoryTransaction

class ProductAnalyticsRepository:

    def __init__(self, db: Session):
        self.db = db


    def get_product(self, product_id: int):

        statement = (

            select(Product)

            .where(
                Product.id == product_id
            )

        )

        return self.db.scalar(statement)
    

    # SQL Query used :-

    '''
        SELECT *
        FROM products
        WHERE id = ?;
    '''

    def get_product_summary(
        self,
        product_id: int,
    ):

        statement = (

            select(

                func.sum(
                    Inventory.quantity
                ).label("total_stock"),

                func.sum(
                    Inventory.reserved_quantity
                ).label("reserved_stock"),

                func.sum(
                    Inventory.available_quantity
                ).label("available_stock"),

                func.sum(

                    Inventory.available_quantity
                    * Product.unit_price

                ).label("inventory_value"),

                func.count(

                    func.distinct(
                        Inventory.warehouse_id
                    )

                ).label("warehouse_count"),

                func.count(

                    func.distinct(
                        InventoryTransaction.id
                    )

                ).label("transaction_count"),

                func.max(
                    InventoryTransaction.created_at
                ).label("last_transaction"),

            )

            .select_from(Product)

            .outerjoin(

                Inventory,

                Product.id == Inventory.product_id,

            )

            .outerjoin(

                InventoryTransaction,

                Inventory.id ==
                InventoryTransaction.inventory_id,

            )

            .where(
                Product.id == product_id
            )

        )

        return self.db.execute(statement).one()

    # SQL Query used :- 

    '''
        SELECT

        SUM(inventory.quantity),

        SUM(inventory.reserved_quantity),

        SUM(inventory.available_quantity),

        SUM(inventory.available_quantity * products.unit_price),

        COUNT(DISTINCT inventory.warehouse_id),

        COUNT(DISTINCT inventory_transactions.id),

        MAX(inventory_transactions.created_at)

        FROM products

        LEFT JOIN inventory
        ON products.id = inventory.product_id

        LEFT JOIN inventory_transactions
        ON inventory.id = inventory_transactions.inventory_id

        WHERE products.id = ?;
    '''

    def get_warehouse_distribution(
        self,
        product_id: int,
    ):

        statement = (

            select(

                Warehouse.id,

                Warehouse.name,

                Inventory.quantity,

                Inventory.reserved_quantity,

                Inventory.available_quantity,

                (
                    Inventory.available_quantity
                    * Product.unit_price
                ).label("inventory_value"),

            )

            .select_from(Inventory)

            .join(

                Warehouse,

                Warehouse.id == Inventory.warehouse_id,

            )

            .join(

                Product,

                Product.id == Inventory.product_id,

            )

            .where(

                Inventory.product_id == product_id,

            )

            .order_by(

                Inventory.available_quantity.desc()

            )

        )

        return self.db.execute(statement).all()
    

    def get_recent_transactions(
        self,
        product_id: int,
    ):

        statement = (

            select(

                InventoryTransaction.id,

                InventoryTransaction.transaction_type,

                InventoryTransaction.quantity,

                Warehouse.name.label(
                    "warehouse_name"
                ),

                InventoryTransaction.remarks,

                InventoryTransaction.created_at,

            )

            .select_from(
                InventoryTransaction
            )

            .join(

                Inventory,

                Inventory.id ==
                InventoryTransaction.inventory_id,

            )

            .join(

                Warehouse,

                Warehouse.id ==
                Inventory.warehouse_id,

            )

            .where(

                Inventory.product_id == product_id,

            )

            .order_by(

                InventoryTransaction.created_at.desc()

            )

            .limit(10)

        )

        return self.db.execute(statement).all()
    
    # SQL Query used :-

    '''
        SELECT

        it.id,
        it.transaction_type,
        it.quantity,
        w.name,
        it.remarks,
        it.created_at

        FROM inventory_transactions it

        JOIN inventory i
        ON i.id = it.inventory_id

        JOIN warehouses w
        ON w.id = i.warehouse_id

        WHERE i.product_id = ?

        ORDER BY it.created_at DESC

        LIMIT 10;
    '''