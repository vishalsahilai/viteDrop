"""Explicit, additive fictional demo seed. Never runs on application startup."""

from datetime import timedelta

from sqlalchemy import select

from app.core.config import get_settings
from app.core.constants import BloodGroup, ResponseStatus, Role, Urgency, VerificationStatus
from app.core.security import hash_password
from app.database import SessionLocal
from app.models import BloodRequest, Donor, Hospital, User
from app.models.base import utcnow
from app.schemas.contracts import RequestCreate
from app.services import donation_service, request_service


def seed():
    config = get_settings()
    if config.app_env == "production":
        raise RuntimeError("Demo/administrator seed is restricted to development and test")
    if len(config.seed_admin_password) < 8:
        raise RuntimeError("Set SEED_ADMIN_PASSWORD (minimum eight characters)")
    with SessionLocal.begin() as db:
        admin = db.scalar(select(User).where(User.email == config.seed_admin_email.lower()))
        if not admin:
            admin = User(
                full_name="Demo Administrator",
                email=config.seed_admin_email.lower(),
                password_hash=hash_password(config.seed_admin_password),
                role=Role.ADMIN,
            )
            db.add(admin)
            db.flush()
        if admin.role != Role.ADMIN:
            raise RuntimeError("Configured seed administrator email belongs to a non-admin account")
        if not config.seed_demo_data:
            return
        if len(config.demo_password) < 8:
            raise RuntimeError("Set DEMO_PASSWORD (minimum eight characters)")
        hospitals = []
        for i in range(3):
            email = f"hospital{i + 1}@lifelink.example"
            user = db.scalar(select(User).where(User.email == email))
            if not user:
                user = User(
                    full_name=f"Fictional Hospital Contact {i + 1}",
                    email=email,
                    password_hash=hash_password(config.demo_password),
                    role=Role.HOSPITAL,
                )
                db.add(user)
                db.flush()
                db.add(
                    Hospital(
                        user_id=user.id,
                        hospital_name=f"Fictional vitaDrop Hospital {i + 1}",
                        city="Karachi" if i < 2 else "Lahore",
                        area="Gulshan-e-Iqbal",
                        address=f"Demo-only campus {i + 1}",
                        contact_number="+00000000000",
                        verification_status=VerificationStatus.VERIFIED
                        if i < 2
                        else VerificationStatus.PENDING,
                        verified_by=admin.id if i < 2 else None,
                        verified_at=utcnow() if i < 2 else None,
                    )
                )
                db.flush()
                db.refresh(user)
            hospitals.append(user)
        donors = []
        for i in range(24):
            email = f"donor{i + 1}@lifelink.example"
            user = db.scalar(select(User).where(User.email == email))
            if not user:
                user = User(
                    full_name=f"Fictional Donor {i + 1:02d}",
                    email=email,
                    password_hash=hash_password(config.demo_password),
                    role=Role.DONOR,
                )
                db.add(user)
                db.flush()
                db.add(
                    Donor(
                        user_id=user.id,
                        blood_group=list(BloodGroup)[i % 8],
                        contact_number="+00000000000",
                        city=["Karachi", "Lahore", "Islamabad", "Hyderabad", "Rawalpindi"][i // 8]
                        if i >= 16
                        else "Karachi",
                        area=["Gulshan-e-Iqbal", "Clifton", "Saddar", "DHA"][i % 4],
                        is_available=i < 16,
                        last_donation_date=None if i % 3 == 0 else (utcnow() - timedelta(days=90 + i)).date(),
                    )
                )
                db.flush()
                db.refresh(user)
            donors.append(user)
        # Stable unique seed markers prevent recreating historical demo requests on rerun.
        for i, urgency in enumerate([Urgency.CRITICAL, Urgency.HIGH, Urgency.NORMAL, Urgency.HIGH]):
            marker = f"Fictional demonstration request {i + 1}"
            if db.scalar(select(BloodRequest).where(BloodRequest.notes == marker)):
                continue
            request = request_service.create(
                db,
                hospitals[0],
                RequestCreate(
                    blood_group="AB+",
                    units_required=1 if i == 2 else 3,
                    city="Karachi",
                    area="Gulshan-e-Iqbal",
                    urgency=urgency,
                    contact_number="+00000000000",
                    notes=marker,
                ),
            )
            if i in (1, 2):
                result = request_service.respond(db, donors[i], request.id, ResponseStatus.ACCEPTED)
                if i == 2:
                    donation_service.confirm(db, hospitals[0], request.id, result["response"].id)
            if i == 3:
                request_service.respond(db, donors[4], request.id, ResponseStatus.DECLINED)
                request_service.cancel(db, hospitals[0], request.id, "Fictional demonstration cancellation")
    print("Seed completed. Existing records and passwords were preserved.")


if __name__ == "__main__":
    seed()
