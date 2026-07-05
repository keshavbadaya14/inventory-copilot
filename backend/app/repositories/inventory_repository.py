from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.repositories.base_repository import BaseRepository


class InventoryRepository(BaseRepository[Inventory]):

    def __init__(self, db: Session):
        super().__init__(Inventory, db)

    def get_inventory(
        self,
        product_id: int,
        warehouse_id: int,
    ) -> Inventory | None:

        statement = (
            select(Inventory)
            .where(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
        )

        return self.db.scalar(statement)