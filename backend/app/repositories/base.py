from typing import Any, Generic, TypeVar

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, model: type[T], db: Session):
        self.model = model
        self.db = db

    def get(self, entity_id: int) -> T | None:
        return self.db.get(self.model, entity_id)

    def get_by(self, **kwargs: Any) -> T | None:
        stmt: Select[tuple[T]] = select(self.model).filter_by(**kwargs)
        return self.db.execute(stmt).scalars().first()

    def list(self, **kwargs: Any) -> list[T]:
        stmt: Select[tuple[T]] = select(self.model).filter_by(**kwargs)
        return list(self.db.execute(stmt).scalars().all())

    def create(self, **kwargs: Any) -> T:
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.flush()
        self.db.refresh(instance)
        return instance

    def delete(self, entity: T) -> None:
        self.db.delete(entity)
        self.db.flush()
