import logging
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.api.v1.endpoints.health import router as health_router
from app.api.v1.router import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.exceptions import AppError
from app.schemas.contracts import ErrorOut

config = get_settings()
configure_logging(config.log_level)
logger = logging.getLogger("lifelink")
app = FastAPI(
    title=config.app_name,
    version=config.app_version,
    description="Blood donor and emergency request coordination API. Educational matching; clinical validation is required.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Request-ID"],
)
app.include_router(
    router,
    prefix=config.api_v1_prefix,
    responses={code: {"model": ErrorOut} for code in (400, 401, 403, 404, 409, 422, 429, 500, 503)},
)
app.include_router(health_router)


def error(status, message, code, details=None):
    return JSONResponse(
        status_code=status,
        content={"success": False, "message": message, "error": {"code": code, "details": details or []}},
    )


@app.exception_handler(AppError)
async def business_error(request, exc):
    return error(exc.status, exc.message, exc.code)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    details = [{"location": list(e["loc"]), "message": e["msg"], "type": e["type"]} for e in exc.errors()]
    return error(422, "Validation failed", "VALIDATION_ERROR", details)


@app.exception_handler(IntegrityError)
async def conflict_error(request, exc):
    return error(409, "Record conflicts with existing data", "CONFLICT")


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return error(exc.status_code, str(exc.detail), "HTTP_ERROR")


@app.exception_handler(Exception)
async def unexpected_error(request, exc):
    logger.error(
        "Unhandled exception type=%s request_id=%s",
        type(exc).__name__,
        getattr(request.state, "request_id", "unknown"),
    )
    return error(500, "Unexpected server error", "INTERNAL_ERROR")


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request.state.request_id = str(uuid4())
    started = time.monotonic()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    # Log route templates, never cookies, authorization, bodies, or query strings.
    route = request.scope.get("route")
    logger.info(
        "%s %s %s %.3fs id=%s",
        request.method,
        getattr(route, "path", "unmatched"),
        response.status_code,
        time.monotonic() - started,
        request.state.request_id,
    )
    return response
