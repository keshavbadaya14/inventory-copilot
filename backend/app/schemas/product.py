from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ProductBase(BaseModel):

    sku: str

    name: str

    description: str | None = None

    category: str

    unit_price: Decimal

    reorder_level: int

    is_active: bool = True

    model_config = ConfigDict(
        from_attributes=True
    )

class ProductCreate(ProductBase):
    """
    Schema used while creating a product.
    """
    pass

class ProductResponse(ProductBase):

    id: int

    created_at: datetime

    updated_at: datetime

class ProductUpdate(BaseModel):

    sku: str | None = None

    name: str | None = None

    description: str | None = None

    category: str | None = None

    unit_price: Decimal | None = None

    reorder_level: int | None = None

    is_active: bool | None = None