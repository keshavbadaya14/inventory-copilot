from pydantic import BaseModel, Field, ConfigDict

from app.models.enums import TransactionType


class InventoryTransactionBase(BaseModel):
    """
    Common fields for inventory transactions.
    """

    transaction_type: TransactionType

    quantity: int = Field(gt=0)

    remarks: str | None = Field(
        default=None,
        max_length=500,
    )

class InventoryTransactionCreate(
    InventoryTransactionBase
):
    """
    Schema for creating an inventory transaction.
    """

    inventory_id: int = Field(gt=0)

from datetime import datetime


class InventoryTransactionResponse(
    InventoryTransactionBase
):
    """
    Response schema.
    """

    id: int

    product_id: int
    product_name: str
    sku: str

    warehouse_id: int
    warehouse_name: str

    quantity: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

class InventoryTransactionCreateResponse(BaseModel):
    id: int
    inventory_id: int
    transaction_type: TransactionType
    quantity: int
    remarks: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)