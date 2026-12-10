from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    ResponseStatus,
)
from app.models.base import Base, Identity, utcnow
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.blood_request import BloodRequest
    from app.models.donation import Donation
    from app.models.donor import Donor


class DonorResponse(Identity, Base):
    __tablename__ = "donor_responses"
    donor_id: Mapped[UUID] = mapped_column(ForeignKey("donors.id"), index=True)
    request_id: Mapped[UUID] = mapped_column(ForeignKey("blood_requests.id"), index=True)
    response: Mapped[ResponseStatus] = mapped_column(enum(ResponseStatus))
    responded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    donor: Mapped[Donor] = relationship(back_populates="responses")
    request: Mapped[BloodRequest] = relationship(back_populates="responses")
    donation: Mapped["Donation | None"] = relationship(back_populates="response")
    __table_args__ = (UniqueConstraint("donor_id", "request_id"),)
