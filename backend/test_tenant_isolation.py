import pytest
from sqlalchemy import create_engine, func, select, update
from sqlalchemy.orm import Session

from app.database.base import Base
from app.models.product import Product
from app.models.user import User


@pytest.fixture
def engine():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


def _product(sku: str, name: str) -> Product:
    return Product(
        sku=sku,
        name=name,
        category="Test",
        unit_price=1,
        reorder_level=1,
        is_active=True,
    )


def test_tenant_scope_filters_reads_and_bulk_updates(engine):
    with Session(engine) as db:
        db.add_all(
            [
                User(email="one@example.test", password_hash="hash"),
                User(email="two@example.test", password_hash="hash"),
            ]
        )
        db.flush()
        first = _product("SKU-1", "First account")
        second = _product("SKU-2", "Second account")
        first.owner_id = 1
        second.owner_id = 2
        db.add_all([first, second])
        db.commit()
        second_id = second.id

    with Session(engine) as db:
        db.info["owner_id"] = 1
        assert [product.name for product in db.scalars(select(Product))] == [
            "First account"
        ]
        assert db.scalar(select(func.count(Product.id))) == 1
        assert db.get(Product, second_id) is None

        db.execute(
            update(Product)
            .where(Product.id == second_id)
            .values(name="Modified by first account")
        )
        db.commit()

    with Session(engine) as db:
        assert db.get(Product, second_id).name == "Second account"


def test_new_tenant_records_are_assigned_to_session_owner(engine):
    with Session(engine) as db:
        db.add(User(email="owner@example.test", password_hash="hash"))
        db.commit()

    with Session(engine) as db:
        db.info["owner_id"] = 1
        product = _product("SKU-1", "Owned")
        db.add(product)
        db.flush()
        assert product.owner_id == 1


def test_tenant_session_cannot_create_record_for_another_owner(engine):
    with Session(engine) as db:
        db.add_all(
            [
                User(email="one@example.test", password_hash="hash"),
                User(email="two@example.test", password_hash="hash"),
            ]
        )
        db.commit()

    with Session(engine) as db:
        db.info["owner_id"] = 1
        product = _product("SKU-1", "Wrong owner")
        product.owner_id = 2
        db.add(product)
        with pytest.raises(ValueError, match="another account"):
            db.flush()
