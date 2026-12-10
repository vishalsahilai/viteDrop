from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import RefreshToken
from app.utils.date_utils import utcnow


def by_hash(db: Session, token_hash: str) -> RefreshToken | None:
    return db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))


def revoke_family(db: Session, family_id: UUID) -> None:
    db.execute(
        update(RefreshToken).where(RefreshToken.token_family_id == family_id).values(revoked_at=utcnow())
    )


def revoke_user(db: Session, user_id: UUID) -> None:
    db.execute(update(RefreshToken).where(RefreshToken.user_id == user_id).values(revoked_at=utcnow()))
