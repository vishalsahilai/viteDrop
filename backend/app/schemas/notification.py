from datetime import datetime
from uuid import UUID

from app.core.constants import (
    NotificationType,
)
from app.schemas.common import CreatedOut


class NotificationOut(CreatedOut):
    user_id: UUID
    title: str
    message: str
    type: NotificationType
    reference_id: UUID | None
    is_read: bool
    read_at: datetime | None
