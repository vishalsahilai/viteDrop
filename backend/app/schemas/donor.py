from datetime import date
from uuid import UUID

from app.core.constants import (
    BloodGroup,
)
from app.schemas.auth import Registration
from app.schemas.common import Dated, Input, Patch, Phone, Text, TimestampOut


class DonorRegistration(Registration, Dated):
    blood_group: BloodGroup
    last_donation_date: date | None = None
    is_available: bool = True


class DonorPatch(Patch, Dated):
    blood_group: BloodGroup | None = None
    contact_number: Phone | None = None
    city: Text | None = None
    area: Text | None = None
    last_donation_date: date | None = None
    is_available: bool | None = None


class Availability(Input):
    is_available: bool


class DonorOut(TimestampOut):
    user_id: UUID
    blood_group: BloodGroup
    contact_number: str
    city: str
    area: str
    is_available: bool
    last_donation_date: date | None
