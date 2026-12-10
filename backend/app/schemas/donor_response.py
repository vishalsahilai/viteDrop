from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
)

from app.core.constants import (
    ResponseStatus,
)
from app.schemas.blood_request import Progress, RequestOut
from app.schemas.common import Input, Record


class Respond(Input):
    response: ResponseStatus


class ResponseOut(Record):
    donor_id: UUID
    request_id: UUID
    response: ResponseStatus
    responded_at: datetime
    updated_at: datetime


class RespondOut(BaseModel):
    response: ResponseOut
    request: RequestOut
    progress: Progress
