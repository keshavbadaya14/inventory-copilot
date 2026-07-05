from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory_transaction import InventoryTransaction
from app.repositories.base_repository import BaseRepository

class InventoryTransactionRepository(
    BaseRepository[InventoryTransaction]
):

    def __init__(
        self,
        db: Session,
    ):
        super().__init__(
            InventoryTransaction,
            db,
        )

    def get_by_inventory(
        self,
        inventory_id: int,
    ) -> list[InventoryTransaction]:

        statement = (
            select(InventoryTransaction)
            .where(
                InventoryTransaction.inventory_id
                == inventory_id
            )
            .order_by(
                InventoryTransaction.created_at.desc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )