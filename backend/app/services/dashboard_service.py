from sqlalchemy.orm import Session

from app.repositories.dashboard_repository import DashboardRepository
from app.schemas.dashboard import (
    DashboardSummary,
    DashboardResponse,
    InventoryHealth,
    WarehouseSummary,
    LowStockProduct,
    RecentTransaction,
    TopMovingProduct,
    DashboardAlert,
    CategoryDistribution,
    TransactionTrend
)

from app.models.inventory_transaction import TransactionType


TRANSACTION_DETAILS = {

    TransactionType.INITIAL_STOCK: {
        "display_name": "Initial Stock",
        "direction": "IN",
    },

    TransactionType.PURCHASE: {
        "display_name": "Purchase",
        "direction": "IN",
    },

    TransactionType.SALE: {
        "display_name": "Sale",
        "direction": "OUT",
    },

    TransactionType.RETURN: {
        "display_name": "Return",
        "direction": "IN",
    },

    TransactionType.DAMAGE: {
        "display_name": "Damaged Stock",
        "direction": "OUT",
    },

    TransactionType.ADJUSTMENT: {
        "display_name": "Inventory Adjustment",
        "direction": "NEUTRAL",
    },

    TransactionType.TRANSFER_IN: {
        "display_name": "Transfer In",
        "direction": "IN",
    },

    TransactionType.TRANSFER_OUT: {
        "display_name": "Transfer Out",
        "direction": "OUT",
    },
}

class DashboardService:

    def __init__(self, db: Session):
        self.repository = DashboardRepository(db)

    def get_dashboard_summary(self) -> DashboardSummary:

        return DashboardSummary(
            total_products=self.repository.get_total_products(),
            active_products=self.repository.get_active_products(),
            inactive_products=self.repository.get_inactive_products(),
            total_warehouses=self.repository.get_total_warehouses(),
            active_warehouses=self.repository.get_active_warehouses(),
            total_inventory_units=self.repository.get_total_inventory_units(),
            inventory_value=self.repository.get_inventory_value(),
            low_stock_items=self.repository.get_low_stock_items(),
            out_of_stock_items=self.repository.get_out_of_stock_items(),
            reserved_units=self.repository.get_reserved_units(),
            transactions_today=0,      
        )
    
    def get_inventory_health(self) -> InventoryHealth:

        low_stock = self.repository.get_low_stock_items()

        out_of_stock = self.repository.get_out_of_stock_items()

        healthy = (
            self.repository.get_total_inventory_records()
            - low_stock
            - out_of_stock
        )

        return InventoryHealth(
            healthy_products=max(healthy, 0),
            low_stock_products=low_stock,
            out_of_stock_products=out_of_stock,
        )
    
    def get_dashboard(self) -> DashboardResponse:

        return DashboardResponse(
            summary=self.get_dashboard_summary(),
            inventory_health=self.get_inventory_health(),
            warehouse_summary=self.get_warehouse_summary(),
            recent_transactions=self.get_recent_transactions(),
            low_stock_products=self.get_low_stock_products(),
            top_products=self.get_top_products(),
            alerts=self.get_alerts(),
            category_distribution=self.get_category_distribution(),
            transaction_trend=self.get_transaction_trend(),
        )
    
    def get_warehouse_summary(self):

        rows = self.repository.get_warehouse_summary()

        result = []

        for row in rows:

            result.append(
                WarehouseSummary(
                    warehouse_id=row.id,
                    warehouse_name=row.name,
                    total_products=row.products,
                    total_units=row.units,
                    inventory_value=float(
                        row.inventory_value or 0
                    ),
                )
            )

        return result
    
    def get_low_stock_products(self):

        rows = self.repository.get_low_stock_products()

        result = []

        for row in rows:

            result.append(
                LowStockProduct(
                    product_id=row.product_id,
                    product_name=row.product_name,

                    warehouse_id=row.warehouse_id,
                    warehouse_name=row.warehouse_name,

                    available_quantity=row.available_quantity,
                    reorder_level=row.reorder_level,

                    shortage=(
                        row.reorder_level
                        - row.available_quantity
                    ),
                )
            )

        return result
    
    def get_recent_transactions(self):

        rows = self.repository.get_recent_transactions()

        result = []

        for row in rows:

            transaction = TRANSACTION_DETAILS[row.transaction_type]

            result.append(

                RecentTransaction(

                    transaction_id=row.transaction_id,

                    product_name=row.product_name,

                    warehouse_name=row.warehouse_name,

                    transaction_type=row.transaction_type,

                    display_name=transaction["display_name"],

                    direction=transaction["direction"],

                    quantity=row.quantity,

                    transaction_time=row.transaction_time,

                    remarks=row.remarks,
                )
            )

        return result
    
    def get_top_products(self):

        rows = self.repository.get_top_moving_products()

        result = []

        for row in rows:

            result.append(

                TopMovingProduct(

                    product_id=row.id,

                    product_name=row.name,

                    category=row.category,

                    total_units_moved=row.total_units_moved,

                    transaction_count=row.transaction_count,

                )

            )

        return result
    
    def get_alerts(self) -> list[DashboardAlert]:

        alerts = []

        # -----------------------------
        # 1. Out of Stock
        # -----------------------------
        out_of_stock = self.repository.get_out_of_stock_products()

        for row in out_of_stock:

            alerts.append(
                DashboardAlert(
                    severity="HIGH",
                    title="Out of Stock",
                    message=(
                        f"{row.name} is out of stock in "
                        f"{row.warehouse_name}."
                    ),
                )
            )

        # -----------------------------
        # 2. Low Stock
        # -----------------------------
        low_stock = self.repository.get_low_stock_products()

        for row in low_stock:

            if row.available_quantity == 0:
                continue

            alerts.append(
                DashboardAlert(
                    severity="MEDIUM",
                    title="Low Stock",
                    message=(
                        f"{row.product_name} has only "
                        f"{row.available_quantity} units left in "
                        f"{row.warehouse_name} "
                        f"(Reorder Level: {row.reorder_level})."
                    ),
                )
            )

        # -----------------------------
        # 3. Inactive Product
        # -----------------------------
        inactive_products = (
            self.repository.get_inactive_products_with_inventory()
        )

        for row in inactive_products:

            alerts.append(
                DashboardAlert(
                    severity="MEDIUM",
                    title="Inactive Product",
                    message=(
                        f"{row.name} is inactive but still has "
                        f"{row.available_quantity} units in inventory."
                    ),
                )
            )

        # -----------------------------
        # 4. Inactive Warehouse
        # -----------------------------
        inactive_warehouses = (
            self.repository.get_inactive_warehouses_with_inventory()
        )

        for row in inactive_warehouses:

            alerts.append(
                DashboardAlert(
                    severity="LOW",
                    title="Inactive Warehouse",
                    message=(
                        f"{row.name} is inactive but still stores "
                        f"{row.units} units."
                    ),
                )
            )

        # -----------------------------
        # 5. High Reserved Stock
        # -----------------------------
        reserved = self.repository.get_high_reserved_inventory()

        for row in reserved:

            percentage = round(
                row.reserved_quantity * 100 / row.quantity
            )

            alerts.append(
                DashboardAlert(
                    severity="MEDIUM",
                    title="High Reserved Stock",
                    message=(
                        f"{row.name} in {row.warehouse_name} has "
                        f"{percentage}% of stock reserved."
                    ),
                )
            )

        return alerts
    

    def get_category_distribution(self):

        rows = self.repository.get_category_distribution()

        categories = []

        for row in rows:

            categories.append(

                CategoryDistribution(

                    category=row.category,

                    total_products=row.total_products,

                    total_units=row.total_units or 0,

                    inventory_value=float(
                        row.inventory_value or 0
                    ),

                )

            )

        return categories
    
    def get_transaction_trend(self):

        rows = self.repository.get_transaction_trend()

        trend = []

        for row in rows:

            trend.append(

                TransactionTrend(

                    date=row.date,

                    transactions=row.transactions,

                )

            )

        return trend
    