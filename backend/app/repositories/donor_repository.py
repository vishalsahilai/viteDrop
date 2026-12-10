from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Donor


def for_user(db: Session, user_id: UUID) -> Donor | None:
    return db.scalar(select(Donor).where(Donor.user_id == user_id))


def filtered(blood_group=None, city=None, area=None, is_available=None):
    query = select(Donor)
    for field, value in ((Donor.blood_group, blood_group), (Donor.is_available, is_available)):
        if value is not None:
            query = query.where(field == value)
    for field, value in ((Donor.city, city), (Donor.area, area)):
        if value:
            query = query.where(func.lower(field) == value.lower().strip())
    return query.order_by(Donor.created_at.desc(), Donor.id)
