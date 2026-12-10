from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database import get_db
from app.exceptions import AppError
from app.models import User

DB = Annotated[Session, Depends(get_db)]
bearer = HTTPBearer(auto_error=False)


def current_user(db: DB, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    try:
        if not credentials:
            raise ValueError()
        payload = jwt.decode(
            credentials.credentials,
            get_settings().secret_key,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "iat", "type"]},
        )
        if payload["type"] != "access":
            raise ValueError()
        user = db.get(User, UUID(payload["sub"]))
        if not user or not user.is_active:
            raise ValueError()
        return user
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AppError(401, "Valid authentication required", "UNAUTHORIZED") from None


Actor = Annotated[User, Depends(current_user)]
