from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.dependencies import DB, Actor
from app.schemas.contracts import DonationOut, Envelope, Page
from app.services import donation_service
from app.utils.response_utils import ok

router = APIRouter(prefix="/donations", tags=["Donations"])


@router.get("/me", response_model=Envelope[Page[DonationOut]])
def history(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(donation_service.history(db, actor, page, page_size))


@router.get("/{donation_id}", response_model=Envelope[DonationOut])
def detail(donation_id: UUID, db: DB, actor: Actor):
    return ok(donation_service.detail(db, actor, donation_id))
