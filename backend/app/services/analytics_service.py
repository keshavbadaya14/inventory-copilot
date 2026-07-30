from sqlalchemy.orm import Session

from app.repositories.analytics_repository import (
    AnalyticsRepository,
)
from app.repositories.dashboard_repository import (
    DashboardRepository,
)

from app.schemas.analytics import (
    AnalyticsResponse,
    AnalyticsSummary,
    InventoryValueTrend,
    PurchaseSalesTrend,
    WarehouseAnalytics,
    CategoryAnalytics,
    TopProductAnalytics,
    LowStockTrend,
)


class AnalyticsService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.analytics_repository = AnalyticsRepository(db)

        self.dashboard_repository = DashboardRepository(db)

    def get_analytics(self) -> AnalyticsResponse:

        # Dashboard KPIs
        total_inventory_value = (
            self.dashboard_repository.get_inventory_value()
        )

        total_inventory_units = (
            self.dashboard_repository.get_total_inventory_units()
        )

        # Analytics KPIs
        movement_summary = (
            self.analytics_repository.get_inventory_movement_summary()
        )

        average_inventory_value = (
            self.analytics_repository.get_average_inventory_value()
        )

        # Charts
        inventory_value_trend = (
            self.analytics_repository.get_inventory_value_trend()
        )

        purchase_sales_trend = (
            self.analytics_repository.get_purchase_sales_trend()
        )

        warehouse_analytics = (
            self.analytics_repository.get_warehouse_performance()
        )

        category_analytics = (
            self.analytics_repository.get_category_analytics()
        )

        top_products = (
            self.analytics_repository.get_fast_moving_products()
        )

        low_stock_trend = (
            self.analytics_repository.get_low_stock_trend()
        )

        summary = AnalyticsSummary(

            total_inventory_value=
                total_inventory_value or 0,

            total_inventory_units=
                total_inventory_units or 0,

            total_purchase_units=
                movement_summary.purchase_units or 0,

            total_sales_units=
                movement_summary.sales_units or 0,

            net_inventory_change=
                (movement_summary.purchase_units or 0)
                - (movement_summary.sales_units or 0),

            average_inventory_value=
                average_inventory_value or 0,

        )

        return AnalyticsResponse(

            summary=summary,

            inventory_value_trend=[
                InventoryValueTrend(
                    date=row.date,
                    inventory_value=row.inventory_value or 0,
                )
                for row in inventory_value_trend
            ],

            purchase_sales_trend=[
                PurchaseSalesTrend(
                    date=row.date,
                    purchases=row.purchases or 0,
                    sales=row.sales or 0,
                )
                for row in purchase_sales_trend
            ],

            warehouse_analytics=[
                WarehouseAnalytics(
                    warehouse_id=row.warehouse_id,
                    warehouse_name=row.warehouse_name,
                    total_products=row.total_products or 0,
                    total_units=row.total_units or 0,
                    inventory_value=row.inventory_value or 0,
                )
                for row in warehouse_analytics
            ],

            category_analytics=[
                CategoryAnalytics(
                    category=row.category,
                    total_products=row.total_products or 0,
                    total_units=row.total_units or 0,
                    inventory_value=row.inventory_value or 0,
                )
                for row in category_analytics
            ],

            top_products=[
                TopProductAnalytics(
                    product_id=row.product_id,
                    product_name=row.product_name,
                    category=row.category,
                    units_moved=row.units_moved or 0,
                    transaction_count=row.transaction_count or 0,
                )
                for row in top_products
            ],

            low_stock_trend=[
                LowStockTrend(
                    date=row.date,
                    low_stock_items=row.low_stock_items or 0,
                )
                for row in low_stock_trend
            ],

        )