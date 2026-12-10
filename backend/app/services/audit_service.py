from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import AuditLog, User


def audit(db: Session, actor: User, action, entity, details=None):
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            action=action,
            entity_type=entity.__tablename__,
            entity_id=entity.id,
            details=details or {},
        )
    )
