from typing import TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models.base import Base
from app.utils.pagination import paginate

Model = TypeVar("Model", bound=Base)


def get(session: Session, model: type[Model], identity: UUID, *, lock: bool = False) -> Model:
    query = select(model).where(model.id == identity)
    if lock:
        query = query.with_for_update()
    entity = session.scalar(query.execution_options(populate_existing=True))
    if entity is None:
        raise AppError(404, "Record not found", "NOT_FOUND")
    return entity


__all__ = ["get", "paginate"]
