from datetime import datetime
from pydantic import BaseModel
from app.models.enums import TransactionType

class WarehouseInfo(BaseModel):

    id: int

    code: str

    name: str

    city: str

    state: str

    country: str

    is_active: bool

class WarehouseAnalyticsSummary(BaseModel):

    total_products: int

    total_units: int

    reserved_units: int

    available_units: int

    inventory_value: float

    transaction_count: int

    last_transaction: datetime | None

# we will implement it later 
class WarehouseCategoryDistribution(BaseModel):

    category: str

    total_products: int

    total_units: int

    inventory_value: float

class WarehouseTopProduct(BaseModel):

    product_id: int

    product_name: str

    category: str

    available_quantity: int

    inventory_value: float

class WarehouseLowStockProduct(BaseModel):

    product_id: int

    product_name: str

    available_quantity: int

    reorder_level: int

    shortage: int


class WarehouseRecentTransaction(BaseModel):

    transaction_id: int

    product_name: str

    transaction_type: TransactionType

    quantity: int

    remarks: str | None

    created_at: datetime

class WarehouseAnalyticsResponse(BaseModel):

    warehouse: WarehouseInfo

    summary: WarehouseAnalyticsSummary

    top_products: list[
        WarehouseTopProduct
    ]

    low_stock_products: list[
        WarehouseLowStockProduct
    ]

    recent_transactions: list[
        WarehouseRecentTransaction
    ]