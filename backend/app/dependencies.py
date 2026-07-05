from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.repositories.product_repository import ProductRepository
from app.services.product_service import ProductService


def get_product_service(
    db: Session = Depends(get_db),
) -> ProductService:

    repository = ProductRepository(db)

    return ProductService(repository)