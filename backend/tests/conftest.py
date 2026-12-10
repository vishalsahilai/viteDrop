from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.v1.endpoints.auth import _attempts
from app.core.config import get_settings
from app.core.constants import Role, VerificationStatus
from app.core.security import access_token, hash_password
from app.database import SessionLocal, engine
from app.main import app
from app.models import Donor, Hospital, User


@pytest.fixture(autouse=True)
def isolated_database():
    settings = get_settings()
    assert (
        settings.app_env == "test"
        and settings.postgres_db == "lifelink_test"
        and settings.postgres_host == "test-db"
        and engine.url.host == "test-db"
        and engine.url.database == "lifelink_test"
    ), "Tests require the isolated test Compose stack"
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE users, donors, hospitals, blood_requests, donor_responses, donations, notifications, chat_sessions, chat_messages, audit_logs, refresh_tokens CASCADE"
            )
        )
    _attempts.clear()
    yield


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session


@pytest.fixture
def factory():
    def create(
        role=Role.DONOR,
        group="O-",
        available=True,
        verified=True,
        active=True,
        city="Karachi",
        area="Gulshan",
    ):
        with SessionLocal.begin() as session:
            user = User(
                full_name="Test Person",
                email=f"{uuid4().hex}@example.com",
                password_hash=hash_password("StrongPass123!"),
                role=role,
                is_active=active,
            )
            session.add(user)
            session.flush()
            if role == Role.DONOR:
                profile = Donor(
                    user_id=user.id,
                    blood_group=group,
                    contact_number="+923001234567",
                    city=city,
                    area=area,
                    is_available=available,
                )
                session.add(profile)
            elif role == Role.HOSPITAL:
                profile = Hospital(
                    user_id=user.id,
                    hospital_name="Fictional Test Hospital",
                    city=city,
                    area=area,
                    address="Test Campus",
                    contact_number="+923001234567",
                    verification_status=VerificationStatus.VERIFIED
                    if verified
                    else VerificationStatus.PENDING,
                )
                session.add(profile)
            else:
                profile = None
            session.flush()
            return {
                "id": str(user.id),
                "profile_id": str(profile.id) if profile else None,
                "email": user.email,
                "headers": {"Authorization": "Bearer " + access_token(user)},
            }

    return create


@pytest.fixture
def request_body():
    return {
        "blood_group": "AB+",
        "units_required": 2,
        "city": "Karachi",
        "area": "Gulshan",
        "urgency": "CRITICAL",
        "contact_number": "+923001234567",
    }


@pytest.fixture
def workflow(client, factory, request_body):
    hospital = factory(Role.HOSPITAL)
    donor = factory()
    created = client.post("/api/v1/requests", json=request_body, headers=hospital["headers"])
    assert created.status_code == 201, created.text
    return hospital, donor, created.json()["data"]
