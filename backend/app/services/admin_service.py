from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.constants import NotificationType, Role, VerificationStatus
from app.core.permissions import role
from app.exceptions import require
from app.models import Hospital, RefreshToken, User
from app.models.base import utcnow
from app.repositories.base import get
from app.services.audit_service import audit
from app.services.notification_service import notify


def set_user_status(db: Session, actor: User, user_id: UUID, active: bool):
    role(actor, Role.ADMIN)
    # Serialize all admin status changes to protect the last active administrator.
    list(db.scalars(select(User).where(User.role == Role.ADMIN).order_by(User.id).with_for_update()))
    target = get(db, User, user_id, lock=True)
    if target.role == Role.ADMIN and not active:
        count = db.scalar(
            select(func.count()).select_from(User).where(User.role == Role.ADMIN, User.is_active.is_(True))
        )
        require(not target.is_active or count > 1, "Cannot disable the last active administrator", 409)
    target.is_active = active
    if not active:
        db.execute(update(RefreshToken).where(RefreshToken.user_id == target.id).values(revoked_at=utcnow()))
    audit(db, actor, "USER_STATUS_CHANGED", target, {"is_active": active})
    return target


def verify_hospital(db: Session, actor: User, hospital_id: UUID, status):
    role(actor, Role.ADMIN)
    hospital = get(db, Hospital, hospital_id, lock=True)
    hospital.verification_status = status
    hospital.verified_by = actor.id
    hospital.verified_at = utcnow() if status == VerificationStatus.VERIFIED else None
    audit(db, actor, "HOSPITAL_VERIFICATION_CHANGED", hospital, {"status": status})
    kind = (
        NotificationType.HOSPITAL_VERIFIED
        if status == VerificationStatus.VERIFIED
        else NotificationType.HOSPITAL_REJECTED
        if status == VerificationStatus.REJECTED
        else NotificationType.SYSTEM
    )
    notify(
        db,
        hospital.user_id,
        "Hospital verification",
        f"Your verification status is {status}.",
        kind,
        hospital.id,
    )
    return hospital
