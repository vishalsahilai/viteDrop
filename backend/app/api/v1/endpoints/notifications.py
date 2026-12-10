from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.dependencies import DB, Actor
from app.exceptions import require
from app.models import Notification
from app.models.base import utcnow
from app.repositories import notification_repository
from app.repositories.base import get, paginate
from app.schemas.contracts import Envelope, NotificationOut, Page
from app.utils.response_utils import ok

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=Envelope[Page[NotificationOut]])
def listing(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(paginate(db, notification_repository.for_user(actor.id), page, page_size))


@router.get("/unread-count", response_model=Envelope[dict])
def unread(db: DB, actor: Actor):
    return ok({"count": notification_repository.unread_count(db, actor.id)})


@router.patch("/read-all", response_model=Envelope[dict])
def read_all(db: DB, actor: Actor):
    notification_repository.read_all(db, actor.id)
    return ok({})


@router.patch("/{notification_id}/read", response_model=Envelope[NotificationOut])
def read(notification_id: UUID, db: DB, actor: Actor):
    notification = get(db, Notification, notification_id)
    require(notification.user_id == actor.id)
    notification.is_read, notification.read_at = True, utcnow()
    return ok(notification)


@router.delete("/{notification_id}", status_code=204)
def delete(notification_id: UUID, db: DB, actor: Actor):
    notification = get(db, Notification, notification_id)
    require(notification.user_id == actor.id)
    db.delete(notification)
