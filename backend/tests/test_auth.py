from datetime import timedelta

import jwt
from sqlalchemy import select

from app.core.config import get_settings
from app.core.constants import Role
from app.database import SessionLocal
from app.models import RefreshToken
from app.models.base import utcnow


def payload():
    return {
        "full_name": "Demo Donor",
        "email": "Donor@EXAMPLE.com",
        "password": "StrongPass123!",
        "blood_group": "A+",
        "contact_number": "+923001234567",
        "city": "Karachi",
        "area": "Gulshan",
    }


def test_registration_login_rotation_reuse_logout(client):
    response = client.post("/api/v1/auth/register/donor", json=payload())
    assert response.status_code == 201, response.text
    assert response.json()["data"]["email"] == "donor@example.com"
    assert "password_hash" not in response.text
    assert client.post("/api/v1/auth/register/donor", json=payload()).status_code == 409
    response = client.post(
        "/api/v1/auth/login", json={"email": "donor@example.com", "password": payload()["password"]}
    )
    assert response.status_code == 200
    assert "HttpOnly" in response.headers["set-cookie"]
    raw = client.cookies.get("refresh_token")
    token = response.json()["data"]["access_token"]
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + token}).status_code == 200
    assert client.post("/api/v1/auth/refresh").status_code == 200
    assert client.cookies.get("refresh_token") != raw
    with SessionLocal() as db:
        assert not db.scalar(select(RefreshToken).where(RefreshToken.token_hash == raw))
    response = client.post("/api/v1/auth/refresh", headers={"Cookie": "refresh_token=" + raw})
    assert response.status_code == 401
    assert client.post("/api/v1/auth/refresh").status_code == 401
    assert client.post("/api/v1/auth/logout").status_code == 200


def test_bad_login_inactive_expired_and_wrong_type(client, factory):
    donor = factory()
    assert (
        client.post("/api/v1/auth/login", json={"email": donor["email"], "password": "wrong"}).status_code
        == 401
    )
    inactive = factory(active=False)
    assert client.get("/api/v1/auth/me", headers=inactive["headers"]).status_code == 401
    for claims in (
        {"exp": utcnow() - timedelta(seconds=1), "type": "access"},
        {"exp": utcnow() + timedelta(hours=1), "type": "refresh"},
    ):
        token = jwt.encode(
            {"sub": donor["id"], "iat": utcnow(), **claims}, get_settings().secret_key, algorithm="HS256"
        )
        assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + token}).status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401


def test_password_change_revokes_refresh(client, factory):
    donor = factory()
    client.post("/api/v1/auth/login", json={"email": donor["email"], "password": "StrongPass123!"})
    assert (
        client.post(
            "/api/v1/auth/change-password",
            headers=donor["headers"],
            json={"current_password": "StrongPass123!", "new_password": "UpdatedStrong123!"},
        ).status_code
        == 200
    )
    assert client.post("/api/v1/auth/refresh").status_code == 401
    assert (
        client.post(
            "/api/v1/auth/login", json={"email": donor["email"], "password": "UpdatedStrong123!"}
        ).status_code
        == 200
    )


def test_auth_rate_and_origin(client):
    for _ in range(20):
        assert (
            client.post(
                "/api/v1/auth/login", json={"email": "unknown@example.com", "password": "bad"}
            ).status_code
            == 401
        )
    assert (
        client.post(
            "/api/v1/auth/login", json={"email": "unknown@example.com", "password": "bad"}
        ).status_code
        == 429
    )
    assert client.post("/api/v1/auth/logout", headers={"Origin": "https://evil.example"}).status_code == 403


def test_public_cannot_create_admin(client):
    values = payload()
    values["role"] = Role.ADMIN
    assert client.post("/api/v1/auth/register/donor", json=values).status_code == 422


def test_invalid_registration_rolls_back(client):
    for patch in (
        {"email": "bad"},
        {"password": "short"},
        {"contact_number": "+123456789012345678901"},
        {"blood_group": "X+"},
        {"city": " "},
    ):
        assert client.post("/api/v1/auth/register/donor", json={**payload(), **patch}).status_code == 422
    assert client.post("/api/v1/auth/register/donor", json=payload()).status_code == 201


def test_expired_refresh_and_logout_revocation(client, factory):
    from app.core.security import digest

    donor = factory()
    client.post("/api/v1/auth/login", json={"email": donor["email"], "password": "StrongPass123!"})
    raw = client.cookies.get("refresh_token")
    with SessionLocal.begin() as db:
        record = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == digest(raw)))
        record.expires_at = utcnow() - timedelta(seconds=1)
    assert client.post("/api/v1/auth/refresh").status_code == 401
    client.post("/api/v1/auth/login", json={"email": donor["email"], "password": "StrongPass123!"})
    new_raw = client.cookies.get("refresh_token")
    assert client.post("/api/v1/auth/logout").status_code == 200
    assert (
        client.post("/api/v1/auth/refresh", headers={"Cookie": "refresh_token=" + new_raw}).status_code == 401
    )
