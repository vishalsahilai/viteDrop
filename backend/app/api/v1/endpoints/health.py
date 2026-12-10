from fastapi import APIRouter
from sqlalchemy import text

from app.dependencies import DB
from app.exceptions import AppError
from app.schemas.contracts import Envelope
from app.utils.response_utils import ok

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=Envelope[dict])
@router.get("/health/live", response_model=Envelope[dict])
def live():
    return ok({"status": "alive"})


@router.get("/health/ready", response_model=Envelope[dict])
def ready(db: DB):
    try:
        db.execute(text("SELECT 1 FROM alembic_version"))
    except Exception:
        raise AppError(503, "Database not ready", "NOT_READY") from None
    return ok({"status": "ready", "database": "connected"})
