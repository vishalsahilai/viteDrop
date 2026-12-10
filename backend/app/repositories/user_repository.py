from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import User


def by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def filtered(role=None, is_active=None, search=None):
    query = select(User)
    if role:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if search:
        query = query.where(
            or_(User.email.ilike("%" + search + "%"), User.full_name.ilike("%" + search + "%"))
        )
    return query.order_by(User.created_at.desc(), User.id)
