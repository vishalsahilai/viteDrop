from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, Created, Identity

if TYPE_CHECKING:
    from app.models.chat_session import ChatSession


class ChatMessage(Identity, Created, Base):
    __tablename__ = "chat_messages"
    session_id: Mapped[UUID] = mapped_column(ForeignKey("chat_sessions.id"), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    message_metadata: Mapped[dict] = mapped_column(JSONB, default=dict)
    session: Mapped[ChatSession] = relationship(back_populates="messages")
