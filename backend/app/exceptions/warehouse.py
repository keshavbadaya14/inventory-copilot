class WarehouseError(Exception):
    pass

class DuplicateWarehouseCodeError(WarehouseError):

    def __init__(self, code: str):

        super().__init__(
            f"Warehouse with code '{code}' already exists."
        )

class WarehouseNotFoundError(WarehouseError):

    def __init__(self, warehouse_id: int):

        super().__init__(
            f"Warehouse with id '{warehouse_id}' was not found."
        )