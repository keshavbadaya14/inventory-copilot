from pydantic import BaseModel
from datetime import datetime
from app.models.inventory_transaction import TransactionType
from datetime import date

class DashboardSummary(BaseModel):

    total_products: int

    active_products: int

    inactive_products: int

    total_warehouses: int

    active_warehouses: int

    total_inventory_units: int

    inventory_value: float

    low_stock_items: int

    out_of_stock_items: int

    reserved_units: int

    transactions_today: int

class InventoryHealth(BaseModel):

    healthy_products: int

    low_stock_products: int

    out_of_stock_products: int


from datetime import datetime


class RecentTransaction(BaseModel):

    transaction_id: int

    product_name: str

    warehouse_name: str

    transaction_type: TransactionType

    display_name: str

    direction: str

    quantity: int

    transaction_time: datetime

    remarks: str | None = None

class LowStockProduct(BaseModel):
    product_id: int
    product_name: str

    warehouse_id: int
    warehouse_name: str

    available_quantity: int
    reorder_level: int

    shortage: int

class TopMovingProduct(BaseModel):

    product_id: int

    product_name: str

    category: str

    total_units_moved: int

    transaction_count: int

class DashboardAlert(BaseModel):
    
    severity: str

    title: str

    message: str

class WarehouseSummary(BaseModel):
    warehouse_id: int
    warehouse_name: str

    total_products: int
    total_units: int

    inventory_value: float


class CategoryDistribution(BaseModel):
    """
    Inventory statistics grouped by category.
    """

    category: str

    total_products: int

    total_units: int

    inventory_value: float

class TransactionTrend(BaseModel):
    """
    Daily inventory transaction count.
    """

    date: date

    transactions: int


class DashboardResponse(BaseModel):

    summary: DashboardSummary

    inventory_health: InventoryHealth

    warehouse_summary: list[WarehouseSummary]

    recent_transactions: list[RecentTransaction]

    low_stock_products: list[LowStockProduct]

    top_products: list[TopMovingProduct]

    alerts: list[DashboardAlert]

    category_distribution: list[CategoryDistribution]

    transaction_trend: list[TransactionTrend]