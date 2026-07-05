from pydantic import BaseModel, Field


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
    warehouse_id: int

    quantity: int
    reserved_quantity: int
    available_quantity: int

    class Config:
        from_attributes = True


class InventoryUpdate(BaseModel):
    """
    Update stock quantity.
    """

    quantity: int = Field(ge=0)
    reserved_quantity: int = Field(ge=0)