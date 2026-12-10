from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.endpoints.requests import cancel, detail, listing
from app.core.constants import BloodGroup, Role, VerificationStatus
from app.core.permissions import role
from app.dependencies import DB, Actor
from app.models import Donor
from app.repositories import audit_repository, donor_repository, hospital_repository, user_repository
from app.repositories.base import get, paginate
from app.schemas.contracts import (
    AuditOut,
    DonationOut,
    DonorOut,
    DonorPatch,
    Envelope,
    HospitalOut,
    Page,
    RequestOut,
    UserOut,
    UserStatus,
    Verification,
)
from app.services import admin_service, donation_service, donor_service, statistics_service
from app.utils.response_utils import ok


def admin_only(actor: Actor):
    role(actor, Role.ADMIN)


router = APIRouter(prefix="/admin", tags=["Administration"], dependencies=[Depends(admin_only)])


@router.get("/stats", response_model=Envelope[dict])
def stats(db: DB, actor: Actor):
    return ok(statistics_service.statistics(db, actor))


@router.get("/users", response_model=Envelope[Page[UserOut]])
def users(
    db: DB,
    role: Role | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(paginate(db, user_repository.filtered(role, is_active, search), page, page_size))


@router.patch("/users/{user_id}/status", response_model=Envelope[UserOut])
def user_status(user_id: UUID, payload: UserStatus, db: DB, actor: Actor):
    return ok(admin_service.set_user_status(db, actor, user_id, payload.is_active))


@router.get("/donors", response_model=Envelope[Page[DonorOut]])
def donors(
    db: DB,
    blood_group: BloodGroup | None = None,
    city: str | None = None,
    area: str | None = None,
    is_available: bool | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(paginate(db, donor_repository.filtered(blood_group, city, area, is_available), page, page_size))


@router.get("/donors/{donor_id}", response_model=Envelope[DonorOut])
def donor(donor_id: UUID, db: DB):
    return ok(get(db, Donor, donor_id))


@router.patch("/donors/{donor_id}", response_model=Envelope[DonorOut])
def donor_patch(donor_id: UUID, payload: DonorPatch, db: DB, actor: Actor):
    return ok(donor_service.update_profile(db, actor, get(db, Donor, donor_id), payload))


@router.get("/hospitals", response_model=Envelope[Page[HospitalOut]])
def hospitals(
    db: DB,
    verification_status: VerificationStatus | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(paginate(db, hospital_repository.filtered(verification_status), page, page_size))


@router.patch("/hospitals/{hospital_id}/verification", response_model=Envelope[HospitalOut])
def verification(hospital_id: UUID, payload: Verification, db: DB, actor: Actor):
    return ok(admin_service.verify_hospital(db, actor, hospital_id, payload.verification_status))


router.add_api_route("/requests", listing, methods=["GET"], response_model=Envelope[Page[RequestOut]])
router.add_api_route("/requests/{request_id}", detail, methods=["GET"], response_model=Envelope[RequestOut])
router.add_api_route(
    "/requests/{request_id}/cancel", cancel, methods=["POST"], response_model=Envelope[RequestOut]
)


@router.get("/donations", response_model=Envelope[Page[DonationOut]])
def donations(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(donation_service.history(db, actor, page, page_size))


@router.get("/audit-logs", response_model=Envelope[Page[AuditOut]])
def logs(
    db: DB,
    action: str | None = None,
    actor_id: UUID | None = None,
    entity_type: str | None = None,
    created_from: datetime | None = None,
    created_to: datetime | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(
        paginate(
            db,
            audit_repository.filtered(action, actor_id, entity_type, created_from, created_to),
            page,
            page_size,
        )
    )
