from app.models.product import Product

from app.repositories.product_repository import ProductRepository

from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
)

from app.exceptions.product import (
    DuplicateSKUError,
    ProductNotFoundError,
)


class ProductService:

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(
        self,
        product_data: ProductCreate,
    ) -> Product:
        """
        Create a new product after validating business rules.
        """

        existing_product = self.repository.get_by_sku(
            product_data.sku
        )

        if existing_product:
            raise DuplicateSKUError(product_data.sku)

        product = Product(**product_data.model_dump())

        return self.repository.create(product)
    
    def get_product(
        self,
        product_id: int,
    ) -> Product:

        product = self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        return product
    
    def list_products(self) -> list[Product]:
        """
        Return all products.
        """
        return self.repository.get_all()