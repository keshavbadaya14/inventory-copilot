from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.product import Product
from app.repositories.base_repository import BaseRepository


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