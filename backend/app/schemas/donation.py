from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
)

from app.schemas.blood_request import Progress
from app.schemas.common import Input, Record


class Confirm(Input):
    response_id: UUID


class DonationOut(Record):
    response_id: UUID
    units: int
    confirmed_by: UUID
    confirmed_at: datetime


class ConfirmOut(BaseModel):
    donation: DonationOut
    progress: Progress
