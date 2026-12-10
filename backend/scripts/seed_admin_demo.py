"""Add a small, idempotent fictional dataset for the connected admin portal."""

from datetime import timedelta

from sqlalchemy import func, select

from app.core.config import get_settings
from app.core.constants import ResponseStatus, Role, Urgency, VerificationStatus
from app.database import SessionLocal
from app.models import BloodRequest, Donation, Donor, Hospital, User
from app.schemas.contracts import DonorRegistration, HospitalRegistration, RequestCreate
from app.services import admin_service, auth_service, donation_service, request_service
from app.utils.date_utils import utcnow

DONORS = [
    ("Ayesha Noor", "A+", "Karachi", "Gulshan-e-Iqbal"),
    ("Hamza Ali", "O-", "Karachi", "Clifton"),
    ("Sara Ahmed", "B+", "Lahore", "Johar Town"),
    ("Bilal Khan", "AB+", "Islamabad", "G-10"),
    ("Mariam Hassan", "A-", "Karachi", "Saddar"),
    ("Usman Raza", "B-", "Lahore", "Model Town"),
    ("Hina Farooq", "AB-", "Islamabad", "F-8"),
    ("Zain Malik", "O+", "Karachi", "DHA"),
]
HOSPITALS = [
    ("Demo Care Hospital", "Karachi", "Gulshan-e-Iqbal"),
    ("Demo Hope Medical Centre", "Lahore", "Johar Town"),
    ("Demo Community Hospital", "Islamabad", "G-10"),
]


def counts(db):
    return {
        model.__tablename__: db.scalar(select(func.count()).select_from(model))
        for model in (User, Donor, Hospital, BloodRequest, Donation)
    }


def seed():
    config = get_settings()
    if config.app_env == "production" or not config.seed_demo_data:
        raise RuntimeError("Requires an explicitly enabled non-production demo environment")
    if len(config.demo_password) < 8:
        raise RuntimeError("Configure DEMO_PASSWORD first")
    with SessionLocal.begin() as db:
        before = counts(db)
        admin = db.scalar(select(User).where(User.email == config.seed_admin_email.lower()))
        if not admin or admin.role != Role.ADMIN or not admin.is_active:
            raise RuntimeError("An active seeded administrator is required")
        hospitals = []
        for i, (name, city, area) in enumerate(HOSPITALS):
            email = f"portal-hospital-{i + 1}@lifelink.example"
            user = db.scalar(select(User).where(User.email == email))
            if not user:
                user = auth_service.register(
                    db,
                    HospitalRegistration(
                        full_name=f"Demo Hospital Coordinator {i + 1}",
                        email=email,
                        password=config.demo_password,
                        hospital_name=name,
                        contact_number="+00000000000",
                        city=city,
                        area=area,
                        address=f"Fictional demonstration campus {i + 1}",
                        registration_number=f"DEMO-ONLY-{i + 1:03d}",
                    ),
                    Role.HOSPITAL,
                )
                db.refresh(user)
                if i < 2:
                    admin_service.verify_hospital(db, admin, user.hospital.id, VerificationStatus.VERIFIED)
            if user.role != Role.HOSPITAL:
                raise RuntimeError("Demo email belongs to a different role")
            hospitals.append(user)
        donors = []
        for i, (name, group, city, area) in enumerate(DONORS):
            email = f"portal-donor-{i + 1}@lifelink.example"
            user = db.scalar(select(User).where(User.email == email))
            if not user:
                user = auth_service.register(
                    db,
                    DonorRegistration(
                        full_name=f"{name} (Demo)",
                        email=email,
                        password=config.demo_password,
                        blood_group=group,
                        contact_number="+00000000000",
                        city=city,
                        area=area,
                        last_donation_date=None if i % 2 == 0 else (utcnow() - timedelta(days=120)).date(),
                        is_available=i < 6,
                    ),
                    Role.DONOR,
                )
                db.refresh(user)
            if user.role != Role.DONOR:
                raise RuntimeError("Demo email belongs to a different role")
            donors.append(user)
        for i, urgency in enumerate((Urgency.CRITICAL, Urgency.HIGH, Urgency.NORMAL, Urgency.HIGH)):
            marker = f"Admin portal fictional demo request {i + 1}"
            if db.scalar(select(BloodRequest.id).where(BloodRequest.notes == marker)):
                continue
            hospital = hospitals[i % 2]
            request = request_service.create(
                db,
                hospital,
                RequestCreate(
                    blood_group="AB+",
                    units_required=1 if i == 2 else i + 2,
                    city=hospital.hospital.city,
                    area=hospital.hospital.area,
                    urgency=urgency,
                    contact_number="+00000000000",
                    notes=marker,
                ),
            )
            if i in (1, 2):
                response = request_service.respond(db, donors[i], request.id, ResponseStatus.ACCEPTED)
                if i == 2:
                    donation_service.confirm(db, hospital, request.id, response["response"].id)
            if i == 3:
                request_service.respond(db, donors[3], request.id, ResponseStatus.DECLINED)
                request_service.cancel(db, hospital, request.id, "Fictional demo: request no longer needed")
        db.flush()
        after = counts(db)
        print("Added:", {key: after[key] - before[key] for key in before})
        print("Current totals:", after)
        print("All records are fictional. Existing records and passwords were preserved.")


if __name__ == "__main__":
    seed()
