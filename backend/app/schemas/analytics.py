from datetime import date
from pydantic import BaseModel


# -----------------------------
# Summary
# -----------------------------

class AnalyticsSummary(BaseModel):
    total_inventory_value: float
    total_inventory_units: int
    total_purchase_units: int
    total_sales_units: int
    net_inventory_change: int
    average_inventory_value: float


# -----------------------------
# Inventory Value Trend
# -----------------------------

class InventoryValueTrend(BaseModel):
    date: date
    inventory_value: float


# -----------------------------
# Purchase vs Sales
# -----------------------------

class PurchaseSalesTrend(BaseModel):
    date: date
    purchases: int
    sales: int


# -----------------------------
# Warehouse Analytics
# -----------------------------

class WarehouseAnalytics(BaseModel):
    warehouse_id: int
    warehouse_name: str
    total_units: int
    total_products: int
    inventory_value: float


# -----------------------------
# Category Analytics
# -----------------------------

class CategoryAnalytics(BaseModel):
    category: str
    total_products: int
    total_units: int
    inventory_value: float


# -----------------------------
# Top Products
# -----------------------------

class TopProductAnalytics(BaseModel):
    product_id: int
    product_name: str
    category: str
    units_moved: int
    transaction_count: int


# -----------------------------
# Low Stock Trend
# -----------------------------

class LowStockTrend(BaseModel):
    date: date
    low_stock_items: int


# -----------------------------
# Final Response
# -----------------------------

class AnalyticsResponse(BaseModel):

    summary: AnalyticsSummary

    inventory_value_trend: list[InventoryValueTrend]

    purchase_sales_trend: list[PurchaseSalesTrend]

    warehouse_analytics: list[WarehouseAnalytics]

    category_analytics: list[CategoryAnalytics]

    top_products: list[TopProductAnalytics]

    low_stock_trend: list[LowStockTrend]