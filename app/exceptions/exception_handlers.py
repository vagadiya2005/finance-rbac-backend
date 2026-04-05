from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from jose import JWTError
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import IntegrityError, OperationalError

from app.exceptions.error_codes import ErrorCode
from app.exceptions.exceptions import AppException

import logging

logger = logging.getLogger(__name__)


def _error_response(
    request: Request,
    status_code: int,
    error: str,
    code: str,
    details: str | None = None,
) -> JSONResponse:
    """Single factory for all error responses — guarantees uniform shape."""
    return JSONResponse(
        status_code=status_code,
        content={
            "error": error,
            "code": code,
            "details": details,
            "path": str(request.url.path),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    logger.warning(f"{exc.code} | {exc.error} | path={request.url.path}")
    return _error_response(request, exc.status_code, exc.error, exc.code, exc.details)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        f"{' -> '.join(str(l) for l in e['loc'])}: {e['msg']}" for e in exc.errors()
    ]
    return _error_response(
        request,
        422,
        "Validation failed",
        ErrorCode.VALIDATION_ERROR,
        "; ".join(errors),
    )


async def integrity_error_handler(
    request: Request, exc: IntegrityError
) -> JSONResponse:
    logger.error(f"DB IntegrityError: {exc.orig}")
    return _error_response(
        request,
        409,
        "Data conflict",
        ErrorCode.ALREADY_EXISTS,
        "A record with this data already exists",
    )


async def db_operational_error_handler(
    request: Request, exc: OperationalError
) -> JSONResponse:
    logger.critical(f"DB OperationalError: {exc}")
    return _error_response(
        request,
        503,
        "Database unavailable",
        ErrorCode.DATABASE_ERROR,
        "Please try again shortly",
    )


async def jwt_error_handler(request: Request, exc: JWTError) -> JSONResponse:
    return _error_response(request, 401, "Invalid token", ErrorCode.INVALID_TOKEN)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(f"Unhandled: {type(exc).__name__}: {exc}", exc_info=True)
    return _error_response(
        request,
        500,
        "An unexpected error occurred",
        ErrorCode.INTERNAL_ERROR,
        None,
    )


async def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return _error_response(
        request,
        429,
        "Too many requests",
        "RATE_LIMIT_EXCEEDED",
        "Rate limit exceeded. Please slow down and try again later.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Call this once in main.py — single place to manage all handlers."""
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(OperationalError, db_operational_error_handler)
    app.add_exception_handler(JWTError, jwt_error_handler)
    app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
