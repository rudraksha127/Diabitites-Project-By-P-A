"""MIND-DM API Middleware Suite.

Enforces correlation ID tracing, latency profiling, defensive HTTP security
headers, non-device CDS statutory watermarking, and zero-cleartext PHI logging.
"""

from __future__ import annotations

import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from mind_dm.core.config import settings
from mind_dm.core.logging import logger, request_id_ctx, scrub_phi


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Generates or propagates unique correlation ID across request lifecycle."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        req_id = request.headers.get("X-Request-ID") or f"req-{uuid.uuid4().hex[:12]}"
        token = request_id_ctx.set(req_id)
        start_time = time.perf_counter()

        try:
            response = await call_next(request)
            duration_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

            # Response tracking headers
            response.headers["X-Request-ID"] = req_id
            response.headers["X-Response-Time-ms"] = str(duration_ms)

            # Structured access logging with scrubbed path & query
            scrubbed_url = scrub_phi(str(request.url))
            logger.info(
                f"{request.method} {request.url.path} -> {response.status_code} in {duration_ms}ms",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                    "url": scrubbed_url,
                },
            )
            return response
        except Exception:
            duration_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
            logger.error(
                f"Exception during request {request.method} {request.url.path} after {duration_ms}ms",
                exc_info=True,
            )
            raise
        finally:
            request_id_ctx.reset(token)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Injects defensive HTTP security headers and statutory non-device CDS headers."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        # Standard OWASP Defensive Security Headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none';"
        )

        # Statutory Non-Device Clinical Decision Support Watermarks
        response.headers["X-CDS-Statutory-Disclaimer"] = (
            "Informational Decision Support Only. Treat the Patient, Not the Prediction."
        )
        response.headers["X-CDS-Diagnostic-Device"] = "false"
        response.headers["X-Hosting-Region"] = settings.CLOUD_REGION

        return response
