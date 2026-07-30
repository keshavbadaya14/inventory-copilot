from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.repositories.warehouse_repository import WarehouseRepository
from app.schemas.warehouse import (
    WarehouseCreate,
    WarehouseResponse,
    WarehouseUpdate
)
from app.exceptions.warehouse import (
    DuplicateWarehouseCodeError,
    WarehouseNotFoundError,
    WarehouseHasInventoryError
)

from app.schemas.common import (
    PaginationInfo,
    PaginatedResponse,
)

from app.schemas.common import SelectOption

from app.utils.pagination import create_pagination_info

class WarehouseService:

    def __init__(
        self,
        repository: WarehouseRepository,
    ):
        self.repository = repository

    def create_warehouse(self, warehouse_data: WarehouseCreate,) -> WarehouseResponse:

        existing_warehouse = self.repository.get_by_code(
            warehouse_data.code
        )

        if existing_warehouse is not None:
            raise DuplicateWarehouseCodeError(warehouse_data.code)
        
        warehouse = Warehouse(**warehouse_data.model_dump())

        warehouse = self.repository.create(warehouse)

        return WarehouseResponse.model_validate(warehouse)
    
    def get_warehouse(
        self,
        warehouse_id: int,
    ) -> WarehouseResponse:

        warehouse = self.repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise WarehouseNotFoundError(warehouse_id)

        return WarehouseResponse.model_validate(warehouse)
    
    def list_warehouses(self) -> list[Warehouse]:
        """
        Return all warehouses.
        """
        return self.repository.get_all()
    
    def get_warehouses(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        city: str | None = None,
        is_active: bool | None = None,
    ):
        
        warehouses = self.repository.get_warehouses(
            page=page,
            page_size=page_size,
            sort=sort,
            search=search,
            city=city,
            is_active=is_active,
        )

        total_items = self.repository.count_warehouses(
            search=search,
            city=city,
            is_active=is_active,
        )

        pagination = PaginationInfo(
            **create_pagination_info(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )
        )

        return PaginatedResponse[WarehouseResponse](

            items=[
                WarehouseResponse.model_validate(warehouse)
                for warehouse in warehouses
            ],

            pagination=pagination,

        )
    
    def update_warehouse(
        self,
        warehouse_id: int,
        warehouse_data: WarehouseUpdate,
    ) -> WarehouseResponse:

        warehouse = self.repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise WarehouseNotFoundError(warehouse_id)

        if (
            warehouse_data.code is not None
            and warehouse_data.code != warehouse.code
        ):
            existing = self.repository.get_by_code(warehouse_data.code)

            if existing:
                raise DuplicateWarehouseCodeError(
                    warehouse_data.code
                )

            warehouse.code = warehouse_data.code

        if warehouse_data.name is not None:
            warehouse.name = warehouse_data.name

        if warehouse_data.city is not None:
            warehouse.city = warehouse_data.city

        if warehouse_data.state is not None:
            warehouse.state = warehouse_data.state

        if warehouse_data.country is not None:
            warehouse.country = warehouse_data.country

        if warehouse_data.address is not None:
            warehouse.address = warehouse_data.address

        if warehouse_data.is_active is not None:
            warehouse.is_active = warehouse_data.is_active

        warehouse = self.repository.update(warehouse)

        return WarehouseResponse.model_validate(warehouse)
        
    def delete_warehouse(
        self,
        warehouse_id: int,
    ) -> None:

        warehouse = self.repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise WarehouseNotFoundError(warehouse_id)

        if self.repository.has_inventory(warehouse_id):
            raise WarehouseHasInventoryError()

        self.repository.delete(warehouse)

    def set_warehouse_status(
        self,
        warehouse_id: int,
        is_active: bool,
    ) -> WarehouseResponse:

        warehouse = self.repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise WarehouseNotFoundError(warehouse_id)

        warehouse.is_active = is_active

        warehouse = self.repository.update(warehouse)

        return WarehouseResponse.model_validate(warehouse)

    def get_warehouse_options(self):

        return [
            SelectOption(**item)
            for item in self.repository.get_warehouse_options()
        ]