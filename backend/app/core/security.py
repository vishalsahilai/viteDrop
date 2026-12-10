import hashlib
import secrets
from datetime import timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import get_settings
from app.models.base import utcnow

hasher = PasswordHasher()


def hash_password(password):
    return hasher.hash(password)


def verify_password(password, hashed):
    try:
        return hasher.verify(hashed, password)
    except (VerificationError, InvalidHashError):
        return False


def access_token(user):
    config = get_settings()
    now = utcnow()
    return jwt.encode(
        {
            "sub": str(user.id),
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=config.access_token_expire_minutes),
        },
        config.secret_key,
        algorithm="HS256",
    )


def opaque_token():
    return secrets.token_urlsafe(48)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()
