from datetime import datetime
from typing import Annotated, Any, Generic, Literal, TypeVar
from uuid import UUID

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.utils.date_utils import validate_past_date
from app.utils.validators import normalize_phone

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


Phone = Annotated[
    str,
    StringConstraints(strip_whitespace=True, pattern=r"^\+?[0-9][0-9 ()-]{6,24}$"),
    AfterValidator(normalize_phone),
]

Password = Annotated[str, StringConstraints(min_length=8, max_length=1024)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Dated(Input):
    @field_validator("last_donation_date", check_fields=False)
    @classmethod
    def past_date(cls, value):
        return validate_past_date(value)


class Patch(Input):
    @model_validator(mode="after")
    def no_nulls(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None and field not in (
                "last_donation_date",
                "notes",
                "registration_number",
            ):
                raise ValueError(f"{field} cannot be null")
        return self


T = TypeVar("T")


class Envelope(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Operation completed successfully"
    data: T


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID


class CreatedOut(Record):
    created_at: datetime


class TimestampOut(CreatedOut):
    updated_at: datetime


class ErrorDetail(BaseModel):
    code: str
    details: list[dict[str, Any]]


class ErrorOut(BaseModel):
    success: Literal[False] = False
    message: str
    error: ErrorDetail
