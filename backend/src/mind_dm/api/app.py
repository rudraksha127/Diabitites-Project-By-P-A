"""MIND-DM FastAPI Application Factory.

Initializes the modular monolith API server, attaching correlation tracing,
security headers, RFC 7807 problem details exception handlers, and the
system routing layer.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from mind_dm.api.errors import register_exception_handlers
from mind_dm.api.middleware import (
    RateLimitingMiddleware,
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
)
from mind_dm.api.routes import (
    admin,
    auth,
    clinical,
    datasets,
    inference,
    interop,
    medications,
    patients,
    portal,
    security_ops,
    system,
)
from mind_dm.core.config import settings
from mind_dm.core.logging import logger, setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown lifespan management."""
    setup_logging(level=settings.LOG_LEVEL)
    logger.info(
        f"MIND-DM API initializing in {settings.ENVIRONMENT.value} mode "
        f"[Version: {settings.APP_VERSION}, Sovereign Topology: {settings.CLOUD_REGION}]"
    )
    yield
    logger.info("MIND-DM API shutdown complete.")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app = FastAPI(
        title="MIND-DM Clinical Decision Support API",
        version=settings.APP_VERSION,
        description=(
            "Enterprise Longitudinal Diabetes Clinical Intelligence and Decision Support Platform. "
            "Non-Device CDS certified under US FDA 520(o) and CDSCO Medical Device Rules 2017."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # 1. Attach Request Context & Traceability Middleware
    app.add_middleware(RequestContextMiddleware)

    # 2. Attach GZip Response Compression Middleware (70%+ bandwidth reduction for clinical datasets)
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # 3. Attach Defensive Security & Statutory CDS Headers Middleware
    app.add_middleware(SecurityHeadersMiddleware)

    # 3. Attach Sliding-Window Rate Limiting Middleware
    app.add_middleware(RateLimitingMiddleware)

    # 3. Attach CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=["*"],
        expose_headers=[
            "X-Request-ID",
            "X-Response-Time-ms",
            "X-CDS-Statutory-Disclaimer",
            "X-CDS-Diagnostic-Device",
            "X-Hosting-Region",
        ],
    )

    # 4. Register Uniform RFC 7807 Error Handlers
    register_exception_handlers(app)

    # 5. Register Domain & System Routers
    app.include_router(system.router)
    app.include_router(auth.router)
    app.include_router(patients.router)
    app.include_router(medications.router)
    app.include_router(clinical.router)
    app.include_router(datasets.router)
    app.include_router(inference.router)
    app.include_router(interop.router)
    app.include_router(portal.router)
    app.include_router(admin.router)
    app.include_router(security_ops.router)

    # Root landing endpoint
    @app.get("/", tags=["Root"])
    def root() -> JSONResponse:
        return JSONResponse(
            status_code=200,
            content={
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "status": "online",
                "docs": "/docs",
                "health": "/health",
                "is_diagnostic": False,
                "statutory_disclaimer": settings.NON_DEVICE_CDS_DISCLAIMER,
            },
        )

    return app


# Application singleton instance for ASGI servers (uvicorn)
app = create_app()
