from sqlalchemy.orm import Session
from app.schemas.common import InventoryOption
from app.models.inventory import Inventory

from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.warehouse_repository import WarehouseRepository
from app.utils.pagination import create_pagination_info

from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse
)

from app.exceptions.inventory import (
    InventoryAlreadyExistsError,
    InventoryNotFoundError,
    InvalidInventoryQuantityError
)
from app.schemas.common import (
    PaginationInfo,
    PaginatedResponse,
)

from app.exceptions.product import ProductNotFoundError
from app.exceptions.warehouse import WarehouseNotFoundError

from app.repositories.inventory_transaction_repository import (
    InventoryTransactionRepository,
)

from app.models.inventory_transaction import InventoryTransaction
from app.models.enums import TransactionType

class InventoryService:

    def __init__(
        self,
        inventory_repository: InventoryRepository,
        product_repository: ProductRepository,
        warehouse_repository: WarehouseRepository,
    ):
        self.inventory_repository = inventory_repository
        self.product_repository = product_repository
        self.warehouse_repository = warehouse_repository
        

    def create_inventory(
        self,
        inventory_data: InventoryCreate,
    ):
        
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
        existing = self.inventory_repository.get_inventory_by_product_and_warehouse(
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
        inventory = self.inventory_repository.create(inventory)

        row = self.inventory_repository.get_inventory_by_id(
            inventory.id
        )

        return InventoryResponse(

            id=row.id,

            product_id=row.product_id,
            product_name=row.product_name,
            sku=row.sku,
            category=row.category,

            warehouse_id=row.warehouse_id,
            warehouse_name=row.warehouse_name,

            quantity=row.quantity,
            reserved_quantity=row.reserved_quantity,
            available_quantity=row.available_quantity,

        )
    
    def update_inventory(
        self,
        inventory_id: int,
        inventory_data: InventoryUpdate,
    ) -> InventoryResponse:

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

        self.inventory_repository.update(inventory)

        row = self.inventory_repository.get_inventory_by_id(
            inventory.id
        )

        return InventoryResponse(

            id=row.id,

            product_id=row.product_id,
            product_name=row.product_name,
            sku=row.sku,
            category=row.category,

            warehouse_id=row.warehouse_id,
            warehouse_name=row.warehouse_name,

            quantity=row.quantity,
            reserved_quantity=row.reserved_quantity,
            available_quantity=row.available_quantity,

        )
    
    def get_inventory_by_id(
        self,
        inventory_id: int,
    ) -> InventoryResponse:

        row = self.inventory_repository.get_inventory_by_id(
            inventory_id
        )

        if row is None:
            raise InventoryNotFoundError(
                inventory_id
            )

        return InventoryResponse(

            id=row.id,

            product_id=row.product_id,
            product_name=row.product_name,
            sku=row.sku,
            category=row.category,

            warehouse_id=row.warehouse_id,
            warehouse_name=row.warehouse_name,

            quantity=row.quantity,
            reserved_quantity=row.reserved_quantity,
            available_quantity=row.available_quantity,

        )
    
    def get_inventory(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        warehouse_id: int | None = None,
        category: str | None = None,
        is_active: bool | None = None,
        low_stock: bool | None = None,
        out_of_stock: bool | None = None,
    ) -> PaginatedResponse[InventoryResponse]:
        
        inventory = self.inventory_repository.get_inventory(
            page=page,
            page_size=page_size,
            sort=sort,
            search=search,
            warehouse_id=warehouse_id,
            category=category,
            is_active=is_active,
            low_stock=low_stock,
            out_of_stock=out_of_stock,
        )
        
        total_items = self.inventory_repository.count_inventory(
            search=search,
            warehouse_id=warehouse_id,
            category=category,
            is_active=is_active,
            low_stock=low_stock,
            out_of_stock=out_of_stock,
        )

        pagination = PaginationInfo(
            **create_pagination_info(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )
        )
        
        items = [
            InventoryResponse(
                id=row.id,

                product_id=row.product_id,
                product_name=row.product_name,
                sku=row.sku,
                category=row.category,

                warehouse_id=row.warehouse_id,
                warehouse_name=row.warehouse_name,

                quantity=row.quantity,
                reserved_quantity=row.reserved_quantity,
                available_quantity=row.available_quantity,
            )
            for row in inventory
        ]

        return PaginatedResponse[InventoryResponse](

            items=items,

            pagination=pagination,

        )
    
    def delete_inventory(
        self,
        inventory_id: int,
    ) -> None:

        inventory = self.inventory_repository.get_by_id(
            inventory_id
        )

        if inventory is None:
            raise InventoryNotFoundError(
                inventory_id
            )

        self.inventory_repository.delete_inventory(
            inventory
        ) 

    def get_inventory_options(self):

        return [

        InventoryOption(

            id=row.id,

            label=(
                f"{row.sku} • "
                f"{row.product_name} • "
                f"{row.warehouse_name}"
            ),

        )

        for row in self.inventory_repository.get_inventory_options()

    ]