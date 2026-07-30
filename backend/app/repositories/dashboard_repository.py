from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction, TransactionType


class DashboardRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_total_products(self) -> int:
        """
        Returns total number of products.
        """

        statement = select(func.count(Product.id))

        # SELECT COUNT(id) FROM products;

        return self.db.scalar(statement) or 0
    
    def get_active_products(self) -> int:
        """
        Returns number of active products.
        """

        statement = (
            select(func.count(Product.id))
            .where(Product.is_active.is_(True))
        )

        # SELECT COUNT(id) FROM products WHERE is_active = true;

        return self.db.scalar(statement) or 0
    
    def get_inactive_products(self) -> int:
        """
        Returns number of inactive products.
        """

        statement = (
            select(func.count(Product.id))
            .where(Product.is_active.is_(False))
        )

        # SELECT COUNT(id) FROM products WHERE is_active = false;

        return self.db.scalar(statement) or 0
    
    def get_total_warehouses(self) -> int:
        """
        Returns total number of warehouses.
        """

        statement = select(func.count(Warehouse.id))

        # SELECT COUNT(id) FROM warehouses;

        return self.db.scalar(statement) or 0
    
    def get_active_warehouses(self) -> int:
        """
        Returns number of active warehouses.
        """

        statement = (
            select(func.count(Warehouse.id))
            .where(Warehouse.is_active.is_(True))
        )

        # SELECT COUNT(id) FROM warehouses WHERE is_active = true;

        return self.db.scalar(statement) or 0
    
    # Business Question :- How many physical items do we currently have across all warehouses?
    def get_total_inventory_units(self) -> int:
        """
        Returns total quantity across all warehouses.
        """

        statement = select(
            func.sum(Inventory.quantity)
        )

        # SELECT SUM(quantity) FROM inventory;

        return self.db.scalar(statement) or 0
    
    # Business Question :- How much stock is already reserved?
    def get_reserved_units(self) -> int:
        """
        Returns total reserved units.
        """

        statement = select(
            func.sum(
                Inventory.reserved_quantity
            )
        )

        # SELECT SUM(reserved_quantity) FROM inventory;

        return self.db.scalar(statement) or 0
    
    # Business Question :- How many inventory records have zero available stock?
    def get_out_of_stock_items(self) -> int:
        """
        Returns number of out-of-stock inventory records.
        """

        statement = (
            select(func.count(Inventory.id))
            .where(
                Inventory.available_quantity == 0
            )
        )

        # SELECT COUNT(id) FROM inventory WHERE available_quantity = 0;

        return self.db.scalar(statement) or 0
    
    # Business Question :- How many inventory entries are below their reorder level?
    def get_low_stock_items(self) -> int:
        """
        Returns the number of inventory records below reorder level.
        """

        statement = (
            select(func.count(Inventory.id))
            .select_from(Inventory)
            .join(
                Product,
                Inventory.product_id == Product.id,
            )
            .where(
                Inventory.available_quantity <
                Product.reorder_level
            )
        )

        return self.db.scalar(statement) or 0
    
    # SQL Query used :-

    '''
    SELECT COUNT(*)
    FROM inventory
    JOIN products
    ON inventory.product_id = products.id
    WHERE inventory.available_quantity < products.reorder_level;
    '''

    # Business Question :- How much is all our inventory worth?
    def get_inventory_value(self) -> float:
        """
        Returns the total inventory value.
        """

        statement = (
            select(
                func.sum(
                    Product.unit_price * Inventory.quantity
                )
            )
            .select_from(Inventory)
            .join(
                Product,
                Inventory.product_id == Product.id,
            )
        )

        result = self.db.scalar(statement)

        return float(result or 0)
    
    # SQL Query used :-

    '''
    SELECT SUM(products.unit_price * inventory.quantity)
    FROM inventory
    JOIN products
    ON inventory.product_id = products.id;
    '''

    def get_total_inventory_records(self) -> int:
        """
        Returns total inventory records.
        """

        statement = select(
            func.count(Inventory.id)
        )

        # SELECT COUNT(id) FROM inventory
        
        return self.db.scalar(statement) or 0
    
    def get_warehouse_summary(self):
        """
        Returns warehouse level statistics.
        """

        statement = (
            select(
                Warehouse.id,
                Warehouse.name,
                func.count(Inventory.id).label("products"),
                func.sum(Inventory.quantity).label("units"),
                func.sum(
                    Inventory.quantity * Product.unit_price
                ).label("inventory_value"),
            )
            .select_from(Inventory)
            .join(
                Warehouse,
                Inventory.warehouse_id == Warehouse.id,
            )
            .join(
                Product,
                Inventory.product_id == Product.id,
            )
            .group_by(
                Warehouse.id,
                Warehouse.name,
            )
            .order_by(
                func.sum(
                    Inventory.quantity * Product.unit_price
                ).desc()
            )
        )

        return self.db.execute(statement).all()
    

    # SQL Query used :- 

    '''
        SELECT
        warehouse.id,
        warehouse.name,
        COUNT(inventory.id),
        SUM(inventory.quantity),
        SUM(inventory.quantity * product.unit_price)
        FROM inventory
        JOIN warehouse
        ON inventory.warehouse_id = warehouse.id
        JOIN product
        ON inventory.product_id = product.id
        GROUP BY warehouse.id, warehouse.name
        ORDER BY SUM(inventory.quantity * product.unit_price) DESC;
    '''

    def get_low_stock_products(self):
        """
        Returns all inventory items below reorder level.
        """

        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                Inventory.available_quantity,
                Product.reorder_level,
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
                Inventory.available_quantity <= Product.reorder_level
            )
            .order_by(
                Inventory.available_quantity.asc()
            )
        )

        return self.db.execute(statement).all()
    
    # SQL Query used :-

    '''
        SELECT
        p.id,
        p.name,
        w.id,
        w.name,
        i.available_quantity,
        p.reorder_level
        FROM inventory i
        JOIN products p
        ON i.product_id = p.id

        JOIN warehouses w
        ON i.warehouse_id = w.id

        WHERE i.available_quantity < p.reorder_level

        ORDER BY i.available_quantity;
    '''

    def get_recent_transactions(self):
        """
        Returns latest inventory transactions.
        """

        statement = (
            select(
                InventoryTransaction.id.label("transaction_id"),

                Product.name.label("product_name"),

                Warehouse.name.label("warehouse_name"),

                InventoryTransaction.transaction_type,

                InventoryTransaction.quantity,

                InventoryTransaction.created_at.label(
                    "transaction_time"
                ),

                InventoryTransaction.remarks,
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
            .order_by(
                InventoryTransaction.created_at.desc()
            )
            .limit(10)
        )

        return self.db.execute(statement).all()
    
    # Business Question :- Which products are moving the fastest?
    def get_top_moving_products(self):

        statement = (

            select(

                Product.id,

                Product.name,

                Product.category,

                func.sum(
                    InventoryTransaction.quantity
                ).label("total_units_moved"),

                func.count(
                    InventoryTransaction.id
                ).label("transaction_count"),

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
                InventoryTransaction.transaction_type.in_(
                    [
                        TransactionType.PURCHASE,
                        TransactionType.SALE,
                        TransactionType.RETURN,
                        TransactionType.TRANSFER_IN,
                        TransactionType.TRANSFER_OUT,
                    ]
                )
            )

            .group_by(

                Product.id,

                Product.name,

                Product.category,

            )

            .order_by(

                func.sum(
                    InventoryTransaction.quantity
                ).desc()

            )

            .limit(5)

        )

        return self.db.execute(statement).all()
    
    # SQL Query used :- 

    '''
        SELECT

        products.id,

        products.name,

        products.category,

        SUM(inventory_transactions.quantity),

        COUNT(inventory_transactions.id)

        FROM inventory_transactions

        JOIN inventory

        ON inventory.id = inventory_transactions.inventory_id

        JOIN products

        ON products.id = inventory.product_id

        WHERE transaction_type IN (...)

        GROUP BY

        products.id,

        products.name,

        products.category

        ORDER BY SUM(quantity) DESC

        LIMIT 5;
    '''

    def get_out_of_stock_products(self):

        statement = (

            select(

                Product.name,

                Warehouse.name.label("warehouse_name"),

            )

            .join(
                Inventory,
                Inventory.product_id == Product.id,
            )

            .join(
                Warehouse,
                Warehouse.id == Inventory.warehouse_id,
            )

            .where(
                Inventory.available_quantity == 0
            )

        )

        return self.db.execute(statement).all()
    
    def get_inactive_products_with_inventory(self):

        statement = (

            select(

                Product.name,

                Inventory.available_quantity,

            )

            .join(
                Inventory,
                Inventory.product_id == Product.id,
            )

            .where(

                Product.is_active == False,

                Inventory.available_quantity > 0,

            )

        )

        return self.db.execute(statement).all()
    
    def get_inactive_warehouses_with_inventory(self):

        statement = (

            select(

                Warehouse.name,

                func.sum(
                    Inventory.available_quantity
                ).label("units"),

            )

            .join(
                Inventory,
                Inventory.warehouse_id == Warehouse.id,
            )

            .where(

                Warehouse.is_active == False,

            )

            .group_by(

                Warehouse.name,

            )

        )

        return self.db.execute(statement).all()
    
    def get_high_reserved_inventory(self):

        statement = (

            select(

                Product.name,

                Warehouse.name.label("warehouse_name"),

                Inventory.quantity,

                Inventory.reserved_quantity,

            )

            .join(
                Product,
                Product.id == Inventory.product_id,
            )

            .join(
                Warehouse,
                Warehouse.id == Inventory.warehouse_id,
            )

            .where(

                Inventory.quantity > 0,

                (
                    Inventory.reserved_quantity * 100.0
                    / Inventory.quantity
                ) >= 80,

            )

        )

        return self.db.execute(statement).all()
    

    def get_category_distribution(self):
        """
        Returns inventory grouped by category.
        """

        statement = (

            select(

                Product.category,

                func.count(
                    func.distinct(Product.id)
                ).label("total_products"),

                func.sum(
                    Inventory.available_quantity
                ).label("total_units"),

                func.sum(
                    Inventory.available_quantity
                    * Product.unit_price
                ).label("inventory_value"),

            )

            .select_from(Inventory)

            .join(
                Product,
                Product.id == Inventory.product_id,
            )

            .group_by(
                Product.category,
            )

            .order_by(
                func.sum(
                    Inventory.available_quantity
                    * Product.unit_price
                ).desc()
            )

        )

        return self.db.execute(statement).all()
    
    def get_transaction_trend(self):
        """
        Returns daily transaction counts.
        """

        statement = (

            select(

                func.date(
                    InventoryTransaction.created_at
                ).label("date"),

                func.count(
                    InventoryTransaction.id
                ).label("transactions"),

            )

            .select_from(
                InventoryTransaction
            )

            .group_by(

                func.date(
                    InventoryTransaction.created_at
                )

            )

            .order_by(

                func.date(
                    InventoryTransaction.created_at
                )

            )

        )

        return self.db.execute(statement).all()
    
    # SQL Query used :-

    '''
        SELECT
        DATE(created_at) AS date,
        COUNT(id) AS transactions
        FROM inventory_transactions
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at);
    '''