from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    BloodGroup,
)
from app.models.base import Base, Identity, Timestamps
from app.models.types import enum

if TYPE_CHECKING:
    from app.models.donor_response import DonorResponse
    from app.models.user import User


class Donor(Identity, Timestamps, Base):
    __tablename__ = "donors"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    blood_group: Mapped[BloodGroup] = mapped_column(enum(BloodGroup), index=True)
    contact_number: Mapped[str] = mapped_column(String(20))
    city: Mapped[str] = mapped_column(String(100), index=True)
    area: Mapped[str] = mapped_column(String(100), index=True)
    last_donation_date: Mapped[date | None]
    is_available: Mapped[bool] = mapped_column(default=True, index=True)
    user: Mapped[User] = relationship(back_populates="donor")
    responses: Mapped[list["DonorResponse"]] = relationship(back_populates="donor")
    __table_args__ = (Index("ix_donors_matching", "blood_group", "is_available", "city"),)
