from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    Role,
)
from app.models.base import Base, Identity, Timestamps
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.audit_log import AuditLog
    from app.models.chat_session import ChatSession
    from app.models.donor import Donor
    from app.models.hospital import Hospital
    from app.models.notification import Notification
    from app.models.refresh_token import RefreshToken


class User(Identity, Timestamps, Base):
    __tablename__ = "users"
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(enum(Role), index=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    donor: Mapped["Donor | None"] = relationship(back_populates="user")
    hospital: Mapped["Hospital | None"] = relationship(back_populates="user", foreign_keys="Hospital.user_id")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="actor")
    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(back_populates="user")
