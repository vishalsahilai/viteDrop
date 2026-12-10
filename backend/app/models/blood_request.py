from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    BloodGroup,
    RequestStatus,
    Urgency,
)
from app.models.base import Base, Identity, Timestamps
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.donor_response import DonorResponse
    from app.models.hospital import Hospital


class BloodRequest(Identity, Timestamps, Base):
    __tablename__ = "blood_requests"
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    hospital_id: Mapped[UUID] = mapped_column(ForeignKey("hospitals.id"), index=True)
    hospital_name: Mapped[str] = mapped_column(String(160))
    blood_group: Mapped[BloodGroup] = mapped_column(enum(BloodGroup), index=True)
    units_required: Mapped[int]
    city: Mapped[str] = mapped_column(String(100), index=True)
    area: Mapped[str] = mapped_column(String(100))
    urgency: Mapped[Urgency] = mapped_column(enum(Urgency), index=True)
    contact_number: Mapped[str] = mapped_column(String(20))
    notes: Mapped[str | None] = mapped_column(String(2000))
    status: Mapped[RequestStatus] = mapped_column(enum(RequestStatus), default=RequestStatus.OPEN, index=True)
    fulfilled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancellation_reason: Mapped[str | None] = mapped_column(String(500))
    hospital: Mapped[Hospital] = relationship(back_populates="requests")
    responses: Mapped[list["DonorResponse"]] = relationship(back_populates="request")
    __table_args__ = (CheckConstraint("units_required > 0", name="positive_units"),)
