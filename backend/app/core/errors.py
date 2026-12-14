"""Centralized error handling."""
from __future__ import annotations

import uuid
from typing import Any, Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: Optional[Any] = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details
        self.correlation_id = str(uuid.uuid4())
        super().__init__(message)


class NotFoundError(AppError):
    def __init__(self, entity: str, entity_id: str):
        super().__init__(
            code=f"{entity.upper()}_NOT_FOUND",
            message=f"{entity} with id '{entity_id}' not found.",
            status_code=404,
        )


class ConflictError(AppError):
    def __init__(self, code: str, message: str):
        super().__init__(code=code, message=message, status_code=409)


class ValidationError(AppError):
    def __init__(self, message: str, details: Any = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            status_code=422,
            details=details,
        )


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentication required."):
        super().__init__(code="UNAUTHORIZED", message=message, status_code=401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Access denied."):
        super().__init__(code="FORBIDDEN", message=message, status_code=403)


class ServiceUnavailableError(AppError):
    def __init__(self, service: str):
        super().__init__(
            code=f"{service.upper()}_UNAVAILABLE",
            message=f"{service} is currently unavailable.",
            status_code=503,
        )


class TransactionConflictError(ConflictError):
    def __init__(self, message: str = "Transaction conflict. Please retry."):
        super().__init__(code="TRANSACTION_CONFLICT", message=message)


class StaleVersionError(ConflictError):
    def __init__(self, entity: str):
        super().__init__(
            code="STALE_VERSION",
            message=f"{entity} has been modified. Please refresh and try again.",
        )


class AssignmentAlreadyClaimedError(ConflictError):
    def __init__(self):
        super().__init__(
            code="ASSIGNMENT_ALREADY_CLAIMED",
            message="This assignment is no longer available.",
        )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "correlation_id": exc.correlation_id,
            }
        },
    )


async def generic_error_handler(request: Request, exc: Exception) -> JSONResponse:
    import traceback
    correlation_id = str(uuid.uuid4())
    from app.core.logging import logger
    logger.error(f"Unhandled error [{correlation_id}]: {exc}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred.",
                "correlation_id": correlation_id,
            }
        },
    )
