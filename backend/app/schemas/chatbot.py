from typing import Any
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
)

from app.schemas.common import CreatedOut, Input, Page, TimestampOut


class ChatInput(Input):
    message: str = Field(min_length=1, max_length=4000)


class SessionCreate(Input):
    title: str = Field(default="New conversation", min_length=1, max_length=100)


class SessionOut(TimestampOut):
    user_id: UUID
    title: str


class MessageOut(CreatedOut):
    session_id: UUID
    role: str
    content: str
    message_metadata: dict[str, Any]


class ChatOut(BaseModel):
    session_id: UUID | None
    message_id: UUID | None
    reply: str
    mode: str
    sources: list[str]
    structured_results: list[dict[str, Any]]
    suggested_actions: list[str]


class ConversationOut(BaseModel):
    session: SessionOut
    messages: Page[MessageOut]
