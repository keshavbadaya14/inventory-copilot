from sqlalchemy.orm import Session

from app.models.inventory import Inventory

from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.warehouse_repository import WarehouseRepository

from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
)

from app.exceptions.inventory import (
    InventoryAlreadyExistsError,
    InventoryNotFoundError,
    InvalidInventoryQuantityError
)

from app.exceptions.product import ProductNotFoundError
from app.exceptions.warehouse import WarehouseNotFoundError

class InventoryService:

    def __init__(self, db: Session):

        self.inventory_repository = InventoryRepository(db)
        self.product_repository = ProductRepository(db)
        self.warehouse_repository = WarehouseRepository(db)

    def create_inventory(
        self,
        inventory_data: InventoryCreate,
    ) -> Inventory:
        
        # Rule 1 -> Does the product exist?
        product = self.product_repository.get_by_id(
            inventory_data.product_id
        )

        if product is None:
            raise ProductNotFoundError(
                inventory_data.product_id
            )
        
        # Rule 2 -> Does the warehouse exist?
        warehouse = self.warehouse_repository.get_by_id(
            inventory_data.warehouse_id
        )

        if warehouse is None:
            raise WarehouseNotFoundError(
                inventory_data.warehouse_id
            )
        
        # Rule 3 -> Does this (product, warehouse) pair already exist?
        existing = self.inventory_repository.get_inventory(
            inventory_data.product_id,
            inventory_data.warehouse_id,
        )

        if existing:
            raise InventoryAlreadyExistsError(
                inventory_data.product_id,
                inventory_data.warehouse_id,
            )
        
        if inventory_data.reserved_quantity > inventory_data.quantity:
            raise InvalidInventoryQuantityError()
        
        # Rule 4 -> Calculate available quantity
        available_quantity = (
            inventory_data.quantity
            - inventory_data.reserved_quantity
        )

        # Rule 5 -> Create the object
        inventory = Inventory(
            product_id=inventory_data.product_id,
            warehouse_id=inventory_data.warehouse_id,
            quantity=inventory_data.quantity,
            reserved_quantity=inventory_data.reserved_quantity,
            available_quantity=available_quantity,
        )

        # Rule 6 -> Save
        return self.inventory_repository.create(inventory)
    
    def update_inventory(
        self,
        inventory_id: int,
        inventory_data: InventoryUpdate,
    ) -> Inventory:
        
        inventory = self.inventory_repository.get_by_id(
            inventory_id
        )

        if inventory is None:
            raise InventoryNotFoundError(
                inventory_id
            )
        
        if (
            inventory_data.reserved_quantity
            > inventory_data.quantity
        ):
            raise InvalidInventoryQuantityError()
        
        inventory.quantity = inventory_data.quantity

        inventory.reserved_quantity = (
            inventory_data.reserved_quantity
        )

        inventory.available_quantity = (
            inventory.quantity
            - inventory.reserved_quantity
        )

        return self.inventory_repository.update(inventory)
    
    def get_inventory(
        self,
        inventory_id: int,
    ) -> Inventory:

        inventory = self.inventory_repository.get_by_id(
            inventory_id
        )

        if inventory is None:
            raise InventoryNotFoundError(
                inventory_id
            )

        return inventory
    
    def list_inventory(self) -> list[Inventory]:
        return self.inventory_repository.get_all()