from app.core.constants import (
    Role,
)
from app.schemas.common import Input, Text, TimestampOut


class UserPatch(Input):
    full_name: Text


class UserOut(TimestampOut):
    full_name: str
    email: str
    role: Role
    is_active: bool
