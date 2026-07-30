from sqlalchemy.orm import Session
from sqlalchemy import select, func, distinct
from app.models.product import Product
from app.repositories.base_repository import BaseRepository
from app.utils.pagination import paginate
from app.utils.sorting import apply_sorting
from app.utils.search import apply_search
from app.utils.filtering import apply_filters
from app.models.inventory import Inventory

class ProductRepository(BaseRepository[Product]):
    """
    Repository for Product-specific database operations.
    """

    def __init__(self, db: Session):
        super().__init__(Product, db)

    def get_by_sku(self, sku: str) -> Product | None:
        """
        Retrieve a product by its SKU.
        """

        statement = (
            select(Product)
            .where(Product.sku == sku)
        )

        return self.db.scalar(statement)

    def get_active_products(self) -> list[Product]:
        """
        Retrieve all active products.
        """

        statement = (
            select(Product)
            .where(Product.is_active.is_(True))
        )

        return list(
            self.db.scalars(statement).all()
        )
    
    def get_products(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        category: str | None = None,
        is_active: bool | None = None,
    ):

        statement = select(Product)

        statement = self._build_product_query(
            statement,
            search,
            category,
            is_active,
        )

        statement = apply_sorting(
            statement,
            Product,
            sort,
        )
        statement = paginate(
            statement,
            page,
            page_size,
        )

        return self.db.scalars(statement).all()
    
    def count_products(
        self, 
        search: str | None = None,
        category: str | None = None,
        is_active: bool | None = None,
    ):

        statement = select(
            func.count(Product.id)
        )

        statement = self._build_product_query(
            statement,
            search,
            category,
            is_active,
        )

        return self.db.scalar(statement) or 0
    
    def _build_product_query(
        self,
        statement,
        search: str | None = None,
        category: str | None = None,
        is_active: bool | None = None,
    ):
        """
        Apply common search and filters to a product query.
        """

        statement = apply_search(
            statement,
            search,
            Product.name,
            Product.sku,
            Product.description,
        )

        statement = apply_filters(
            statement,
            category=(category, Product.category),
            is_active=(is_active, Product.is_active),
        )

        return statement
    
    def get_categories(self) -> list[str]:

        statement = (
            select(
                distinct(Product.category)
            )
            .order_by(Product.category)
        )

        return list(
            self.db.scalars(statement).all()
        )
    
    def delete_product(
        self,
        product: Product,
    ) -> None:

        self.db.delete(product)
        self.db.commit()

    def toggle_status(
        self,
        product: Product,
    ) -> Product:

        product.is_active = not product.is_active

        self.db.commit()
        self.db.refresh(product)

        return product
    
    def has_inventory(
        self,
        product_id: int,
    ) -> bool:

        statement = (
            select(Inventory.id)
            .where(Inventory.product_id == product_id)
            .limit(1)
        )

        return self.db.scalar(statement) is not None

    def get_product_options(self):

        statement = (
            select(
                Product.id,
                Product.name,
            )
            .where(Product.is_active.is_(True))
            .order_by(Product.name)
        )

        rows = self.db.execute(statement).all()

        return [
            {
                "id": row.id,
                "name": row.name,
            }
            for row in rows
        ]