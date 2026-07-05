from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.repositories.base_repository import BaseRepository

class WarehouseRepository(BaseRepository[Warehouse]):
    """
    Repository responsible for warehouse persistence.
    """

    def __init__(self, db: Session):
        super().__init__(
            Warehouse,
            db,
        )

    def get_by_code(
        self,
        code: str,
    ) -> Warehouse | None:
        """
        Retrieve a warehouse by its unique code.
        """

        statement = select(Warehouse).where(
            Warehouse.code == code
        )

        return self.db.scalar(statement)