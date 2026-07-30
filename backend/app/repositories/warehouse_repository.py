from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.repositories.base_repository import BaseRepository
from app.utils.search import apply_search
from app.utils.filtering import apply_filters
from app.utils.sorting import apply_sorting
from app.utils.pagination import paginate
from app.models.inventory import Inventory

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
    
    def _build_warehouse_query(
        self,
        statement,
        search: str | None = None,
        city: str | None = None,
        is_active: bool | None = None,
    ):
        """
        Apply common search and filters to warehouse queries.
        """

        statement = apply_search(
            statement,
            search,
            Warehouse.name,
            Warehouse.city,
        )

        statement = apply_filters(
            statement,
            city=(city, Warehouse.city),
            is_active=(is_active, Warehouse.is_active),
        )

        return statement
    
    def get_warehouses(
        self,
        page: int,
        page_size: int,
        sort: str | None = None,
        search: str | None = None,
        city: str | None = None,
        is_active: bool | None = None,
    ):

        statement = select(Warehouse)

        statement = self._build_warehouse_query(
            statement,
            search,
            city,
            is_active,
        )

        statement = apply_sorting(
            statement,
            Warehouse,
            sort,
        )

        statement = paginate(
            statement,
            page,
            page_size,
        )

        return self.db.scalars(statement).all()
    
    def count_warehouses(
        self,
        search: str | None = None,
        city: str | None = None,
        is_active: bool | None = None,
    ):

        statement = select(
            func.count(Warehouse.id)
        )

        statement = self._build_warehouse_query(
            statement,
            search,
            city,
            is_active,
        )

        return self.db.scalar(statement) or 0
    
    def has_inventory(
        self,
        warehouse_id: int,
    ) -> bool:

        statement = (
            select(func.count())
            .select_from(Inventory)
            .where(
                Inventory.warehouse_id == warehouse_id
            )
        )

        return (self.db.scalar(statement) or 0) > 0

    def get_warehouse_options(self):

        statement = (
            select(
                Warehouse.id,
                Warehouse.name,
            )
            .where(Warehouse.is_active.is_(True))
            .order_by(Warehouse.name)
        )

        rows = self.db.execute(statement).all()

        return [
            {
                "id": row.id,
                "name": row.name,
            }
            for row in rows
        ]