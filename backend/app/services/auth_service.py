from __future__ import annotations

from datetime import timedelta
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import Role
from app.core.security import access_token, digest, hash_password, opaque_token, verify_password
from app.exceptions import AppError, require
from app.models import Donor, Hospital, RefreshToken, User
from app.models.base import utcnow
from app.repositories import token_repository, user_repository
from app.services.audit_service import audit

# A dummy hash keeps unknown-account login work comparable to known-account login.
DUMMY_HASH = hash_password("not-a-real-account-password")


def register(db: Session, payload, role):
    values = payload.model_dump()
    email = str(values.pop("email")).lower()
    require(not user_repository.by_email(db, email), "Email already registered", 409)
    user = User(
        email=email,
        full_name=values.pop("full_name"),
        password_hash=hash_password(values.pop("password")),
        role=role,
    )
    db.add(user)
    db.flush()
    profile = (Donor if role == Role.DONOR else Hospital)(user_id=user.id, **values)
    db.add(profile)
    db.flush()
    audit(db, user, "REGISTER", user)
    return user


def issue(db: Session, user: User, family: UUID | None = None):
    raw = opaque_token()
    record = RefreshToken(
        user_id=user.id,
        token_hash=digest(raw),
        token_family_id=family or uuid4(),
        expires_at=utcnow() + timedelta(days=get_settings().refresh_token_expire_days),
    )
    db.add(record)
    db.flush()
    return (
        {
            "access_token": access_token(user),
            "token_type": "bearer",
            "expires_in": get_settings().access_token_expire_minutes * 60,
            "user": user,
        },
        raw,
        record,
    )


def login(db: Session, payload):
    user = user_repository.by_email(db, str(payload.email))
    valid = verify_password(payload.password, user.password_hash if user else DUMMY_HASH)
    require(user is not None and valid and user.is_active, "Invalid email or password", 401)
    return issue(db, user)


def rotate(db: Session, raw: str | None):
    require(bool(raw), "Refresh cookie required", 401)
    # Lock the user before all their refresh records to serialize rotations across a family.
    found = token_repository.by_hash(db, digest(raw))
    require(found is not None, "Invalid refresh token", 401)
    user = db.scalar(select(User).where(User.id == found.user_id).with_for_update())
    token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.id == found.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if token.revoked_at:
        db.execute(
            update(RefreshToken)
            .where(RefreshToken.token_family_id == token.token_family_id)
            .values(revoked_at=utcnow())
        )
        db.commit()  # Reuse revocation must survive the unauthorized error rollback.
        raise AppError(401, "Refresh token reuse detected; sign in again")
    require(token.expires_at > utcnow() and user.is_active, "Refresh token expired or account inactive", 401)
    data, new_raw, new_record = issue(db, user, token.token_family_id)
    token.revoked_at, token.replaced_by = utcnow(), new_record.id
    return data, new_raw


def logout(db: Session, raw: str | None):
    if raw:
        token = token_repository.by_hash(db, digest(raw))
        if token:
            db.execute(
                update(RefreshToken)
                .where(RefreshToken.token_family_id == token.token_family_id)
                .values(revoked_at=utcnow())
            )


def change_password(db: Session, user: User, payload):
    require(
        verify_password(payload.current_password, user.password_hash), "Current password is incorrect", 400
    )
    user.password_hash = hash_password(payload.new_password)
    db.execute(update(RefreshToken).where(RefreshToken.user_id == user.id).values(revoked_at=utcnow()))
    audit(db, user, "PASSWORD_CHANGED", user)
