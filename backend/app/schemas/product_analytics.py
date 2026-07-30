from datetime import datetime

from pydantic import BaseModel

class ProductAnalyticsSummary(BaseModel):
    """
    Overall statistics for a product.
    """

    total_stock: int

    reserved_stock: int

    available_stock: int

    inventory_value: float

    warehouse_count: int

    transaction_count: int

    last_transaction: datetime | None


class ProductWarehouseDistribution(BaseModel):
    """
    Stock distribution across warehouses.
    """

    warehouse_id: int

    warehouse_name: str

    quantity: int

    reserved_quantity: int

    available_quantity: int

    inventory_value: float

class ProductRecentTransaction(BaseModel):
    """
    Recent movements of the product.
    """

    transaction_id: int

    transaction_type: str

    quantity: int

    warehouse_name: str

    remarks: str | None

    created_at: datetime

class ProductInfo(BaseModel):
    """
    Product information.
    """

    id: int

    sku: str

    name: str

    category: str

    unit_price: float

    reorder_level: int

    is_active: bool

class ProductAnalyticsResponse(BaseModel):
    """
    Complete analytics response.
    """

    product: ProductInfo

    summary: ProductAnalyticsSummary

    warehouse_distribution: list[ProductWarehouseDistribution]

    recent_transactions: list[ProductRecentTransaction]