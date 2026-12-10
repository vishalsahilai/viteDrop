from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    VerificationStatus,
)
from app.models.base import Base, Identity, Timestamps
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.blood_request import BloodRequest
    from app.models.user import User


class Hospital(Identity, Timestamps, Base):
    __tablename__ = "hospitals"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    hospital_name: Mapped[str] = mapped_column(String(160))
    registration_number: Mapped[str | None] = mapped_column(String(100))
    contact_number: Mapped[str] = mapped_column(String(20))
    city: Mapped[str] = mapped_column(String(100), index=True)
    area: Mapped[str] = mapped_column(String(100))
    address: Mapped[str] = mapped_column(String(500))
    verification_status: Mapped[VerificationStatus] = mapped_column(
        enum(VerificationStatus), default=VerificationStatus.PENDING
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verified_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    user: Mapped[User] = relationship(back_populates="hospital", foreign_keys=[user_id])
    requests: Mapped[list["BloodRequest"]] = relationship(back_populates="hospital")
