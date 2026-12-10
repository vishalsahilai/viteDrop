from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    NotificationType,
)
from app.models.base import Base, Created, Identity
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.user import User


class Notification(Identity, Created, Base):
    __tablename__ = "notifications"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(160))
    message: Mapped[str] = mapped_column(String(1000))
    type: Mapped[NotificationType] = mapped_column(enum(NotificationType))
    reference_id: Mapped[UUID | None]
    is_read: Mapped[bool] = mapped_column(default=False)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user: Mapped[User] = relationship(back_populates="notifications")
    __table_args__ = (Index("ix_notifications_unread", "user_id", "is_read"),)
