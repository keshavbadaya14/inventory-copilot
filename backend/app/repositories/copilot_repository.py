from sqlalchemy import func, select, case
from sqlalchemy.orm import Session, aliased

from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.models.inventory_transaction import (
    InventoryTransaction,
)

from datetime import datetime, timedelta
from app.schemas.copilot_metrics import InventorySnapshot ,InventoryHealthMetrics, LowStockProduct, TransferCandidate, DeadStockProduct

class CopilotRepository:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def get_inventory_snapshot(self):
        """
        Returns overall inventory snapshot.

        Used for:
        - Daily AI Brief
        - Health Score
        - Business Summary
        """

        statement = (

            select(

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

                func.count(

                    func.distinct(
                        Product.id
                    )

                ).label("total_products"),

                func.count(

                    func.distinct(
                        Warehouse.id
                    )

                ).label("total_warehouses"),

            )

            .select_from(Inventory)

            .join(

                Product,

                Product.id == Inventory.product_id,

            )

            .join(

                Warehouse,

                Warehouse.id == Inventory.warehouse_id,

            )

        )

        row = self.db.execute(statement).one()

        return InventorySnapshot(

            total_units=row.total_units or 0,

            inventory_value=row.inventory_value or 0,

            total_products=row.total_products or 0,

            total_warehouses=row.total_warehouses or 0,

        )

    def get_low_stock_products(self):
        """
        Returns products that require replenishment.

        Used for:
        - AI reorder recommendations
        - Daily inventory brief
        - Inventory risk detection
        """

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Product.category,

                Warehouse.id.label("warehouse_id"),

                Warehouse.name.label("warehouse_name"),

                Inventory.available_quantity.label("current_stock"),

                Product.reorder_level,

                Product.unit_price,

                # Shortage below reorder level
                (
                    Product.reorder_level
                    - Inventory.available_quantity
                ).label("stock_deficit"),

                # Recommended reorder quantity
                (
                    (
                        Product.reorder_level * 2
                    )
                    - Inventory.available_quantity
                ).label("recommended_reorder_quantity"),

                # Estimated purchase cost
                (
                    (
                        (
                            Product.reorder_level * 2
                        )
                        - Inventory.available_quantity
                    )
                    * Product.unit_price
                ).label("estimated_purchase_cost"),

            )

            .select_from(Inventory)

            .join(
                Product,
                Product.id == Inventory.product_id,
            )

            .join(
                Warehouse,
                Warehouse.id == Inventory.warehouse_id,
            )

            .where(
                Inventory.available_quantity
                < Product.reorder_level
            )

            .order_by(

                (
                    Product.reorder_level
                    - Inventory.available_quantity
                ).desc(),

                Product.unit_price.desc(),

            )

        )

        rows = self.db.execute(statement).all()

        return [

            LowStockProduct(

                product_id=row.product_id,

                product_name=row.product_name,

                category=row.category,

                warehouse_id=row.warehouse_id,

                warehouse_name=row.warehouse_name,

                current_stock=row.current_stock,

                reorder_level=row.reorder_level,

                stock_deficit=row.stock_deficit,

                recommended_reorder_quantity=row.recommended_reorder_quantity,

                unit_price=row.unit_price,

                estimated_purchase_cost=row.estimated_purchase_cost,

            )

            for row in rows

        ]

    def get_transfer_candidates(self):
        """
        Returns recommended inventory transfers between warehouses.

        Used for:
        - AI Transfer Recommendations
        - Daily Inventory Brief
        - Holding Cost Optimization
        """

        SourceInventory = aliased(Inventory)
        DestinationInventory = aliased(Inventory)

        SourceWarehouse = aliased(Warehouse)
        DestinationWarehouse = aliased(Warehouse)

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                SourceWarehouse.id.label("source_warehouse_id"),

                SourceWarehouse.name.label("source_warehouse"),

                DestinationWarehouse.id.label("destination_warehouse_id"),

                DestinationWarehouse.name.label("destination_warehouse"),

                SourceInventory.available_quantity.label(
                    "source_stock"
                ),

                DestinationInventory.available_quantity.label(
                    "destination_stock"
                ),

                Product.reorder_level,

                (
                    SourceInventory.available_quantity
                    - Product.reorder_level
                ).label("surplus_units"),

                (
                    Product.reorder_level
                    - DestinationInventory.available_quantity
                ).label("required_units"),

                func.least(

                    SourceInventory.available_quantity
                    - Product.reorder_level,

                    Product.reorder_level
                    - DestinationInventory.available_quantity,

                ).label("recommended_transfer"),

            )

            .select_from(SourceInventory)

            .join(

                Product,

                Product.id == SourceInventory.product_id,

            )

            .join(

                SourceWarehouse,

                SourceWarehouse.id ==
                SourceInventory.warehouse_id,

            )

            .join(

                DestinationInventory,

                (DestinationInventory.product_id == Product.id)

                &

                (
                    DestinationInventory.warehouse_id
                    != SourceInventory.warehouse_id
                ),

            )

            .join(

                DestinationWarehouse,

                DestinationWarehouse.id ==
                DestinationInventory.warehouse_id,

            )

            .where(

                SourceInventory.available_quantity
                > Product.reorder_level,

                DestinationInventory.available_quantity
                < Product.reorder_level,

            )

            .order_by(

                func.least(

                    SourceInventory.available_quantity
                    - Product.reorder_level,

                    Product.reorder_level
                    - DestinationInventory.available_quantity,

                ).desc()

            )

        )

        rows = self.db.execute(statement).all()

        return [

            TransferCandidate(

                product_id=row.product_id,

                product_name=row.product_name,

                source_warehouse_id=row.source_warehouse_id,

                source_warehouse=row.source_warehouse,

                destination_warehouse_id=row.destination_warehouse_id,

                destination_warehouse=row.destination_warehouse,

                source_stock=row.source_stock,

                destination_stock=row.destination_stock,

                reorder_level=row.reorder_level,

                surplus_units=row.surplus_units,

                required_units=row.required_units,

                recommended_transfer=row.recommended_transfer,

            )

            for row in rows

        ]

    def get_dead_stock_products(self):
        """
        Returns products with inventory that has not moved
        in the last 30 days.

        Used for:
        - Dead stock detection
        - Holding cost optimization
        - AI recommendations
        """

        cutoff_date = datetime.utcnow() - timedelta(days=30)

        last_transaction = (

            select(

                Inventory.product_id.label("product_id"),

                func.max(
                    InventoryTransaction.created_at
                ).label("last_transaction"),

            )

            .join(

                Inventory,

                Inventory.id == InventoryTransaction.inventory_id,

            )

            .group_by(

                Inventory.product_id,

            )

            .subquery()

        )

        statement = (

            select(

                Product.id.label("product_id"),

                Product.name.label("product_name"),

                Product.category,

                func.sum(
                    Inventory.available_quantity
                ).label("current_stock"),

                Product.unit_price,

                (
                    func.sum(
                        Inventory.available_quantity
                    )
                    * Product.unit_price
                ).label("inventory_value"),

                last_transaction.c.last_transaction,

                func.coalesce(

                    func.date_part(

                        "day",

                        func.now()
                        - last_transaction.c.last_transaction,

                    ),

                    999,

                ).label("days_without_movement"),

            )

            .select_from(Product)

            .join(

                Inventory,

                Inventory.product_id == Product.id,

            )

            .outerjoin(

                last_transaction,

                last_transaction.c.product_id
                == Product.id,

            )

            .group_by(

                Product.id,

                Product.name,

                Product.category,

                Product.unit_price,

                last_transaction.c.last_transaction,

            )

            .having(

                func.sum(
                    Inventory.available_quantity
                ) > 0

            )

            .where(

                (last_transaction.c.last_transaction.is_(None))

                |

                (

                    last_transaction.c.last_transaction
                    < cutoff_date

                )

            )

            .order_by(

                (
                    func.sum(
                        Inventory.available_quantity
                    )
                    * Product.unit_price
                ).desc()

            )

        )

        rows = self.db.execute(statement).all()

        return [

            DeadStockProduct(

                product_id=row.product_id,

                product_name=row.product_name,

                category=row.category,

                current_stock=row.current_stock,

                unit_price=row.unit_price,

                inventory_value=row.inventory_value,

                days_without_movement=row.days_without_movement,

            )

            for row in rows

        ]

    def get_inventory_health(self):
        """
        Returns overall inventory health metrics used
        by the AI Copilot.
        """

        cutoff_date = datetime.utcnow() - timedelta(days=30)

        last_transaction = (

            select(

                Inventory.product_id.label("product_id"),

                func.max(
                    InventoryTransaction.created_at
                ).label("last_transaction"),

            )

            .join(

                Inventory,

                Inventory.id == InventoryTransaction.inventory_id,

            )

            .group_by(

                Inventory.product_id,

            )

            .subquery()

        )

        statement = (

            select(

                # Products below reorder level
                func.sum(

                    case(

                        (
                            Inventory.available_quantity
                            < Product.reorder_level,

                            1,

                        ),

                        else_=0,

                    )

                ).label("low_stock_products"),

                # Products with excessive inventory
                func.sum(

                    case(

                        (
                            Inventory.available_quantity
                            > Product.reorder_level * 2,

                            1,

                        ),

                        else_=0,

                    )

                ).label("overstock_products"),

                # Products without movement in 30 days
                func.sum(

                    case(

                        (

                            (last_transaction.c.last_transaction.is_(None))

                            |

                            (
                                last_transaction.c.last_transaction
                                < cutoff_date
                            ),

                            1,

                        ),

                        else_=0,

                    )

                ).label("dead_stock_products"),

                func.count(

                    func.distinct(Product.id)

                ).label("total_products"),

            )

            .select_from(Product)

            .join(

                Inventory,

                Inventory.product_id == Product.id,

            )

            .outerjoin(

                last_transaction,

                last_transaction.c.product_id
                == Product.id,

            )

        )

        metrics = self.db.execute(statement).one()

        low_stock = metrics.low_stock_products or 0

        overstock = metrics.overstock_products or 0

        dead_stock = metrics.dead_stock_products or 0

        total_products = metrics.total_products or 0

        # Penalty-based health score
        score = max(

            0,

            100
            - (low_stock * 2)
            - (dead_stock * 3)
            - (overstock * 1),

        )

        return InventoryHealthMetrics(

            health_score=score,

            total_products=total_products,

            low_stock_products=low_stock,

            dead_stock_products=dead_stock,

            overstock_products=overstock,

        )
