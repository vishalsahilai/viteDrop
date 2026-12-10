from fastapi import APIRouter

from app.dependencies import DB, Actor
from app.schemas.contracts import Envelope, UserOut, UserPatch
from app.utils.response_utils import ok

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=Envelope[UserOut])
def me(actor: Actor):
    return ok(actor)


@router.patch("/me", response_model=Envelope[UserOut])
def patch(payload: UserPatch, actor: Actor, db: DB):
    actor.full_name = payload.full_name
    db.flush()
    return ok(actor)
