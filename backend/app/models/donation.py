from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, Identity, utcnow

if TYPE_CHECKING:
    from app.models.donor_response import DonorResponse


class Donation(Identity, Base):
    __tablename__ = "donations"
    response_id: Mapped[UUID] = mapped_column(ForeignKey("donor_responses.id"), unique=True)
    units: Mapped[int] = mapped_column(default=1)
    confirmed_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    confirmed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    response: Mapped[DonorResponse] = relationship(back_populates="donation")
    __table_args__ = (CheckConstraint("units = 1", name="one_unit"),)
