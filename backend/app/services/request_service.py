from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import (
    ACTIVE_STATUSES,
    BloodGroup,
    NotificationType,
    RequestStatus,
    ResponseStatus,
    Role,
    VerificationStatus,
)
from app.core.permissions import owner, role, verified
from app.exceptions import require
from app.models import BloodRequest, Donation, Donor, DonorResponse, Hospital, User
from app.models.base import utcnow
from app.repositories import donation_repository, request_repository, response_repository
from app.repositories.base import get, paginate
from app.services.audit_service import audit
from app.services.matching_service import matching_query
from app.services.notification_service import notify
from app.utils.blood_compatibility import is_compatible


def accessible(db: Session, user: User, request_id: UUID, lock: bool = False):
    request = get(db, BloodRequest, request_id, lock=lock)
    if user.role == Role.DONOR:
        donor = user.donor
        responded = db.scalar(
            select(DonorResponse.id).where(
                DonorResponse.request_id == request.id, DonorResponse.donor_id == donor.id
            )
        )
        require(
            is_compatible(donor.blood_group, request.blood_group) or responded, "Request is not accessible"
        )
    else:
        owner(user, request)
    return request


def progress(db: Session, request: BloodRequest):
    units = donation_repository.confirmed_units(db, request.id)
    accepted = response_repository.accepted_count(db, request.id)
    return {
        "units_required": request.units_required,
        "units_received": units,
        "units_remaining": max(0, request.units_required - units),
        "completion_percentage": round(100 * units / request.units_required, 2),
        "accepted_donors": accepted,
        "status": request.status,
    }


def recalculate(db: Session, actor: User, request: BloodRequest):
    db.flush()
    if request.status == RequestStatus.CANCELLED:
        return
    counts = progress(db, request)
    status = (
        RequestStatus.FULFILLED
        if counts["units_received"] >= request.units_required
        else RequestStatus.DONOR_FOUND
        if counts["accepted_donors"] or counts["units_received"]
        else RequestStatus.OPEN
    )
    if status != request.status:
        previous = request.status
        request.status = status
        if status == RequestStatus.FULFILLED:
            request.fulfilled_at = utcnow()
        audit(db, actor, "REQUEST_STATUS_CHANGED", request, {"previous": previous, "status": status})
        notify(
            db,
            request.hospital.user_id,
            "Request status changed",
            f"Request is now {status}.",
            NotificationType.REQUEST_STATUS_CHANGED,
            request.id,
        )
        if status == RequestStatus.FULFILLED:
            for response in db.scalars(select(DonorResponse).where(DonorResponse.request_id == request.id)):
                notify(
                    db,
                    response.donor.user_id,
                    "Request fulfilled",
                    "The request has received all required units.",
                    NotificationType.REQUEST_STATUS_CHANGED,
                    request.id,
                )
    db.flush()


def create(db: Session, actor: User, payload):
    verified(actor)
    values = payload.model_dump()
    hospital_id = values.pop("hospital_id")
    if actor.role == Role.HOSPITAL:
        require(hospital_id is None or hospital_id == actor.hospital.id)
        hospital = actor.hospital
    else:
        require(hospital_id is not None, "Admin must specify hospital_id", 422)
        hospital = get(db, Hospital, hospital_id)
    require(
        hospital.verification_status == VerificationStatus.VERIFIED and hospital.user.is_active,
        "Active verified hospital required",
    )
    request = BloodRequest(
        created_by=actor.id, hospital_id=hospital.id, hospital_name=hospital.hospital_name, **values
    )
    db.add(request)
    db.flush()
    audit(db, actor, "REQUEST_CREATED", request)
    for donor in db.scalars(matching_query(request.blood_group, request.city)):
        notify(
            db,
            donor.user_id,
            "Compatible emergency request",
            f"{request.blood_group} requested in {request.city}.",
            NotificationType.EMERGENCY_REQUEST,
            request.id,
        )
    return request


def list_requests(
    db: Session,
    user: User,
    page: int = 1,
    page_size: int = 20,
    blood_group: BloodGroup = None,
    city: str | None = None,
    area: str | None = None,
    urgency=None,
    status=None,
    hospital_id: UUID = None,
    created_from: datetime | None = None,
    created_to: datetime | None = None,
    compatible: bool = False,
):
    query = request_repository.filtered(
        blood_group, city, area, urgency, status, hospital_id, created_from, created_to
    )
    if user.role == Role.HOSPITAL:
        query = query.where(BloodRequest.hospital_id == user.hospital.id)
    elif user.role == Role.DONOR:
        groups = [g for g in BloodGroup if is_compatible(user.donor.blood_group, g)]
        query = query.where(BloodRequest.blood_group.in_(groups))
        if compatible:
            query = query.where(BloodRequest.status.in_(ACTIVE_STATUSES))
    return paginate(db, query, page, page_size)


def edit(db: Session, actor: User, request_id: UUID, payload):
    request = accessible(db, actor, request_id, lock=True)
    owner(actor, request)
    require(request.status in ACTIVE_STATUSES, "Closed requests cannot be edited", 409)
    values = payload.model_dump(exclude_unset=True)
    commitments = db.scalar(
        select(DonorResponse.id).where(
            DonorResponse.request_id == request.id, DonorResponse.response == ResponseStatus.ACCEPTED
        )
    )
    if commitments:
        require(
            not any(
                key in values and values[key] != getattr(request, key)
                for key in ("blood_group", "city", "area")
            ),
            "Cannot change blood group or location after donor commitments",
            409,
        )
    require(
        values.get("units_required", request.units_required) >= progress(db, request)["units_received"],
        "Units cannot be below confirmed donations",
        409,
    )
    for key, value in values.items():
        setattr(request, key, value)
    recalculate(db, actor, request)
    audit(db, actor, "REQUEST_UPDATED", request)
    return request


def respond(db: Session, actor: User, request_id: UUID, response_status):
    role(actor, Role.DONOR)
    # Lock request then donor consistently with confirmation; donor lock serializes cross-request commitments.
    request = get(db, BloodRequest, request_id, lock=True)
    donor = get(db, Donor, actor.donor.id, lock=True)
    require(request.status in ACTIVE_STATUSES, "Request is closed", 409)
    require(is_compatible(donor.blood_group, request.blood_group), "Incompatible blood group", 409)
    response = db.scalar(
        select(DonorResponse).where(
            DonorResponse.donor_id == donor.id, DonorResponse.request_id == request.id
        )
    )
    require(not response or not response.donation, "Confirmed responses cannot change", 409)
    if response_status == ResponseStatus.ACCEPTED:
        require(donor.is_available, "Donor is unavailable", 409)
        conflict = db.scalar(
            select(DonorResponse.id)
            .join(BloodRequest)
            .outerjoin(Donation)
            .where(
                DonorResponse.donor_id == donor.id,
                DonorResponse.request_id != request.id,
                DonorResponse.response == ResponseStatus.ACCEPTED,
                BloodRequest.status.in_(ACTIVE_STATUSES),
                Donation.id.is_(None),
            )
        )
        require(not conflict, "Donor already has an active commitment", 409)
    if response:
        require(response.response != response_status, "Response already recorded", 409)
        response.response = response_status
    else:
        response = DonorResponse(donor_id=donor.id, request_id=request.id, response=response_status)
        db.add(response)
    recalculate(db, actor, request)
    audit(db, actor, "DONOR_RESPONDED", response, {"response": response_status})
    notify(
        db,
        request.hospital.user_id,
        "Donor response",
        f"A donor {response_status.lower()} the request.",
        NotificationType.DONOR_RESPONSE,
        request.id,
    )
    return {"response": response, "request": request, "progress": progress(db, request)}


def cancel(db: Session, actor: User, request_id: UUID, reason: str):
    request = accessible(db, actor, request_id, lock=True)
    owner(actor, request)
    require(request.status in ACTIVE_STATUSES, "Request is already closed", 409)
    request.status, request.cancelled_at, request.cancellation_reason = (
        RequestStatus.CANCELLED,
        utcnow(),
        reason,
    )
    audit(db, actor, "REQUEST_CANCELLED", request)
    recipients = {request.hospital.user_id} | {r.donor.user_id for r in request.responses}
    for user_id in recipients:
        notify(db, user_id, "Request cancelled", reason, NotificationType.REQUEST_STATUS_CHANGED, request.id)
    return request
