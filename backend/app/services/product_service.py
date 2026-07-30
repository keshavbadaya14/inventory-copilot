import math

from app.schemas.common import SelectOption

from app.models.product import Product

from app.repositories.product_repository import ProductRepository

from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

from app.exceptions.product import (
    DuplicateSKUError,
    ProductNotFoundError,
    ProductHasInventoryError
)

from app.schemas.common import (
    PaginationInfo,
    PaginatedResponse,
)

from app.schemas.product import ProductResponse

from app.utils.pagination import create_pagination_info

class ProductService:

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(
        self,
        product_data: ProductCreate,
    ) -> ProductResponse:
        """
        Create a new product after validating business rules.
        """

        existing_product = self.repository.get_by_sku(
            product_data.sku
        )

        if existing_product:
            raise DuplicateSKUError(product_data.sku)

        product = Product(**product_data.model_dump())

        product = self.repository.create(product)

        return ProductResponse.model_validate(product)

    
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
    
    def get_products(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        category: str | None = None,
        is_active: bool | None = None,

    ) -> PaginatedResponse[ProductResponse]:
        
        """
        Return paginated products.
        """

        products = self.repository.get_products(
            page=page,
            page_size=page_size,
            sort=sort,
            search=search,
            category=category,
            is_active=is_active,
        )

        total_items = self.repository.count_products(
            search=search,
            is_active=is_active,
            category=category,
        )
        
        pagination = PaginationInfo(
            **create_pagination_info(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )
        )

        return PaginatedResponse[ProductResponse](

            items=[
                ProductResponse.model_validate(product)
                for product in products
            ],

            pagination=pagination,

        )
    
    def update_product(
        self,
        product_id: int,
        product_data: ProductUpdate,
    ) -> ProductResponse:

        product = self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        # Prevent duplicate SKU if SKU is being changed
        if (
            product_data.sku is not None
            and product_data.sku != product.sku
        ):
            existing = self.repository.get_by_sku(product_data.sku)

            if existing:
                raise DuplicateSKUError(product_data.sku)

            product.sku = product_data.sku

        if product_data.name is not None:
            product.name = product_data.name

        if product_data.description is not None:
            product.description = product_data.description

        if product_data.category is not None:
            product.category = product_data.category

        if product_data.unit_price is not None:
            product.unit_price = product_data.unit_price

        if product_data.reorder_level is not None:
            product.reorder_level = product_data.reorder_level

        if product_data.is_active is not None:
            product.is_active = product_data.is_active

        product = self.repository.update(product)

        return ProductResponse.model_validate(product)
    
    def get_categories(self) -> list[str]:

        return self.repository.get_categories()
    
    def delete_product(
        self,
        product_id: int,
    ) -> None:

        product = self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        if self.repository.has_inventory(product_id):
            raise ProductHasInventoryError(product.name)

        self.repository.delete_product(product)

    def toggle_product_status(
        self,
        product_id: int,
    ) -> ProductResponse:

        product = self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        product = self.repository.toggle_status(product)

        return ProductResponse.model_validate(product)

    def get_product_options(
        self,
    ) -> list[SelectOption]:

        return [
            SelectOption(**item)
            for item in self.repository.get_product_options()
        ]