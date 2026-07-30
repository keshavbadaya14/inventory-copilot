from typing import Generic, TypeVar
from pydantic import BaseModel
from pydantic.generics import GenericModel

T = TypeVar("T")


class PaginationInfo(BaseModel):

    page: int

    page_size: int

    total_items: int

    total_pages: int


class PaginatedResponse(GenericModel, Generic[T]):

    items: list[T]

    pagination: PaginationInfo

class SelectOption(BaseModel):
    id: int
    name: str

class InventoryOption(BaseModel):
    """
    Inventory option for dropdowns.
    """

    id: int

    label: str