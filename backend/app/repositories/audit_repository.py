from sqlalchemy import select

from app.models import AuditLog


def filtered(action=None, actor_id=None, entity_type=None, created_from=None, created_to=None):
    query = select(AuditLog)
    for field, value in (
        (AuditLog.action, action),
        (AuditLog.actor_id, actor_id),
        (AuditLog.entity_type, entity_type),
    ):
        if value is not None:
            query = query.where(field == value)
    if created_from:
        query = query.where(AuditLog.created_at >= created_from)
    if created_to:
        query = query.where(AuditLog.created_at <= created_to)
    return query.order_by(AuditLog.created_at.desc(), AuditLog.id)
