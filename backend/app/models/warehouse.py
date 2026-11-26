from sqlalchemy import String, Boolean, UniqueConstraint

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, TenantOwned


class Warehouse(TenantOwned, BaseModel):
    """
    Represents a physical warehouse.
    """

    __tablename__ = "warehouses"
    __table_args__ = (
        UniqueConstraint("owner_id", "code", name="uq_warehouses_owner_code"),
    )

    code: Mapped[str] = mapped_column(
        String(30),
        index=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    state: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    inventory_items = relationship(
        "Inventory",
        back_populates="warehouse",
        cascade="all, delete-orphan",
    )