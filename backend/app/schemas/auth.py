from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)

from app.schemas.common import Input, Password, Phone, Text
from app.schemas.user import UserOut


class Registration(Input):
    full_name: Text
    email: EmailStr
    password: Password
    contact_number: Phone
    city: Text
    area: Text

    @field_validator("email")
    @classmethod
    def lower_email(cls, value):
        return str(value).lower()


class Login(Input):
    email: EmailStr
    password: str = Field(min_length=1, max_length=1024)


class PasswordChange(Input):
    current_password: str = Field(min_length=1, max_length=1024)
    new_password: Password


class AuthOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"]
    expires_in: int
    user: UserOut
