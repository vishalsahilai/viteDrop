from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Hospital


def for_user(db: Session, user_id: UUID) -> Hospital | None:
    return db.scalar(select(Hospital).where(Hospital.user_id == user_id))


def filtered(verification_status=None):
    query = select(Hospital)
    if verification_status:
        query = query.where(Hospital.verification_status == verification_status)
    return query.order_by(Hospital.created_at.desc(), Hospital.id)
