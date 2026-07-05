class InventoryAlreadyExistsError(Exception):

    def __init__(
        self,
        product_id: int,
        warehouse_id: int,
    ):
        super().__init__(
            f"Inventory already exists for Product {product_id} in Warehouse {warehouse_id}."
        )


class InventoryNotFoundError(Exception):

    def __init__(self, inventory_id: int):
        super().__init__(
            f"Inventory with ID {inventory_id} not found."
        )

class InvalidInventoryQuantityError(Exception):

    def __init__(self):
        super().__init__(
            "Reserved quantity cannot exceed total quantity."
        )