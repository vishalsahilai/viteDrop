from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.core.constants import BloodGroup, RequestStatus, Urgency
from app.core.permissions import owner
from app.dependencies import DB, Actor
from app.repositories import response_repository
from app.repositories.base import paginate
from app.schemas.contracts import (
    Cancel,
    Confirm,
    ConfirmOut,
    Envelope,
    MatchOut,
    Page,
    Progress,
    RequestCreate,
    RequestOut,
    RequestPatch,
    Respond,
    RespondOut,
    ResponseOut,
)
from app.services import donation_service, matching_service
from app.services import request_service as service
from app.utils.response_utils import ok

router = APIRouter(prefix="/requests", tags=["Emergency requests"])


@router.post("", status_code=201, response_model=Envelope[RequestOut])
def create(payload: RequestCreate, db: DB, actor: Actor):
    return ok(service.create(db, actor, payload))


@router.get("", response_model=Envelope[Page[RequestOut]])
def listing(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    blood_group: BloodGroup | None = None,
    city: str | None = None,
    area: str | None = None,
    urgency: Urgency | None = None,
    status: RequestStatus | None = None,
    hospital_id: UUID | None = None,
    created_from: datetime | None = None,
    created_to: datetime | None = None,
):
    return ok(
        service.list_requests(
            db,
            actor,
            page,
            page_size,
            blood_group,
            city,
            area,
            urgency,
            status,
            hospital_id,
            created_from,
            created_to,
        )
    )


@router.get("/{request_id}", response_model=Envelope[RequestOut])
def detail(request_id: UUID, db: DB, actor: Actor):
    return ok(service.accessible(db, actor, request_id))


@router.patch("/{request_id}", response_model=Envelope[RequestOut])
def patch(request_id: UUID, payload: RequestPatch, db: DB, actor: Actor):
    return ok(service.edit(db, actor, request_id, payload))


@router.get("/{request_id}/matches", response_model=Envelope[Page[MatchOut]])
def matches(
    request_id: UUID,
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    request = service.accessible(db, actor, request_id)
    owner(actor, request)
    return ok(
        matching_service.search(
            db,
            actor,
            request.blood_group,
            city=request.city,
            preferred_area=request.area,
            page=page,
            page_size=page_size,
        )
    )


@router.get("/{request_id}/responses", response_model=Envelope[Page[ResponseOut]])
def responses(
    request_id: UUID,
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    request = service.accessible(db, actor, request_id)
    owner(actor, request)
    return ok(paginate(db, response_repository.for_request(request.id), page, page_size))


@router.get("/{request_id}/progress", response_model=Envelope[Progress])
def progress(request_id: UUID, db: DB, actor: Actor):
    return ok(service.progress(db, service.accessible(db, actor, request_id)))


@router.post("/{request_id}/respond", response_model=Envelope[RespondOut])
def respond(request_id: UUID, payload: Respond, db: DB, actor: Actor):
    return ok(service.respond(db, actor, request_id, payload.response))


@router.post("/{request_id}/cancel", response_model=Envelope[RequestOut])
def cancel(request_id: UUID, payload: Cancel, db: DB, actor: Actor):
    return ok(service.cancel(db, actor, request_id, payload.reason))


@router.post("/{request_id}/confirm-donation", response_model=Envelope[ConfirmOut])
def confirm(request_id: UUID, payload: Confirm, db: DB, actor: Actor):
    return ok(donation_service.confirm(db, actor, request_id, payload.response_id))
