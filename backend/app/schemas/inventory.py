from pydantic import BaseModel, Field, ConfigDict


class InventoryCreate(BaseModel):
    """
    Create inventory for a product in a warehouse.
    """

    product_id: int
    warehouse_id: int

    quantity: int = Field(ge=0)
    reserved_quantity: int = Field(default=0, ge=0)


class InventoryResponse(BaseModel):
    """
    Inventory response schema.
    """

    id: int

    product_id: int
    product_name: str
    sku: str
    category: str

    warehouse_id: int
    warehouse_name: str

    quantity: int
    reserved_quantity: int
    available_quantity: int

    model_config = ConfigDict(
        from_attributes=True
    )

class InventoryUpdate(BaseModel):
    """
    Update stock quantity.
    """

    quantity: int = Field(ge=0)
    reserved_quantity: int = Field(ge=0)