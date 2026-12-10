from __future__ import annotations

from sqlalchemy import case, exists, func, select
from sqlalchemy.orm import Session

from app.core.constants import ACTIVE_STATUSES, BloodGroup, ResponseStatus
from app.core.permissions import verified
from app.models import BloodRequest, Donation, Donor, DonorResponse, User
from app.repositories.base import paginate
from app.utils.blood_compatibility import compatible_groups
from app.utils.response_utils import serialize


def matching_query(
    blood_group: BloodGroup,
    city: str | None = None,
    area: str | None = None,
    exact_match_only: bool = False,
    is_available: bool | None = True,
    name: str | None = None,
):
    committed = exists(
        select(DonorResponse.id)
        .join(BloodRequest)
        .outerjoin(Donation)
        .where(
            DonorResponse.donor_id == Donor.id,
            DonorResponse.response == ResponseStatus.ACCEPTED,
            BloodRequest.status.in_(ACTIVE_STATUSES),
            Donation.id.is_(None),
        )
    )
    query = (
        select(Donor)
        .join(User)
        .where(
            User.is_active.is_(True),
            Donor.blood_group.in_([blood_group] if exact_match_only else compatible_groups(blood_group)),
            ~committed,
        )
    )
    if is_available is not None:
        query = query.where(Donor.is_available == is_available)
    if city:
        query = query.where(func.lower(Donor.city) == city.strip().lower())
    if area:
        query = query.where(func.lower(Donor.area) == area.strip().lower())
    if name:
        query = query.where(User.full_name.ilike("%" + name + "%"))
    return query


def search(
    db: Session,
    user: User,
    blood_group: BloodGroup,
    city: str | None = None,
    area: str | None = None,
    exact_match_only: bool = False,
    is_available: bool | None = True,
    name: str | None = None,
    preferred_area: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    verified(user)
    query = matching_query(blood_group, city, area, exact_match_only, is_available, name)
    ordering = [case((Donor.blood_group == blood_group, 0), else_=1)]
    if preferred_area:
        ordering.append(case((func.lower(Donor.area) == preferred_area.lower().strip(), 0), else_=1))
    result = paginate(db, query.order_by(*ordering, Donor.created_at, Donor.id), page, page_size)
    result["items"] = [
        {
            **serialize(d),
            "display_name": d.user.full_name,
            "match_type": "EXACT" if d.blood_group == blood_group else "COMPATIBLE",
            "eligibility_review_required": True,
        }
        for d in result["items"]
    ]
    return result
