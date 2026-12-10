from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Notification


def notify(db: Session, user_id: UUID, title, message, kind, reference_id=None):
    db.add(Notification(user_id=user_id, title=title, message=message, type=kind, reference_id=reference_id))
