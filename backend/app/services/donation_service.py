from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import ACTIVE_STATUSES, NotificationType, ResponseStatus, Role
from app.core.permissions import owner
from app.exceptions import require
from app.models import Donation, Donor, DonorResponse, User
from app.models.base import utcnow
from app.repositories import donation_repository
from app.repositories.base import get, paginate
from app.services.audit_service import audit
from app.services.notification_service import notify
from app.services.request_service import accessible, progress, recalculate


def confirm(db: Session, actor: User, request_id: UUID, response_id: UUID):
    request = accessible(db, actor, request_id, lock=True)
    owner(actor, request)
    response = get(db, DonorResponse, response_id)
    require(response.request_id == request.id, "Response belongs to another request", 409)
    donor = get(db, Donor, response.donor_id, lock=True)
    require(request.status in ACTIVE_STATUSES, "Request is closed", 409)
    require(response.response == ResponseStatus.ACCEPTED, "Accepted response required", 409)
    require(
        not db.scalar(select(Donation.id).where(Donation.response_id == response.id)),
        "Donation already confirmed",
        409,
    )
    require(progress(db, request)["units_remaining"] > 0, "Request already filled", 409)
    donation = Donation(response_id=response.id, units=1, confirmed_by=actor.id)
    db.add(donation)
    donor.last_donation_date, donor.is_available = utcnow().date(), False
    recalculate(db, actor, request)
    audit(db, actor, "DONATION_CONFIRMED", donation)
    notify(
        db,
        donor.user_id,
        "Donation confirmed",
        "One unit has been recorded. Thank you.",
        NotificationType.DONATION_CONFIRMED,
        request.id,
    )
    return {"donation": donation, "progress": progress(db, request)}


def history(db: Session, user: User, page: int = 1, page_size: int = 20):
    query = donation_repository.history_query()
    if user.role == Role.DONOR:
        query = query.where(DonorResponse.donor_id == user.donor.id)
    elif user.role == Role.HOSPITAL:
        from app.models import BloodRequest

        query = query.join(BloodRequest).where(BloodRequest.hospital_id == user.hospital.id)
    return paginate(db, query.order_by(Donation.confirmed_at.desc(), Donation.id), page, page_size)


def detail(db: Session, user: User, donation_id: UUID):
    donation = get(db, Donation, donation_id)
    if user.role == Role.DONOR:
        require(donation.response.donor.user_id == user.id)
    else:
        owner(user, donation.response.request)
    return donation
