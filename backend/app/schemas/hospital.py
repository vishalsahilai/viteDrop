from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import (
    Field,
    StringConstraints,
)

from app.core.constants import (
    VerificationStatus,
)
from app.schemas.auth import Registration
from app.schemas.common import Patch, Phone, Text, TimestampOut


class HospitalRegistration(Registration):
    hospital_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    registration_number: Text | None = None
    address: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class HospitalPatch(Patch):
    hospital_name: Annotated[str | None, Field(min_length=1, max_length=160)] = None
    registration_number: Text | None = None
    contact_number: Phone | None = None
    city: Text | None = None
    area: Text | None = None
    address: Annotated[str | None, Field(min_length=1, max_length=500)] = None


class HospitalOut(TimestampOut):
    user_id: UUID
    hospital_name: str
    registration_number: str | None
    contact_number: str
    city: str
    area: str
    address: str
    verification_status: VerificationStatus
    verified_at: datetime | None
    verified_by: UUID | None
