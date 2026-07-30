from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.inventory_transaction import (
    InventoryTransaction,
    TransactionType,
)

from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse

class AnalyticsRepository:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    # Business Question:
    # How many units were purchased and sold each day?

    def get_purchase_sales_trend(self):

        statement = (

            select(

                func.date(
                    InventoryTransaction.created_at
                ).label("date"),

                func.sum(

                    case(

                        (
                            InventoryTransaction.transaction_type
                            == TransactionType.PURCHASE,
                            InventoryTransaction.quantity,
                        ),

                        else_=0,

                    )

                ).label("purchases"),

                func.sum(

                    case(

                        (
                            InventoryTransaction.transaction_type
                            == TransactionType.SALE,
                            InventoryTransaction.quantity,
                        ),

                        else_=0,

                    )

                ).label("sales"),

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

    # SQL used here :-

    '''
        SELECT
        DATE(created_at),

        SUM(
        CASE
        WHEN transaction_type='PURCHASE'
        THEN quantity
        ELSE 0
        END
        ) AS purchases,

        SUM(
        CASE
        WHEN transaction_type='SALE'
        THEN quantity
        ELSE 0
        END
        ) AS sales

        FROM inventory_transactions

        GROUP BY DATE(created_at)

        ORDER BY DATE(created_at);
    '''

    def get_warehouse_performance(self):
        """
        Returns warehouse performance statistics.

        Used for:
        - Warehouse comparison chart
        """

        statement = (

            select(

                Warehouse.id.label("warehouse_id"),

                Warehouse.name.label("warehouse_name"),

                func.sum(
                    Inventory.available_quantity
                ).label("total_units"),

                func.sum(
                    Inventory.available_quantity
                    * Product.unit_price
                ).label("inventory_value"),

                func.count(
                    func.distinct(
                        Inventory.product_id
                    )
                ).label("total_products"),

            )

            .select_from(Warehouse)

            .outerjoin(
                Inventory,
                Warehouse.id == Inventory.warehouse_id,
            )

            .outerjoin(
                Product,
                Inventory.product_id == Product.id,
            )

            .group_by(
                Warehouse.id,
                Warehouse.name,
            )

            .order_by(
                func.sum(
                    Inventory.available_quantity
                    * Product.unit_price
                ).desc()
            )

        )

        return self.db.execute(statement).all()

    # SQL used here :-

    '''
        SELECT

        w.id,
        w.name,

        SUM(i.available_quantity) AS total_units,

        SUM(i.available_quantity * p.unit_price)
        AS inventory_value,

        COUNT(DISTINCT i.product_id)
        AS total_products

        FROM warehouses w

        LEFT JOIN inventory i
        ON w.id = i.warehouse_id

        LEFT JOIN products p
        ON i.product_id = p.id

        GROUP BY
        w.id,
        w.name

        ORDER BY inventory_value DESC;
    '''

    def get_category_analytics(self):
        """
        Returns category-wise inventory analytics.

        Used for:
        - Category Performance Chart
        """

        statement = (

            select(

                Product.category.label("category"),

                func.count(
                    func.distinct(Product.id)
                ).label("total_products"),

                func.coalesce(
                    func.sum(
                        Inventory.available_quantity
                    ),
                    0,
                ).label("total_units"),

                func.coalesce(

                    func.sum(

                        Inventory.available_quantity
                        * Product.unit_price

                    ),

                    0,

                ).label("inventory_value"),

            )

            .select_from(Product)

            .outerjoin(

                Inventory,

                Product.id == Inventory.product_id,

            )

            .group_by(

                Product.category,

            )

            .order_by(

                func.coalesce(

                    func.sum(

                        Inventory.available_quantity
                        * Product.unit_price

                    ),

                    0,

                ).desc()

            )

        )

        return self.db.execute(statement).all()

    # SQL used here :-
    
        '''
        SELECT

        p.category,

        COUNT(DISTINCT p.id) AS total_products,

        COALESCE(SUM(i.available_quantity),0)
        AS total_units,

        COALESCE(
        SUM(i.available_quantity * p.unit_price),
        0
        ) AS inventory_value

        FROM products p

        LEFT JOIN inventory i
        ON p.id = i.product_id

        GROUP BY p.category

        ORDER BY inventory_value DESC;
        '''

    def get_fast_moving_products(self):
        """
        Returns products with the highest inventory movement.

        Used for:
        - Top Moving Products table
        """

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Product.category,

                func.coalesce(

                    func.sum(
                        InventoryTransaction.quantity
                    ),

                    0,

                ).label("units_moved"),

                func.count(
                    InventoryTransaction.id
                ).label("transaction_count"),

            )

            .select_from(InventoryTransaction)

            .join(

                Inventory,

                Inventory.id ==
                InventoryTransaction.inventory_id,

            )

            .join(

                Product,

                Product.id ==
                Inventory.product_id,

            )

            .where(
                InventoryTransaction.transaction_type
                != TransactionType.INITIAL_STOCK
            )

            .group_by(

                Product.id,

                Product.name,

                Product.category,

            )

            .order_by(

                func.coalesce(

                    func.sum(
                        InventoryTransaction.quantity
                    ),

                    0,

                ).desc()

            )

            .limit(10)

        )

        return self.db.execute(statement).all()

    # SQL used here :-

    '''
        SELECT

        p.id,
        p.name,
        p.category,

        COALESCE(
        SUM(it.quantity),
        0
        ) AS units_moved,

        COUNT(it.id)
        AS transaction_count

        FROM inventory_transactions it

        JOIN inventory i
        ON it.inventory_id = i.id

        JOIN products p
        ON i.product_id = p.id

        WHERE 
        it.transaction_type
        != TransactionType.INITIAL_STOCK

        GROUP BY

        p.id,
        p.name,
        p.category

        ORDER BY units_moved DESC

        LIMIT 10;
    '''

    def get_slow_moving_products(self):
        """
        Returns products with the lowest inventory movement.

        Used for:
        - Slow Moving Products table
        """

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Product.category,

                func.coalesce(

                    func.sum(
                        InventoryTransaction.quantity
                    ),

                    0,

                ).label("units_moved"),

                func.count(
                    InventoryTransaction.id
                ).label("transaction_count"),

            )

            .select_from(Product)

            .outerjoin(

                Inventory,

                Product.id == Inventory.product_id,

            )

            .outerjoin(

                InventoryTransaction,

                (
                    Inventory.id
                    == InventoryTransaction.inventory_id
                )
                &
                (
                    InventoryTransaction.transaction_type
                    != TransactionType.INITIAL_STOCK
                ),

            )

            .group_by(

                Product.id,

                Product.name,

                Product.category,

            )

            .order_by(

                func.coalesce(

                    func.sum(
                        InventoryTransaction.quantity
                    ),

                    0,

                ).asc(),

                func.count(
                    InventoryTransaction.id
                ).asc(),

                Product.name.asc(),

            )

            .limit(10)

        )

        return self.db.execute(statement).all()

    # SQL used here :- 

    '''
        SELECT

        p.id,
        p.name,
        p.category,

        COALESCE(SUM(it.quantity),0) AS units_moved,

        COUNT(it.id) AS transaction_count

        FROM products p

        LEFT JOIN inventory i
        ON p.id = i.product_id

        LEFT JOIN inventory_transactions it
        ON i.id = it.inventory_id
        AND it.transaction_type <> 'INITIAL_STOCK'

        GROUP BY

        p.id,
        p.name,
        p.category

        ORDER BY

        units_moved ASC,
        transaction_count ASC,
        p.name ASC

        LIMIT 10;
    '''

    def get_average_inventory_value(self):
        """
        Returns the average inventory value per product.
        """

        statement = (

            select(

                func.coalesce(

                    func.avg(

                        Inventory.available_quantity
                        * Product.unit_price

                    ),

                    0,

                ).label("average_inventory_value")

            )

            .select_from(Inventory)

            .join(

                Product,

                Product.id == Inventory.product_id,

            )

        )

        return self.db.scalar(statement)

    # SQL used here :-

    '''
        SELECT

        COALESCE(
        AVG(i.available_quantity * p.unit_price),
        0
        )

        FROM inventory i

        JOIN products p
        ON i.product_id = p.id;
    '''

    def get_inventory_movement_summary(self):
        """
        Returns overall inventory movement statistics.

        Used for:
        - Total Purchase Units
        - Total Sales Units
        - Net Inventory Change
        """

        statement = (

            select(

                func.coalesce(

                    func.sum(

                        case(

                            (
                                InventoryTransaction.transaction_type.in_(
                                    [
                                        TransactionType.PURCHASE,
                                        TransactionType.RETURN,
                                        TransactionType.TRANSFER_IN,
                                        TransactionType.INITIAL_STOCK,
                                    ]
                                ),
                                InventoryTransaction.quantity,
                            ),

                            else_=0,

                        )

                    ),

                    0,

                ).label("purchase_units"),

                func.coalesce(

                    func.sum(

                        case(

                            (
                                InventoryTransaction.transaction_type.in_(
                                    [
                                        TransactionType.SALE,
                                        TransactionType.DAMAGE,
                                        TransactionType.TRANSFER_OUT,
                                    ]
                                ),
                                InventoryTransaction.quantity,
                            ),

                            else_=0,

                        )

                    ),

                    0,

                ).label("sales_units"),

            )

        )

        return self.db.execute(statement).one()

    def get_inventory_value_trend(self):
        """
        Returns inventory value trend over time.

        NOTE:
        Since inventory snapshots are not stored historically,
        we approximate the inventory value by summing the value
        of PURCHASE transactions per day.

        This can later be replaced with a true snapshot table.
        """

        statement = (

            select(

                func.date(
                    InventoryTransaction.created_at
                ).label("date"),

                func.coalesce(

                    func.sum(

                        case(

                            (
                                InventoryTransaction.transaction_type
                                == TransactionType.PURCHASE,

                                InventoryTransaction.quantity
                                * Product.unit_price,
                            ),

                            else_=0,

                        )

                    ),

                    0,

                ).label("inventory_value"),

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

    def get_low_stock_trend(self):
        """
        Returns the number of low-stock products.

        Since historical snapshots are unavailable,
        this returns today's count.
        """

        statement = (

            select(

                func.current_date().label("date"),

                func.count(Product.id).label(
                    "low_stock_items"
                ),

            )

            .select_from(Product)

            .join(
                Inventory,
                Product.id == Inventory.product_id,
            )

            .where(

                Inventory.available_quantity
                < Product.reorder_level

            )

        )

        return self.db.execute(statement).all()