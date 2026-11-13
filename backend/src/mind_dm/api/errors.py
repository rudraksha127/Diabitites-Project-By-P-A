"""MIND-DM RFC 7807 Problem Details and Error Handling Architecture.

Conforms to RFC 7807 (Problem Details for HTTP APIs) and the frozen MIND-DM
Error Catalogue (docs/api/V2-P11_RFC7807_ERROR_CATALOGUE.md).
Guarantees zero stack trace leaks in production and permanent non-device CDS
statutory watermarking.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from mind_dm.core.logging import logger, request_id_ctx


class InvalidParam(BaseModel):
    """Parameter-level validation error detail."""
    name: str = Field(..., description="Field name or JSON path")
    reason: str = Field(..., description="Human-readable validation failure reason")


class ProblemDetails(BaseModel):
    """RFC 7807 compliant Problem Details error payload."""
    type: str = Field(..., description="URI reference identifying problem type")
    title: str = Field(..., description="Short, human-readable summary of problem type")
    status: int = Field(..., description="HTTP status code")
    detail: str = Field(..., description="Human-readable explanation specific to occurrence")
    instance: Optional[str] = Field(None, description="URI reference identifying specific occurrence")
    error_code: str = Field(..., description="MIND-DM internal error code from catalogue")
    correlation_id: Optional[str] = Field(None, description="Unique trace request ID for auditability")
    invalid_params: Optional[List[InvalidParam]] = Field(None, description="Validation errors if applicable")
    is_diagnostic: bool = Field(False, description="Permanent non-device CDS statutory assertion")


class AppException(Exception):
    """Base application exception mapping directly to RFC 7807."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        title: str,
        detail: str,
        type_uri: Optional[str] = None,
        invalid_params: Optional[List[Dict[str, str]]] = None,
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.error_code = error_code
        self.title = title
        self.detail = detail
        self.type_uri = type_uri or f"urn:mind-dm:error:{error_code.lower()}"
        self.invalid_params = invalid_params


class BadRequestException(AppException):
    """Malformed request or invalid operation parameters (400)."""
    def __init__(self, detail: str = "Bad request", error_code: str = "ERR-REQ-400") -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code,
            title="Bad Request",
            detail=detail,
            type_uri="urn:mind-dm:error:bad-request",
        )


class NotFoundException(AppException):
    """Resource not found (404)."""
    def __init__(self, detail: str = "Requested resource was not found", error_code: str = "ERR-RES-404") -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=error_code,
            title="Resource Not Found",
            detail=detail,
            type_uri="urn:mind-dm:error:not-found",
        )


class ValidationException(AppException):
    """Business rule or payload validation failure (422)."""
    def __init__(
        self,
        detail: str = "The request payload failed clinical or schema validation",
        error_code: str = "ERR-VAL-001",
        invalid_params: Optional[List[Dict[str, str]]] = None,
    ) -> None:
        super().__init__(
            status_code=422,
            error_code=error_code,
            title="Validation Error",
            detail=detail,
            type_uri="urn:mind-dm:error:validation-failed",
            invalid_params=invalid_params,
        )


class UnauthorizedException(AppException):
    """Missing or invalid authentication (401)."""
    def __init__(self, detail: str = "Authentication required or credentials invalid") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="ERR-AUTH-001",
            title="Unauthorized",
            detail=detail,
            type_uri="urn:mind-dm:error:unauthorized",
        )


class ForbiddenException(AppException):
    """User lacks required clinical or administrative role (403)."""
    def __init__(self, detail: str = "Access denied for current user role or tenant") -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ERR-AUTH-003",
            title="Forbidden",
            detail=detail,
            type_uri="urn:mind-dm:error:forbidden",
        )


class DataSufficiencyException(AppException):
    """Insufficient longitudinal encounters to evaluate risk (422 - BR-CDS-003)."""
    def __init__(
        self,
        detail: str = "Insufficient longitudinal data: Minimum 2 outpatient visits required (BR-CDS-003).",
    ) -> None:
        super().__init__(
            status_code=422,
            error_code="ERR-CDS-003",
            title="Data Sufficiency Intercept",
            detail=detail,
            type_uri="urn:mind-dm:error:insufficient-data",
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Register uniform RFC 7807 problem details exception handlers."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        req_id = request_id_ctx.get()
        logger.warning(
            f"AppException: {exc.error_code} - {exc.detail}",
            extra={"error_code": exc.error_code, "status": exc.status_code, "path": request.url.path},
        )
        problem = ProblemDetails(
            type=exc.type_uri,
            title=exc.title,
            status=exc.status_code,
            detail=exc.detail,
            instance=request.url.path,
            error_code=exc.error_code,
            correlation_id=req_id,
            invalid_params=[InvalidParam(**p) for p in exc.invalid_params] if exc.invalid_params else None,
            is_diagnostic=False,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=problem.model_dump(exclude_none=True),
            headers={"Content-Type": "application/problem+json"},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = request_id_ctx.get()
        invalid_params = []
        for err in exc.errors():
            loc = ".".join(str(item) for item in err.get("loc", []))
            msg = err.get("msg", "Invalid parameter")
            invalid_params.append(InvalidParam(name=loc, reason=msg))

        problem = ProblemDetails(
            type="urn:mind-dm:error:validation-failed",
            title="Request Validation Failed",
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The incoming request payload does not conform to the OpenAPI schema specification.",
            instance=request.url.path,
            error_code="ERR-VAL-001",
            correlation_id=req_id,
            invalid_params=invalid_params,
            is_diagnostic=False,
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=problem.model_dump(exclude_none=True),
            headers={"Content-Type": "application/problem+json"},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        req_id = request_id_ctx.get()
        problem = ProblemDetails(
            type=f"urn:mind-dm:error:http-{exc.status_code}",
            title=exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            status=exc.status_code,
            detail=str(exc.detail),
            instance=request.url.path,
            error_code=f"ERR-HTTP-{exc.status_code}",
            correlation_id=req_id,
            is_diagnostic=False,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=problem.model_dump(exclude_none=True),
            headers={"Content-Type": "application/problem+json"},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        req_id = request_id_ctx.get()
        logger.error(
            f"Unhandled internal exception on {request.method} {request.url.path}: {exc}",
            exc_info=True,
            extra={"path": request.url.path},
        )
        problem = ProblemDetails(
            type="urn:mind-dm:error:internal-server-error",
            title="Internal Server Error",
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing the request. Contact support with the correlation ID.",
            instance=request.url.path,
            error_code="ERR-SYS-500",
            correlation_id=req_id,
            is_diagnostic=False,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=problem.model_dump(exclude_none=True),
            headers={"Content-Type": "application/problem+json"},
        )
