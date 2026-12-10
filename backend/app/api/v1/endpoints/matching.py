from typing import Annotated

from fastapi import APIRouter, Query

from app.core.constants import BloodGroup
from app.dependencies import DB, Actor
from app.schemas.contracts import Envelope, MatchOut, Page
from app.services.matching_service import search
from app.utils.blood_compatibility import COMPATIBILITY, DISCLAIMER, compatible_groups, is_compatible
from app.utils.response_utils import ok

router = APIRouter(prefix="/matching", tags=["Matching"])


@router.get("/donors", response_model=Envelope[Page[MatchOut]])
def donors(
    db: DB,
    actor: Actor,
    blood_group: BloodGroup,
    city: str | None = None,
    area: str | None = None,
    exact_match_only: bool = False,
    is_available: bool = True,
    name: str | None = None,
    preferred_area: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(
        search(
            db,
            actor,
            blood_group,
            city,
            area,
            exact_match_only,
            is_available,
            name,
            preferred_area,
            page,
            page_size,
        )
    )


@router.get("/compatibility", response_model=Envelope[dict])
def compatibility(donor_group: BloodGroup | None = None, recipient_group: BloodGroup | None = None):
    data = {"recipient_to_donors": COMPATIBILITY, "disclaimer": DISCLAIMER}
    if donor_group and recipient_group:
        data["compatible"] = is_compatible(donor_group, recipient_group)
    return ok(data)


@router.get("/compatible-groups/{blood_group}", response_model=Envelope[dict])
def groups(blood_group: BloodGroup):
    return ok(
        {
            "recipient_group": blood_group,
            "donor_groups": compatible_groups(blood_group),
            "disclaimer": DISCLAIMER,
        }
    )
