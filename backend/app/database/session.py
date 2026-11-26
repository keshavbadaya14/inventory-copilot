from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy.orm import (
    DeclarativeBase,
    Session,
    sessionmaker,
    with_loader_criteria,
)

from app.config.settings import settings


engine = create_engine(
    settings.database_url,
    echo=settings.debug,
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.
    """
    pass


@event.listens_for(Session, "do_orm_execute")
def _scope_tenant_queries(execute_state) -> None:
    owner_id = execute_state.session.info.get("owner_id")
    if owner_id is None:
        return

    if execute_state.is_select or execute_state.is_update or execute_state.is_delete:
        from app.models.base import TenantOwned

        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                TenantOwned,
                lambda model: model.owner_id == owner_id,
                include_aliases=True,
            )
        )


@event.listens_for(Session, "before_flush")
def _assign_tenant_owner(session, flush_context, instances) -> None:
    owner_id = session.info.get("owner_id")
    if owner_id is None:
        return

    from app.models.base import TenantOwned

    for entity in session.new:
        if isinstance(entity, TenantOwned):
            if entity.owner_id not in (None, owner_id):
                raise ValueError("A record cannot belong to another account.")
            entity.owner_id = owner_id

    for entity in session.dirty:
        if (
            isinstance(entity, TenantOwned)
            and entity.owner_id != owner_id
        ):
            raise ValueError("A record cannot be moved to another account.")


def get_db():
    """
    Dependency that provides a database session.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()