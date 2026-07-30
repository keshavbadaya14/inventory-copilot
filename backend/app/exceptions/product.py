class ProductError(Exception):
    """
    Base exception for all product-related errors.
    """
    pass

class DuplicateSKUError(ProductError):
    """
    Raised when attempting to create a product
    with an existing SKU.
    """

    def __init__(self, sku: str):
        self.sku = sku

        super().__init__(
            f"Product with SKU '{sku}' already exists."
        )

class ProductNotFoundError(ProductError):
    """
    Raised when a product cannot be found.
    """

    def __init__(self, product_id: int):

        super().__init__(
            f"Product with id '{product_id}' was not found."
        )

class ProductHasInventoryError(Exception):
    def __init__(self, product_name: str):
        super().__init__(
            f"Cannot delete '{product_name}' because inventory exists for this product."
        )