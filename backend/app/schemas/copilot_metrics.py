from pydantic import BaseModel


class InventorySnapshot(BaseModel):
    total_units: int
    inventory_value: float
    total_products: int
    total_warehouses: int


class InventoryHealthMetrics(BaseModel):
    health_score: int
    total_products: int
    low_stock_products: int
    dead_stock_products: int
    overstock_products: int


class LowStockProduct(BaseModel):
    product_id: int
    product_name: str
    category: str

    warehouse_id: int
    warehouse_name: str

    current_stock: int
    reorder_level: int

    stock_deficit: int

    recommended_reorder_quantity: int

    unit_price: float

    estimated_purchase_cost: float


class TransferCandidate(BaseModel):
    product_id: int
    product_name: str

    source_warehouse_id: int
    source_warehouse: str

    destination_warehouse_id: int
    destination_warehouse: str

    source_stock: int
    destination_stock: int

    reorder_level: int

    surplus_units: int
    required_units: int

    recommended_transfer: int


class DeadStockProduct(BaseModel):
    product_id: int
    product_name: str
    category: str

    current_stock: int

    unit_price: float

    inventory_value: float

    days_without_movement: int


class CopilotContext(BaseModel):

    inventory_snapshot: InventorySnapshot

    inventory_health: InventoryHealthMetrics

    low_stock_products: list[LowStockProduct]

    transfer_candidates: list[TransferCandidate]

    dead_stock_products: list[DeadStockProduct]