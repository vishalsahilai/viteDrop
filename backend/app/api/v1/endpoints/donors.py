from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.v1.endpoints.matching import donors as search
from app.core.constants import Role
from app.core.permissions import verified
from app.dependencies import DB, Actor
from app.exceptions import require
from app.models import Donor
from app.repositories import response_repository
from app.repositories.base import get, paginate
from app.schemas.contracts import (
    Availability,
    DonationOut,
    DonorOut,
    DonorPatch,
    Envelope,
    MatchOut,
    Page,
    RequestOut,
    ResponseOut,
)
from app.services import donation_service, donor_service, request_service
from app.utils.response_utils import ok

router = APIRouter(prefix="/donors", tags=["Donors"])


@router.get("/me", response_model=Envelope[DonorOut])
def me(db: DB, actor: Actor):
    return ok(donor_service.own_profile(db, actor))


@router.patch("/me", response_model=Envelope[DonorOut])
def patch(payload: DonorPatch, db: DB, actor: Actor):
    return ok(donor_service.update_profile(db, actor, donor_service.own_profile(db, actor), payload))


@router.patch("/me/availability", response_model=Envelope[DonorOut])
def availability(payload: Availability, db: DB, actor: Actor):
    return ok(donor_service.update_profile(db, actor, donor_service.own_profile(db, actor), payload))


@router.get("/me/responses", response_model=Envelope[Page[ResponseOut]])
def responses(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    donor = donor_service.own_profile(db, actor)
    return ok(paginate(db, response_repository.for_donor(donor.id), page, page_size))


@router.get("/me/donations", response_model=Envelope[Page[DonationOut]])
def donations(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    donor_service.own_profile(db, actor)
    return ok(donation_service.history(db, actor, page, page_size))


@router.get("/me/compatible-requests", response_model=Envelope[Page[RequestOut]])
def requests(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    donor_service.own_profile(db, actor)
    return ok(request_service.list_requests(db, actor, page, page_size, compatible=True))


router.add_api_route("/search", search, methods=["GET"], response_model=Envelope[Page[MatchOut]])


@router.get("/{donor_id}", response_model=Envelope[DonorOut])
def detail(donor_id: UUID, db: DB, actor: Actor):
    donor = get(db, Donor, donor_id)
    if actor.role == Role.DONOR:
        require(donor.user_id == actor.id)
    else:
        verified(actor)
    return ok(donor)
