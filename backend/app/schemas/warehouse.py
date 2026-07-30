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

class WarehouseUpdate(WarehouseBase):
    
    code: str | None = None

    name: str | None = None

    city: str | None = None

    state: str | None = None

    country: str | None = None

    address: str | None = None

    is_active: bool | None = None

class WarehouseResponse(WarehouseBase):

    id: int

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )