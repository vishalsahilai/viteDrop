from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.constants import Role, VerificationStatus
from app.core.permissions import role
from app.models import User
from app.repositories import hospital_repository
from app.services.audit_service import audit


def own_profile(db: Session, user: User):
    role(user, Role.HOSPITAL)
    return hospital_repository.for_user(db, user.id)


def update_profile(db: Session, user: User, payload):
    hospital = own_profile(db, user)
    values = payload.model_dump(exclude_unset=True)
    # Identity changes require renewed verification.
    if any(
        key in values and values[key] != getattr(hospital, key)
        for key in ("hospital_name", "registration_number", "address")
    ):
        hospital.verification_status = VerificationStatus.PENDING
        hospital.verified_at = hospital.verified_by = None
    for key, value in values.items():
        setattr(hospital, key, value)
    audit(db, user, "HOSPITAL_UPDATED", hospital)
    return hospital
