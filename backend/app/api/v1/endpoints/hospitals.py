from typing import Annotated

from fastapi import APIRouter, Query

from app.dependencies import DB, Actor
from app.schemas.contracts import Envelope, HospitalOut, HospitalPatch, Page, RequestOut
from app.services import hospital_service, request_service
from app.utils.response_utils import ok

router = APIRouter(prefix="/hospitals", tags=["Hospitals"])


@router.get("/me", response_model=Envelope[HospitalOut])
def me(db: DB, actor: Actor):
    return ok(hospital_service.own_profile(db, actor))


@router.patch("/me", response_model=Envelope[HospitalOut])
def patch(payload: HospitalPatch, db: DB, actor: Actor):
    return ok(hospital_service.update_profile(db, actor, payload))


@router.get("/me/requests", response_model=Envelope[Page[RequestOut]])
def requests(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    hospital_service.own_profile(db, actor)
    return ok(request_service.list_requests(db, actor, page, page_size))
