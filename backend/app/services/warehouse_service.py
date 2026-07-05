from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.repositories.warehouse_repository import WarehouseRepository
from app.schemas.warehouse import (
    WarehouseCreate,
)
from app.exceptions.warehouse import (
    DuplicateWarehouseCodeError,
    WarehouseNotFoundError,
)

class WarehouseService:

    def __init__(self, db: Session):

        self.repository = WarehouseRepository(db)

    def create_warehouse(self, warehouse_data: WarehouseCreate,) -> Warehouse:

        existing_warehouse = self.repository.get_by_code(
            warehouse_data.code
        )

        if existing_warehouse is not None:
            raise DuplicateWarehouseCodeError(warehouse_data.code)
        
        warehouse = Warehouse(**warehouse_data.model_dump())

        return self.repository.create(warehouse)
    
    def get_warehouse(
        self,
        warehouse_id: int,
    ) -> Warehouse:

        warehouse = self.repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise WarehouseNotFoundError(warehouse_id)

        return warehouse
    
    def list_warehouses(self) -> list[Warehouse]:
        """
        Return all warehouses.
        """
        return self.repository.get_all()