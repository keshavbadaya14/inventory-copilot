from datetime import datetime
from sqlalchemy import func
from sqlalchemy import (
    ForeignKey,
    Integer,
    DateTime,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.models.base import BaseModel, TenantOwned

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.product import Product
    from app.models.warehouse import Warehouse

class Inventory(TenantOwned, BaseModel):
    """
    Represents inventory of a product inside a warehouse.
    """

    __tablename__ = "inventory"

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "warehouse_id",
            name="uq_product_warehouse",
        ),
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
    )

    warehouse_id: Mapped[int] = mapped_column(
        ForeignKey("warehouses.id"),
        nullable=False,
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    reserved_quantity: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    available_quantity: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    last_stock_update: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship(
        back_populates="inventory_items",
    )

    warehouse: Mapped["Warehouse"] = relationship(
        back_populates="inventory_items",
    )

    transactions = relationship(
        "InventoryTransaction",
        back_populates="inventory",
        cascade="all, delete-orphan",
    )