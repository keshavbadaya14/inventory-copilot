from typing import Generic, TypeVar, Type
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.base import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseRepository(Generic[ModelType]):
    """
    Generic repository implementing common CRUD operations.
    """

    def __init__(
        self,
        model: Type[ModelType],
        db: Session,
    ):
        self.model = model
        self.db = db

    def create(self, obj: ModelType) -> ModelType:
        try:
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            return obj

        except Exception:
            self.db.rollback()
            raise
    
    def get_by_id(self, obj_id: int) -> ModelType | None:
        """
        Retrieve a record by its ID.
        """
        return self.db.get(self.model, obj_id)

    def get_all(self) -> list[ModelType]:
        """
        Retrieve all records.
        """
        statement = select(self.model)

        return list(
            self.db.scalars(statement).all()
        )
    
    def update(self, obj: ModelType) -> ModelType:
        """
        Update an existing record.
        """
        try:
            self.db.commit()
            self.db.refresh(obj)
            return obj
        except Exception:
            self.db.rollback()
            raise

    def delete(self, obj: ModelType) -> None:
        """
        Delete a record.
        """
        try:
            self.db.delete(obj)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise