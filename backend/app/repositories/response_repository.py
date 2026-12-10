from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import ResponseStatus
from app.models import DonorResponse


def for_donor_request(db: Session, donor_id: UUID, request_id: UUID) -> DonorResponse | None:
    return db.scalar(
        select(DonorResponse).where(
            DonorResponse.donor_id == donor_id, DonorResponse.request_id == request_id
        )
    )


def accepted_count(db: Session, request_id: UUID) -> int:
    return db.scalar(
        select(func.count())
        .select_from(DonorResponse)
        .where(DonorResponse.request_id == request_id, DonorResponse.response == ResponseStatus.ACCEPTED)
    )


def for_request(request_id: UUID):
    return (
        select(DonorResponse)
        .where(DonorResponse.request_id == request_id)
        .order_by(DonorResponse.responded_at, DonorResponse.id)
    )


def for_donor(donor_id: UUID):
    return (
        select(DonorResponse)
        .where(DonorResponse.donor_id == donor_id)
        .order_by(DonorResponse.responded_at.desc(), DonorResponse.id)
    )
