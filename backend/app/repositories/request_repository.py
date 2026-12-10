from sqlalchemy import case, func, select

from app.core.constants import Urgency
from app.models import BloodRequest


def filtered(
    blood_group=None,
    city=None,
    area=None,
    urgency=None,
    status=None,
    hospital_id=None,
    created_from=None,
    created_to=None,
):
    query = select(BloodRequest)
    for field, value in (
        (BloodRequest.blood_group, blood_group),
        (BloodRequest.urgency, urgency),
        (BloodRequest.status, status),
        (BloodRequest.hospital_id, hospital_id),
    ):
        if value is not None:
            query = query.where(field == value)
    for field, value in ((BloodRequest.city, city), (BloodRequest.area, area)):
        if value:
            query = query.where(func.lower(field) == value.strip().lower())
    if created_from:
        query = query.where(BloodRequest.created_at >= created_from)
    if created_to:
        query = query.where(BloodRequest.created_at <= created_to)
    return query.order_by(
        case(
            (BloodRequest.urgency == Urgency.CRITICAL, 0), (BloodRequest.urgency == Urgency.HIGH, 1), else_=2
        ),
        BloodRequest.created_at.desc(),
        BloodRequest.id,
    )
