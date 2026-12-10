import threading
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Request, Response

from app.core.config import get_settings
from app.core.constants import Role
from app.dependencies import DB, Actor
from app.exceptions import require
from app.schemas.contracts import (
    AuthOut,
    DonorRegistration,
    Envelope,
    HospitalRegistration,
    Login,
    PasswordChange,
    UserOut,
)
from app.services import auth_service as service
from app.utils.response_utils import ok

router = APIRouter(prefix="/auth", tags=["Authentication"])
_attempts = defaultdict(deque)
_lock = threading.Lock()


def rate_limit(request):
    key = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _lock:
        # Bound memory even when many unique source addresses are used.
        if len(_attempts) > 10000:
            for old_key in list(_attempts):
                if not _attempts[old_key] or _attempts[old_key][-1] < now - 60:
                    del _attempts[old_key]
        attempts = _attempts[key]
        while attempts and attempts[0] < now - 60:
            attempts.popleft()
        require(len(attempts) < 20, "Too many authentication attempts; retry in one minute", 429)
        attempts.append(now)


def origin_guard(request):
    origin = request.headers.get("origin")
    require(not origin or origin in get_settings().cors_origins, "Untrusted origin")
    require(request.headers.get("sec-fetch-site") != "cross-site", "Cross-site cookie request rejected")


def cookie(response, raw):
    config = get_settings()
    response.set_cookie(
        "refresh_token",
        raw,
        httponly=True,
        secure=config.cookie_secure,
        samesite=config.cookie_samesite,
        max_age=config.refresh_token_expire_days * 86400,
        path=config.api_v1_prefix + "/auth",
    )


@router.post("/register/donor", status_code=201, response_model=Envelope[UserOut])
def register_donor(payload: DonorRegistration, request: Request, db: DB):
    rate_limit(request)
    return ok(service.register(db, payload, Role.DONOR))


@router.post("/register/hospital", status_code=201, response_model=Envelope[UserOut])
def register_hospital(payload: HospitalRegistration, request: Request, db: DB):
    rate_limit(request)
    return ok(service.register(db, payload, Role.HOSPITAL))


@router.post("/login", response_model=Envelope[AuthOut])
def login(payload: Login, request: Request, response: Response, db: DB):
    rate_limit(request)
    origin_guard(request)
    data, raw, _ = service.login(db, payload)
    cookie(response, raw)
    return ok(data)


@router.post("/refresh", response_model=Envelope[AuthOut])
def refresh(request: Request, response: Response, db: DB):
    rate_limit(request)
    origin_guard(request)
    data, raw = service.rotate(db, request.cookies.get("refresh_token"))
    cookie(response, raw)
    return ok(data)


@router.post("/logout", response_model=Envelope[dict])
def logout(request: Request, response: Response, db: DB):
    origin_guard(request)
    service.logout(db, request.cookies.get("refresh_token"))
    response.delete_cookie("refresh_token", path=get_settings().api_v1_prefix + "/auth")
    return ok({})


@router.get("/me", response_model=Envelope[UserOut])
def me(actor: Actor):
    return ok(actor)


@router.post("/change-password", response_model=Envelope[dict])
def change_password(payload: PasswordChange, actor: Actor, db: DB):
    service.change_password(db, actor, payload)
    return ok({})
