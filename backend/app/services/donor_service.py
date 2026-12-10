from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import ACTIVE_STATUSES, ResponseStatus, Role
from app.core.permissions import role
from app.exceptions import require
from app.models import BloodRequest, Donor, DonorResponse, User
from app.repositories import donor_repository
from app.repositories.base import get
from app.services.audit_service import audit


def own_profile(db: Session, user: User):
    role(user, Role.DONOR)
    return donor_repository.for_user(db, user.id)


def update_profile(db: Session, user: User, donor: Donor, payload):
    require(user.role == Role.ADMIN or donor.user_id == user.id)
    donor = get(db, Donor, donor.id, lock=True)
    values = payload.model_dump(exclude_unset=True)
    if "blood_group" in values and values["blood_group"] != donor.blood_group:
        committed = db.scalar(
            select(DonorResponse.id)
            .join(BloodRequest)
            .where(
                DonorResponse.donor_id == donor.id,
                DonorResponse.response == ResponseStatus.ACCEPTED,
                BloodRequest.status.in_(ACTIVE_STATUSES),
            )
        )
        require(not committed, "Cannot change blood group during an active commitment", 409)
    for key, value in values.items():
        setattr(donor, key, value)
    db.flush()
    audit(db, user, "DONOR_UPDATED", donor)
    return donor
