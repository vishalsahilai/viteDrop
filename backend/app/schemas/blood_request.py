from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
)

from app.core.constants import (
    BloodGroup,
    RequestStatus,
    Urgency,
)
from app.schemas.common import Input, Patch, Phone, Text, TimestampOut


class RequestCreate(Input):
    hospital_id: UUID | None = None
    blood_group: BloodGroup
    units_required: int = Field(ge=1, le=100)
    city: Text
    area: Text
    urgency: Urgency
    contact_number: Phone
    notes: str | None = Field(default=None, max_length=2000)


class RequestPatch(Patch):
    blood_group: BloodGroup | None = None
    units_required: int | None = Field(default=None, ge=1, le=100)
    city: Text | None = None
    area: Text | None = None
    urgency: Urgency | None = None
    contact_number: Phone | None = None
    notes: str | None = Field(default=None, max_length=2000)


class Cancel(Input):
    reason: str = Field(min_length=1, max_length=500)


class RequestOut(TimestampOut):
    created_by: UUID
    hospital_id: UUID
    hospital_name: str
    blood_group: BloodGroup
    units_required: int
    city: str
    area: str
    urgency: Urgency
    contact_number: str
    notes: str | None
    status: RequestStatus
    fulfilled_at: datetime | None
    cancelled_at: datetime | None
    cancellation_reason: str | None


class Progress(BaseModel):
    units_required: int
    units_received: int
    units_remaining: int
    completion_percentage: float
    accepted_donors: int
    status: str
