from uuid import UUID

from pydantic import Field
from sqlalchemy import func, select

from app.chatbot.knowledge_loader import documents
from app.core.constants import BloodGroup, Role
from app.core.permissions import role, verified
from app.exceptions import require
from app.models import Donor, DonorResponse, User
from app.repositories.base import paginate
from app.schemas.contracts import Input, Text
from app.services import (
    donation_service,
    donor_service,
    matching_service,
    request_service,
    statistics_service,
)
from app.utils.blood_compatibility import DISCLAIMER, compatible_groups, is_compatible


class Empty(Input):
    pass


class Recipient(Input):
    recipient_group: BloodGroup


class Compatibility(Recipient):
    donor_group: BloodGroup


class Search(Recipient):
    city: Text | None = None
    area: Text | None = None
    exact_match_only: bool = False


class RequestIdentity(Input):
    request_id: UUID


class RequestFilter(Input):
    urgency: str | None = Field(default=None, pattern="^(CRITICAL|HIGH|NORMAL)$")


class Help(Input):
    topic: str = Field(default="application_guide.md", max_length=100)


def check_blood_compatibility(db, actor, args):
    return {"compatible": is_compatible(args.donor_group, args.recipient_group), "disclaimer": DISCLAIMER}


def get_compatible_donor_groups(db, actor, args):
    return {
        "recipient_group": args.recipient_group,
        "donor_groups": compatible_groups(args.recipient_group),
        "disclaimer": DISCLAIMER,
    }


def search_compatible_donors(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    return matching_service.search(
        db,
        actor,
        args.recipient_group,
        city=args.city,
        area=args.area,
        exact_match_only=args.exact_match_only,
        page_size=10,
    )


def get_emergency_requests(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    return request_service.list_requests(
        db, actor, urgency=args.urgency, page_size=10, compatible=actor.role == Role.DONOR
    )


def get_request_status(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    request = request_service.accessible(db, actor, args.request_id)
    return {"request_id": request.id, "status": request.status}


def get_request_progress(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    return request_service.progress(db, request_service.accessible(db, actor, args.request_id))


def get_my_donor_profile(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    return donor_service.own_profile(db, actor)


def get_my_donation_history(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    role(actor, Role.DONOR)
    return donation_service.history(db, actor, page_size=10)


def get_my_donor_responses(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    donor = donor_service.own_profile(db, actor)
    return paginate(
        db,
        select(DonorResponse)
        .where(DonorResponse.donor_id == donor.id)
        .order_by(DonorResponse.responded_at.desc(), DonorResponse.id),
        page_size=10,
    )


def get_available_donor_count(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    verified(actor)
    return {
        "count": db.scalar(
            select(func.count())
            .select_from(Donor)
            .join(User)
            .where(User.is_active.is_(True), Donor.is_available.is_(True))
        )
    }


def get_admin_statistics(db, actor, args):
    require(actor is not None, "Sign in required", 401)
    return statistics_service.statistics(db, actor)


def get_application_help(db, actor, args):
    docs = documents()
    return {"help": docs.get(args.topic, docs["application_guide.md"])}
