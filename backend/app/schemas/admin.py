from typing import Any
from uuid import UUID

from app.core.constants import (
    VerificationStatus,
)
from app.schemas.common import CreatedOut, Input


class UserStatus(Input):
    is_active: bool


class Verification(Input):
    verification_status: VerificationStatus


class AuditOut(CreatedOut):
    actor_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    details: dict[str, Any]
