from app.repositories.warehouse_analytics_repository import (
    WarehouseAnalyticsRepository,
)

from app.schemas.warehouse_analytics import *

from app.exceptions.warehouse import (
    WarehouseNotFoundError,
)

class WarehouseAnalyticsService:

    def __init__(self, db):

        self.repository = WarehouseAnalyticsRepository(db)


    def get_warehouse_analytics(
        self,
        warehouse_id: int,
    ):

        warehouse = self.repository.get_warehouse(
            warehouse_id
        )

        if warehouse is None:
            raise WarehouseNotFoundError(
                warehouse_id
            )

        return WarehouseAnalyticsResponse(

            warehouse=self.get_warehouse_info(
                warehouse
            ),

            summary=self.get_summary(
                warehouse_id
            ),

            top_products=self.get_top_products(
                warehouse_id
            ),

            low_stock_products=self.get_low_stock_products(
                warehouse_id
            ),

            recent_transactions=self.get_recent_transactions(
                warehouse_id
            ),

        )
    
    def get_warehouse_info(
        self,
        warehouse,
    ):

        return WarehouseInfo(

            id=warehouse.id,

            code=warehouse.code,

            name=warehouse.name,

            city=warehouse.city,

            state=warehouse.state,

            country=warehouse.country,

            is_active=warehouse.is_active,

        )
    
    def get_summary(
        self,
        warehouse_id: int,
    ):

        row = self.repository.get_summary(
            warehouse_id
        )

        return WarehouseAnalyticsSummary(

            total_products=row.total_products or 0,

            total_units=row.total_units or 0,

            reserved_units=row.reserved_units or 0,

            available_units=row.available_units or 0,

            inventory_value=float(
                row.inventory_value or 0
            ),

            transaction_count=row.transaction_count or 0,

            last_transaction=row.last_transaction,

        )
    
    def get_top_products(
        self,
        warehouse_id: int,
    ):

        rows = self.repository.get_top_products(
            warehouse_id
        )

        return [

            WarehouseTopProduct(

                product_id=row.product_id,

                product_name=row.product_name,

                category=row.category,

                available_quantity=row.available_quantity,

                inventory_value=float(
                    row.inventory_value
                ),

            )

            for row in rows

        ]
    
    def get_low_stock_products(
        self,
        warehouse_id: int,
    ):

        rows = self.repository.get_low_stock_products(
            warehouse_id
        )

        return [

            WarehouseLowStockProduct(

                product_id=row.product_id,

                product_name=row.product_name,

                available_quantity=row.available_quantity,

                reorder_level=row.reorder_level,

                shortage=(
                    row.reorder_level
                    -
                    row.available_quantity
                ),

            )

            for row in rows

        ]
    
    def get_recent_transactions(
        self,
        warehouse_id: int,
    ):

        rows = self.repository.get_recent_transactions(
            warehouse_id
        )

        return [

            WarehouseRecentTransaction(

                transaction_id=row.transaction_id,

                product_name=row.product_name,

                transaction_type=row.transaction_type,

                quantity=row.quantity,

                remarks=row.remarks,

                created_at=row.created_at,

            )

            for row in rows

        ]