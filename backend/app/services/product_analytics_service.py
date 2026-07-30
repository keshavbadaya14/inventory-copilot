from app.repositories.product_analytics_repository import (
    ProductAnalyticsRepository,
)

from app.exceptions.product import ProductNotFoundError

from app.schemas.product_analytics import (
    ProductAnalyticsResponse,
    ProductAnalyticsSummary,
    ProductWarehouseDistribution,
    ProductRecentTransaction,
    ProductInfo,
)

from sqlalchemy.orm import Session

class ProductAnalyticsService:

    def __init__(self, db: Session):

        self.repository = ProductAnalyticsRepository(db)


    def get_product_analytics(
        self,
        product_id: int,
    ):
        
        product = self.repository.get_product(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)
        
        # Product Summary :- 
        summary = self.repository.get_product_summary(
            product_id
        )

        
        product_summary = ProductAnalyticsSummary(

            total_stock=summary.total_stock or 0,

            reserved_stock=summary.reserved_stock or 0,

            available_stock=summary.available_stock or 0,

            inventory_value=float(
                summary.inventory_value or 0
            ),

            warehouse_count=summary.warehouse_count,

            transaction_count=summary.transaction_count,

            last_transaction=summary.last_transaction,

        )

        # Warehouse Distribution :- 
        warehouse_rows = (
            self.repository.get_warehouse_distribution(
                product_id
            )
        )

        warehouse_distribution = []

        for row in warehouse_rows:

            warehouse_distribution.append(

                ProductWarehouseDistribution(

                    warehouse_id=row.id,

                    warehouse_name=row.name,

                    quantity=row.quantity,

                    reserved_quantity=row.reserved_quantity,

                    available_quantity=row.available_quantity,

                    inventory_value=float(
                        row.inventory_value
                    ),

                )

            )
            

        # Recent Transactions :- 
        transaction_rows = (
            self.repository.get_recent_transactions(
                product_id
            )
        )

        recent_transactions = []

        for row in transaction_rows:

            recent_transactions.append(

                ProductRecentTransaction(

                    transaction_id=row.id,

                    transaction_type=row.transaction_type,

                    quantity=row.quantity,

                    warehouse_name=row.warehouse_name,

                    remarks=row.remarks,

                    created_at=row.created_at,

                )

            )


        return ProductAnalyticsResponse(

            product=ProductInfo(

                id=product.id,

                sku=product.sku,

                name=product.name,

                category=product.category,

                unit_price=float(
                    product.unit_price
                ),

                reorder_level=product.reorder_level,

                is_active=product.is_active,

            ),

            summary=product_summary,

            warehouse_distribution=warehouse_distribution,

            recent_transactions=recent_transactions,

        )