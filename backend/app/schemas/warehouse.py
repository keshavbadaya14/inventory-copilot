from pydantic import BaseModel, ConfigDict


class WarehouseBase(BaseModel):

    code: str
    name: str
    city: str
    state: str
    country: str
    address: str
    is_active: bool = True

class WarehouseCreate(WarehouseBase):
    pass

from datetime import datetime


class WarehouseResponse(WarehouseBase):

    id: int

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )