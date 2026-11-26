from sqlalchemy import select, func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse

from app.models.inventory_transaction import InventoryTransaction


class ProductListTool:
    """Lists products in the company catalog."""

    name = "ProductListTool"
    description = (
        "Lists all products with SKU, name, category, price, "
        "reorder level, and active status."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> str:
        rows = self.db.execute(
            select(Product).order_by(Product.name)
        ).scalars().all()
        if not rows:
            return "No products are currently configured."

        lines = [
            (
                f"- {row.name} (SKU {row.sku}) | {row.category} | "
                f"unit price {float(row.unit_price):.2f} | "
                f"description: {row.description or 'not provided'} | "
                f"reorder level {row.reorder_level} | "
                f"{'active' if row.is_active else 'inactive'}"
            )
            for row in rows
        ]
        return f"Products ({len(rows)}):\n" + "\n".join(lines)


class WarehouseListTool:
    """Lists company warehouses."""

    name = "WarehouseListTool"
    description = (
        "Lists all warehouses with their code, name, city, "
        "state, country, and active status."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> str:
        rows = self.db.execute(
            select(Warehouse).order_by(Warehouse.name)
        ).scalars().all()
        if not rows:
            return "No warehouses are currently configured."

        lines = [
            (
                f"- {row.name} (code {row.code}) | "
                f"{row.address}, {row.city}, {row.state}, {row.country} | "
                f"{'active' if row.is_active else 'inactive'}"
            )
            for row in rows
        ]
        return f"Warehouses ({len(rows)}):\n" + "\n".join(lines)


class CurrentStockTool:
    """Reports current stock by product and warehouse."""

    name = "CurrentStockTool"
    description = (
        "Returns product and warehouse stock records with total, reserved, "
        "available, reorder level, and available-stock value. The result "
        "is capped at 100 records and reports whether it was truncated."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> dict:
        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Product.category,
                Product.unit_price,
                Product.reorder_level,
                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),
                Inventory.quantity,
                Inventory.reserved_quantity,
                Inventory.available_quantity,
                (
                    Inventory.available_quantity * Product.unit_price
                ).label("available_stock_value"),
            )
            .select_from(Inventory)
            .join(Product, Inventory.product_id == Product.id)
            .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
            .order_by(Product.name, Warehouse.name)
            .limit(100)
        )
        total_records = self.db.scalar(
            select(func.count(Inventory.id))
        ) or 0
        rows = self.db.execute(statement).all()

        return {
            "total_records": total_records,
            "returned_records": len(rows),
            "truncated": total_records > len(rows),
            "records": [
                {
                    "product_id": row.product_id,
                    "product_name": row.product_name,
                    "sku": row.sku,
                    "category": row.category,
                    "unit_price": float(row.unit_price),
                    "reorder_level": row.reorder_level,
                    "warehouse_id": row.warehouse_id,
                    "warehouse_name": row.warehouse_name,
                    "quantity": row.quantity,
                    "reserved_quantity": row.reserved_quantity,
                    "available_quantity": row.available_quantity,
                    "available_stock_value": float(
                        row.available_stock_value
                    ),
                }
                for row in rows
            ],
        }


class DashboardOverviewTool:
    """Summarizes current dashboard metrics, alerts, and activity."""

    name = "DashboardOverviewTool"
    description = (
        "Returns current dashboard metrics, inventory health, warehouse "
        "summary, current alerts, low-stock examples, and recent activity."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> dict:
        from app.services.dashboard_service import DashboardService

        dashboard = DashboardService(self.db).get_dashboard()
        summary = dashboard.summary.model_dump(mode="json")
        summary.pop("transactions_today", None)
        return {
            "summary": summary,
            "inventory_health": dashboard.inventory_health.model_dump(
                mode="json"
            ),
            "warehouse_summary": [
                row.model_dump(mode="json")
                for row in dashboard.warehouse_summary[:10]
            ],
            "alerts": [
                row.model_dump(mode="json")
                for row in dashboard.alerts[:20]
            ],
            "low_stock_products": [
                row.model_dump(mode="json")
                for row in dashboard.low_stock_products[:20]
            ],
            "top_products": [
                row.model_dump(mode="json")
                for row in dashboard.top_products[:10]
            ],
            "recent_transactions": [
                row.model_dump(mode="json")
                for row in dashboard.recent_transactions[:10]
            ],
        }


class AnalyticsOverviewTool:
    """Returns the application's current analytics data."""

    name = "AnalyticsOverviewTool"
    description = (
        "Returns current inventory analytics including inventory value, "
        "purchase and sales trends, warehouse and category performance, "
        "top moving products, and low-stock trend."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> dict:
        from app.services.analytics_service import AnalyticsService

        analytics = AnalyticsService(self.db).get_analytics()
        return {
            "summary": analytics.summary.model_dump(mode="json"),
            "inventory_value_trend": [
                row.model_dump(mode="json")
                for row in analytics.inventory_value_trend[-30:]
            ],
            "purchase_sales_trend": [
                row.model_dump(mode="json")
                for row in analytics.purchase_sales_trend[-30:]
            ],
            "warehouse_analytics": [
                row.model_dump(mode="json")
                for row in analytics.warehouse_analytics[:10]
            ],
            "category_analytics": [
                row.model_dump(mode="json")
                for row in analytics.category_analytics[:10]
            ],
            "top_products": [
                row.model_dump(mode="json")
                for row in analytics.top_products[:10]
            ],
            "low_stock_trend": [
                row.model_dump(mode="json")
                for row in analytics.low_stock_trend[-30:]
            ],
        }


class TransactionActivityTool:
    """Returns recent inventory transactions."""

    name = "TransactionActivityTool"
    description = (
        "Returns the 20 most recent inventory movements, or movements in a "
        "requested date range, including product, warehouse, movement type, "
        "quantity, date, and remarks."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(
        self,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[dict]:
        statement = (
            select(
                InventoryTransaction.id.label("transaction_id"),
                InventoryTransaction.transaction_type,
                InventoryTransaction.quantity,
                InventoryTransaction.remarks,
                InventoryTransaction.created_at,
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),
            )
            .select_from(InventoryTransaction)
            .join(
                Inventory,
                InventoryTransaction.inventory_id == Inventory.id,
            )
            .join(Product, Inventory.product_id == Product.id)
            .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
            .order_by(InventoryTransaction.created_at.desc())
            .limit(20)
        )
        if start_date is not None:
            statement = statement.where(
                InventoryTransaction.created_at >= start_date
            )
        if end_date is not None:
            statement = statement.where(
                InventoryTransaction.created_at < end_date
            )
        rows = self.db.execute(statement).all()

        return [
            {
                "transaction_id": row.transaction_id,
                "transaction_type": row.transaction_type.value,
                "quantity": row.quantity,
                "remarks": row.remarks,
                "created_at": row.created_at.isoformat(),
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,
            }
            for row in rows
        ]


class LowStockTool:
    """
    Finds inventory records where available stock is below
    the product's reorder level.
    """

    name = "LowStockTool"

    description = (
        "Finds products whose available inventory is below "
        "their reorder level. Returns current stock, reorder "
        "level, stock deficit, recommended reorder quantity, "
        "and estimated purchase cost."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> list[dict]:
        """
        Return all currently low-stock inventory records.
        """

        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Product.category,

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                Inventory.available_quantity.label(
                    "current_stock"
                ),

                Product.reorder_level.label(
                    "reorder_level"
                ),

                (
                    Product.reorder_level
                    - Inventory.available_quantity
                ).label(
                    "stock_deficit"
                ),

                (
                    Product.reorder_level * 2
                    - Inventory.available_quantity
                ).label(
                    "recommended_reorder_quantity"
                ),

                Product.unit_price.label(
                    "unit_price"
                ),

                (
                    (
                        Product.reorder_level * 2
                        - Inventory.available_quantity
                    )
                    * Product.unit_price
                ).label(
                    "estimated_purchase_cost"
                ),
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
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "category": row.category,

                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,

                "current_stock": row.current_stock,
                "reorder_level": row.reorder_level,
                "stock_deficit": row.stock_deficit,

                "recommended_reorder_quantity": (
                    row.recommended_reorder_quantity
                ),

                "unit_price": float(row.unit_price),
                "estimated_purchase_cost": float(
                    row.estimated_purchase_cost
                ),
            }
            for row in rows
        ]


class OverstockTool:
    """Finds inventory above twice the product reorder level."""

    name = "OverstockTool"
    description = (
        "Finds product and warehouse records whose available stock is "
        "more than twice the product reorder level, with current quantity "
        "and units above that threshold."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> list[dict]:
        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),
                Inventory.available_quantity,
                Product.reorder_level,
                (
                    Inventory.available_quantity
                    - Product.reorder_level * 2
                ).label("excess_units"),
            )
            .select_from(Inventory)
            .join(Product, Inventory.product_id == Product.id)
            .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
            .where(
                Inventory.available_quantity
                > Product.reorder_level * 2
            )
            .order_by(
                (
                    Inventory.available_quantity
                    - Product.reorder_level * 2
                ).desc()
            )
        )
        rows = self.db.execute(statement).all()

        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,
                "available_quantity": row.available_quantity,
                "reorder_level": row.reorder_level,
                "excess_units": row.excess_units,
            }
            for row in rows
        ]


class InventorySnapshotTool:
    """
    Provides a high-level snapshot of the current inventory.
    """

    name = "InventorySnapshotTool"

    description = (
        "Returns the current inventory snapshot including "
        "total units, total inventory value, number of "
        "products, and number of warehouses."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> dict:
        """
        Return current inventory summary.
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
                    func.distinct(Product.id)
                ).label("total_products"),

                func.count(
                    func.distinct(Warehouse.id)
                ).label("total_warehouses"),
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

        row = self.db.execute(statement).one()

        return {
            "total_units": row.total_units,
            "inventory_value": float(
                row.inventory_value
            ),
            "total_products": row.total_products,
            "total_warehouses": row.total_warehouses,
        }


class InventoryRiskTool:
    """Combines current inventory conditions into a risk report."""

    name = "InventoryRiskTool"
    description = (
        "Summarizes low stock, out-of-stock, overstock, dead stock, "
        "transfer opportunities, and dashboard alerts. Returns exact "
        "counts plus up to 10 examples of each risk type."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> dict:
        low_stock = LowStockTool(self.db).execute()
        overstock = OverstockTool(self.db).execute()
        dead_stock = DeadStockTool(self.db).execute()
        transfers = TransferRecommendationTool(self.db).execute()
        from app.services.dashboard_service import DashboardService

        dashboard_alerts = DashboardService(self.db).get_alerts()

        return {
            "counts": {
                "low_stock_locations": len(low_stock),
                "out_of_stock_locations": sum(
                    item["current_stock"] == 0 for item in low_stock
                ),
                "overstock_locations": len(overstock),
                "dead_stock_locations": len(dead_stock),
                "transfer_opportunities": len(transfers),
                "dashboard_alerts": len(dashboard_alerts),
            },
            "examples": {
                "low_stock": low_stock[:10],
                "overstock": overstock[:10],
                "dead_stock": dead_stock[:10],
                "transfers": transfers[:10],
                "dashboard_alerts": [
                    alert.model_dump(mode="json")
                    for alert in dashboard_alerts[:10]
                ],
            },
            "truncated": {
                "low_stock": len(low_stock) > 10,
                "overstock": len(overstock) > 10,
                "dead_stock": len(dead_stock) > 10,
                "transfers": len(transfers) > 10,
                "dashboard_alerts": len(dashboard_alerts) > 10,
            },
        }


class DeadStockTool:
    """
    Finds inventory that has had no sales/movement recently.
    """

    name = "DeadStockTool"

    description = (
        "Finds products that have had no recent inventory movement. "
        "Returns the product, warehouse, current stock, and the "
        "date of the most recent inventory transaction."
    )

    def __init__(
        self,
        db: Session,
        days: int = 180,
    ):
        self.db = db
        self.days = days

    def execute(self) -> list[dict]:
        """
        Find inventory records whose most recent transaction
        is older than the configured dead-stock threshold.
        """

        now = datetime.now(timezone.utc)
        cutoff_date = now - timedelta(days=self.days)

        latest_transaction = (
            select(
                InventoryTransaction.inventory_id.label(
                    "inventory_id"
                ),
                func.max(
                    InventoryTransaction.created_at
                ).label("last_movement"),
            )
            .group_by(
                InventoryTransaction.inventory_id
            )
            .subquery()
        )

        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,
                Product.category,

                Warehouse.id.label("warehouse_id"),
                Warehouse.name.label("warehouse_name"),

                Inventory.available_quantity.label(
                    "current_stock"
                ),

                latest_transaction.c.last_movement,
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

            .outerjoin(
                latest_transaction,
                Inventory.id
                == latest_transaction.c.inventory_id,
            )

            .where(
                Inventory.available_quantity > 0
            )

            .where(
                (
                    latest_transaction.c.last_movement
                    < cutoff_date
                )
                |
                (
                    latest_transaction.c.last_movement.is_(None)
                )
            )

            .order_by(
                Inventory.available_quantity.desc()
            )
        )

        rows = self.db.execute(statement).all()

        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "category": row.category,

                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,

                "current_stock": row.current_stock,

                "last_movement": (
                    row.last_movement.isoformat()
                    if row.last_movement
                    else None
                ),

                "dead_stock_days": (
                    (
                        now
                        - (
                            row.last_movement.replace(
                                tzinfo=timezone.utc
                            )
                            if row.last_movement.tzinfo is None
                            else row.last_movement
                        )
                    ).days
                    if row.last_movement
                    else None
                ),
            }
            for row in rows
        ]

class TransferRecommendationTool:
    """
    Identifies possible inventory transfers between warehouses.

    A transfer is recommended when:

    1. A warehouse has a product below its reorder level.
    2. Another warehouse has the same product above its reorder level.
    3. The source warehouse has available excess stock.
    """

    name = "TransferRecommendationTool"

    description = (
        "Finds possible inventory transfers between warehouses. "
        "Identifies warehouses with low stock and other warehouses "
        "holding excess stock of the same product. Returns the "
        "source warehouse, destination warehouse, product, "
        "available excess, shortage, and recommended transfer quantity."
    )

    def __init__(self, db: Session):
        self.db = db

    def execute(self) -> list[dict]:
        """
        Find transfer opportunities for currently low-stock products.
        """

        source = Inventory.__table__.alias("source")
        destination = Inventory.__table__.alias("destination")

        source_warehouse = Warehouse.__table__.alias(
            "source_warehouse"
        )

        destination_warehouse = Warehouse.__table__.alias(
            "destination_warehouse"
        )

        source_excess = (
            source.c.available_quantity
            - Product.reorder_level
        )

        destination_shortage = (
            Product.reorder_level
            - destination.c.available_quantity
        )

        recommended_quantity = func.least(
            source_excess,
            destination_shortage,
        )

        statement = (
            select(
                Product.id.label("product_id"),
                Product.name.label("product_name"),
                Product.sku,

                source.c.warehouse_id.label(
                    "source_warehouse_id"
                ),

                source_warehouse.c.name.label(
                    "source_warehouse_name"
                ),

                destination.c.warehouse_id.label(
                    "destination_warehouse_id"
                ),

                destination_warehouse.c.name.label(
                    "destination_warehouse_name"
                ),

                source.c.available_quantity.label(
                    "source_stock"
                ),

                destination.c.available_quantity.label(
                    "destination_stock"
                ),

                Product.reorder_level.label(
                    "reorder_level"
                ),

                source_excess.label(
                    "source_excess"
                ),

                destination_shortage.label(
                    "destination_shortage"
                ),

                recommended_quantity.label(
                    "recommended_transfer_quantity"
                ),
            )

            .select_from(source)

            .join(
                Product,
                source.c.product_id == Product.id,
            )

            .join(
                source_warehouse,
                source.c.warehouse_id
                == source_warehouse.c.id,
            )

            .join(
                destination,
                source.c.product_id
                == destination.c.product_id,
            )

            .join(
                destination_warehouse,
                destination.c.warehouse_id
                == destination_warehouse.c.id,
            )

            .where(
                source.c.warehouse_id
                != destination.c.warehouse_id
            )

            # Source has excess stock
            .where(
                source.c.available_quantity
                > Product.reorder_level
            )

            # Destination needs stock
            .where(
                destination.c.available_quantity
                < Product.reorder_level
            )

            .order_by(
                destination_shortage.desc(),
                source_excess.desc(),
            )
        )

        rows = self.db.execute(statement).all()

        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,

                "source_warehouse_id": (
                    row.source_warehouse_id
                ),

                "source_warehouse_name": (
                    row.source_warehouse_name
                ),

                "destination_warehouse_id": (
                    row.destination_warehouse_id
                ),

                "destination_warehouse_name": (
                    row.destination_warehouse_name
                ),

                "source_stock": row.source_stock,

                "destination_stock": (
                    row.destination_stock
                ),

                "reorder_level": row.reorder_level,

                "source_excess": row.source_excess,

                "destination_shortage": (
                    row.destination_shortage
                ),

                "recommended_transfer_quantity": (
                    row.recommended_transfer_quantity
                ),
            }
            for row in rows
        ]