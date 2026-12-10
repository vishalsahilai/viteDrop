from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import ACTIVE_STATUSES, BloodGroup, RequestStatus, Role, Urgency, VerificationStatus
from app.core.permissions import role
from app.models import BloodRequest, Donation, Donor, Hospital, User


def statistics(db: Session, user: User):
    role(user, Role.ADMIN)

    def count(model, *conditions):
        return db.scalar(select(func.count()).select_from(model).where(*conditions))

    active_donors = select(Donor).join(User).where(User.is_active.is_(True))

    def donor_count(*conditions):
        return db.scalar(select(func.count()).select_from(active_donors.where(*conditions).subquery()))

    return {
        "donors": {
            "total": count(Donor),
            "active": donor_count(),
            "available": donor_count(Donor.is_available.is_(True)),
            "unavailable": donor_count(Donor.is_available.is_(False)),
        },
        "hospitals": {
            "total": count(Hospital),
            "verified": count(Hospital, Hospital.verification_status == VerificationStatus.VERIFIED),
            "pending": count(Hospital, Hospital.verification_status == VerificationStatus.PENDING),
        },
        "requests": {
            "total": count(BloodRequest),
            **{s.value.lower(): count(BloodRequest, BloodRequest.status == s) for s in RequestStatus},
            "pending": count(BloodRequest, BloodRequest.status.in_(ACTIVE_STATUSES)),
            "critical_active": count(
                BloodRequest,
                BloodRequest.status.in_(ACTIVE_STATUSES),
                BloodRequest.urgency == Urgency.CRITICAL,
            ),
        },
        "donations": {
            "total": count(Donation),
            "units": db.scalar(select(func.coalesce(func.sum(Donation.units), 0))),
        },
        "availability_by_blood_group": [
            {
                "blood_group": g,
                "available": donor_count(Donor.blood_group == g, Donor.is_available.is_(True)),
                "unavailable": donor_count(Donor.blood_group == g, Donor.is_available.is_(False)),
            }
            for g in BloodGroup
        ],
        "requests_by_status": [
            {"status": s, "count": count(BloodRequest, BloodRequest.status == s)} for s in RequestStatus
        ],
        "requests_by_urgency": [
            {"urgency": s, "count": count(BloodRequest, BloodRequest.urgency == s)} for s in Urgency
        ],
        "recent_requests": list(
            db.scalars(select(BloodRequest).order_by(BloodRequest.created_at.desc()).limit(5))
        ),
        "recent_donors": list(db.scalars(select(Donor).order_by(Donor.created_at.desc()).limit(5))),
    }
