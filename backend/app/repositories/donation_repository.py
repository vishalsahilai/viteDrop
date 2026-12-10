from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Donation, DonorResponse


def confirmed_units(db: Session, request_id: UUID) -> int:
    return db.scalar(
        select(func.coalesce(func.sum(Donation.units), 0))
        .join(DonorResponse)
        .where(DonorResponse.request_id == request_id)
    )


def for_response(db: Session, response_id: UUID) -> Donation | None:
    return db.scalar(select(Donation).where(Donation.response_id == response_id))


def history_query():
    return select(Donation).join(DonorResponse).order_by(Donation.confirmed_at.desc(), Donation.id)
