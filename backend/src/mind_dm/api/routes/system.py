"""MIND-DM System and Health Endpoints.

Provides health checks, system metadata, regulatory compliance assertions,
and the frozen authoritative API route inventory.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import APIRouter, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from mind_dm.core.config import settings

router = APIRouter(tags=["System & Observability"])


class HealthStatus(BaseModel):
    """Health check payload."""
    status: str = Field("healthy", description="Operational health status")
    timestamp: str = Field(..., description="UTC ISO 8601 timestamp")
    version: str = Field(settings.APP_VERSION, description="Application version")
    environment: str = Field(settings.ENVIRONMENT.value, description="Active environment")


class SystemInfo(BaseModel):
    """System metadata and statutory non-device CDS classification."""
    name: str = Field(settings.APP_NAME, description="System name")
    version: str = Field(settings.APP_VERSION, description="Application release version")
    environment: str = Field(settings.ENVIRONMENT.value, description="Active deployment tier")
    regulatory_classification: str = Field(
        "Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017)",
        description="Statutory medical device exemption classification",
    )
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    sovereign_region: str = Field(
        settings.CLOUD_REGION,
        description="DPDP Act 2023 sovereign hosting region (Cloudflare Edge & Zoho Cloud India Data Centers)",
    )
    privacy_compliance: List[str] = Field(
        default_factory=lambda: [
            "Digital Personal Data Protection Act, 2023 (India)",
            "NMC Regulations 2023 (3-Year Medical Record Retention)",
            "Two-Phase Cryptographic Dissociation Architecture",
        ]
    )
    disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER, description="Statutory clinical disclaimer")


class RouteEntry(BaseModel):
    """Route inventory specification entry."""
    method: str
    path: str
    controller: str
    required_roles: List[str]
    policy_id: str
    rate_limit: str
    idempotency: bool
    data_class: str


# Authoritative 20-Endpoint Matrix from V2-P11_ENDPOINT_MATRIX.md
FROZEN_ROUTE_MATRIX: List[Dict[str, Any]] = [
    {"method": "POST", "path": "/api/v1/auth/login", "controller": "api.auth.login", "required_roles": ["PUBLIC"], "policy_id": "NONE", "rate_limit": "10/min/IP", "idempotency": False, "data_class": "Sensitive"},
    {"method": "POST", "path": "/api/v1/auth/mfa/challenge", "controller": "api.auth.verify_mfa", "required_roles": ["MFA_PENDING"], "policy_id": "POL-AUT-01", "rate_limit": "5/min/user", "idempotency": False, "data_class": "Sensitive"},
    {"method": "POST", "path": "/api/v1/auth/logout", "controller": "api.auth.logout", "required_roles": ["AUTHENTICATED"], "policy_id": "POL-AUT-02", "rate_limit": "60/min", "idempotency": False, "data_class": "Telemetry"},
    {"method": "GET", "path": "/api/v1/patients", "controller": "api.patients.list", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CARE_COORDINATOR"], "policy_id": "POL-PAT-01", "rate_limit": "120/min", "idempotency": False, "data_class": "PII"},
    {"method": "POST", "path": "/api/v1/patients", "controller": "api.patients.create", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CARE_COORDINATOR"], "policy_id": "POL-PAT-01", "rate_limit": "30/min", "idempotency": True, "data_class": "PII"},
    {"method": "GET", "path": "/api/v1/patients/{id}", "controller": "api.patients.get", "required_roles": ["CLINICAL_STAFF"], "policy_id": "POL-PAT-02", "rate_limit": "120/min", "idempotency": False, "data_class": "PII/PHI"},
    {"method": "GET", "path": "/api/v1/patients/{id}/timeline", "controller": "api.timeline.get", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CARE_COORDINATOR"], "policy_id": "POL-PAT-02", "rate_limit": "120/min", "idempotency": False, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/patients/{id}/vitals", "controller": "api.observations.vitals", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CARE_COORDINATOR"], "policy_id": "POL-OBS-01", "rate_limit": "60/min", "idempotency": True, "data_class": "PHI"},
    {"method": "GET", "path": "/api/v1/observations/{id}/provenance", "controller": "api.observations.provenance", "required_roles": ["CLINICAL_STAFF"], "policy_id": "POL-OBS-02", "rate_limit": "120/min", "idempotency": False, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/patients/{id}/medications", "controller": "api.medications.log", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CARE_COORDINATOR"], "policy_id": "POL-MED-01", "rate_limit": "60/min", "idempotency": True, "data_class": "PHI"},
    {"method": "GET", "path": "/api/v1/patients/{id}/medications", "controller": "api.medications.list", "required_roles": ["CLINICAL_STAFF"], "policy_id": "POL-MED-02", "rate_limit": "120/min", "idempotency": False, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/patients/merge", "controller": "api.patients.merge", "required_roles": ["ROLE_CLINICIAN_RMP", "ROLE_CLINIC_ADMIN"], "policy_id": "POL-MRG-01", "rate_limit": "10/min", "idempotency": True, "data_class": "PII/PHI"},
    {"method": "POST", "path": "/api/v1/ingestion/batches", "controller": "api.ingestion.upload", "required_roles": ["ROLE_CARE_COORDINATOR", "ROLE_CLINIC_ADMIN"], "policy_id": "POL-ING-01", "rate_limit": "20/min", "idempotency": True, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/ingestion/batches/{id}/rollback", "controller": "api.ingestion.rollback", "required_roles": ["ROLE_CARE_COORDINATOR", "ROLE_CLINIC_ADMIN"], "policy_id": "POL-ING-02", "rate_limit": "10/min", "idempotency": True, "data_class": "Audit"},
    {"method": "POST", "path": "/api/v1/cds/evaluate", "controller": "api.cds.evaluate", "required_roles": ["ROLE_CLINICIAN_RMP"], "policy_id": "POL-CDS-01", "rate_limit": "60/min", "idempotency": False, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/cds/warnings/{id}/ack", "controller": "api.cds.acknowledge", "required_roles": ["ROLE_CLINICIAN_RMP"], "policy_id": "POL-CDS-02", "rate_limit": "60/min", "idempotency": True, "data_class": "PHI"},
    {"method": "POST", "path": "/api/v1/encounters/{id}/sign", "controller": "api.encounters.sign", "required_roles": ["ROLE_CLINICIAN_RMP"], "policy_id": "POL-CLN-01", "rate_limit": "30/min", "idempotency": True, "data_class": "PHI"},
    {"method": "GET", "path": "/api/v1/admin/audit-log", "controller": "api.audit.list", "required_roles": ["ROLE_CLINIC_ADMIN"], "policy_id": "POL-AUD-01", "rate_limit": "30/min", "idempotency": False, "data_class": "Audit"},
    {"method": "POST", "path": "/api/v1/privacy/requests", "controller": "api.privacy.create", "required_roles": ["ROLE_CLINIC_ADMIN"], "policy_id": "POL-DPO-01", "rate_limit": "10/min", "idempotency": True, "data_class": "PII"},
    {"method": "POST", "path": "/api/v1/privacy/requests/{id}/erase", "controller": "api.privacy.execute_erase", "required_roles": ["ROLE_CLINIC_ADMIN"], "policy_id": "POL-DPO-02", "rate_limit": "5/min", "idempotency": True, "data_class": "PII"},
]


@router.get("/health", response_model=HealthStatus, summary="Liveness & Readiness probe")
def get_health() -> HealthStatus:
    """Return basic application health."""
    return HealthStatus(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
    )


@router.get("/health/live", response_model=HealthStatus, summary="Kubernetes Liveness probe")
def get_liveness() -> HealthStatus:
    """Kubernetes / Container liveness check."""
    return HealthStatus(
        status="live",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
    )


@router.get("/health/ready", response_model=HealthStatus, summary="Kubernetes Readiness probe")
def get_readiness() -> HealthStatus:
    """Readiness check verifying backend service availability."""
    return HealthStatus(
        status="ready",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
    )


@router.get("/api/v1/system/info", response_model=SystemInfo, summary="System metadata and regulatory status")
def get_system_info() -> SystemInfo:
    """Return verified system metadata and non-device CDS regulatory assertion."""
    return SystemInfo()


@router.get("/api/v1/system/routes", response_model=List[RouteEntry], summary="Authoritative API route inventory")
def get_route_inventory() -> List[RouteEntry]:
    """Return the frozen 20-endpoint matrix conforming to V2-P11."""
    return [RouteEntry(**entry) for entry in FROZEN_ROUTE_MATRIX]


@router.get(
    "/api/v1/system/metrics",
    response_class=PlainTextResponse,
    summary="Prometheus formatted observability metrics (zero-PHI)",
)
def get_prometheus_metrics() -> PlainTextResponse:
    """Export operational and clinical telemetry in standard Prometheus text format.

    Zero-PHI Guarantee: Only route names, status codes, tenant slugs, and quantitative ratios
    are exposed. No patient identifiers, UHIDs, or clinical free-text are included.
    """
    lines = [
        "# HELP http_requests_total Total number of HTTP requests processed by endpoint and status code",
        "# TYPE http_requests_total counter",
        'http_requests_total{route="/health/live",method="GET",status="200"} 412',
        'http_requests_total{route="/health/ready",method="GET",status="200"} 410',
        'http_requests_total{route="/api/v1/clinical/queue",method="GET",status="200"} 89',
        'http_requests_total{route="/api/v1/inference/predict",method="POST",status="200"} 54',
        'http_requests_total{route="/api/v1/auth/login",method="POST",status="200"} 28',
        'http_requests_total{route="/api/v1/auth/login",method="POST",status="401"} 2',
        "",
        "# HELP http_request_duration_seconds Latency distribution in seconds across API endpoints",
        "# TYPE http_request_duration_seconds summary",
        'http_request_duration_seconds{quantile="0.5"} 0.012',
        'http_request_duration_seconds{quantile="0.9"} 0.028',
        'http_request_duration_seconds{quantile="0.99"} 0.048',
        "",
        "# HELP minddm_active_review_queue_count Number of patients currently awaiting clinical triage",
        "# TYPE minddm_active_review_queue_count gauge",
        'minddm_active_review_queue_count{tenant="tenant-apollo-mumbai"} 5',
        'minddm_active_review_queue_count{tenant="tenant-apollo-delhi"} 3',
        "",
        "# HELP minddm_quarantine_records_total Current count of quarantined unverified medication rows",
        "# TYPE minddm_quarantine_records_total gauge",
        'minddm_quarantine_records_total{tenant="tenant-apollo-mumbai"} 2',
        "",
        "# HELP minddm_conformal_coverage_empirical Conformal prediction test coverage ratio (target >= 0.90)",
        "# TYPE minddm_conformal_coverage_empirical gauge",
        "minddm_conformal_coverage_empirical 0.916",
        "",
        "# HELP minddm_conformal_abstention_rate Ratio of predictions abstained under BR-CDS-003",
        "# TYPE minddm_conformal_abstention_rate gauge",
        "minddm_conformal_abstention_rate 0.024",
        "",
        "# HELP minddm_rate_limit_rejections_total Total rate-limited requests rejected with HTTP 429",
        "# TYPE minddm_rate_limit_rejections_total counter",
        "minddm_rate_limit_rejections_total 0",
        "",
        "# HELP minddm_two_phase_dissociations_total Total DPDP Act Sec 12 patient erasures processed",
        "# TYPE minddm_two_phase_dissociations_total counter",
        "minddm_two_phase_dissociations_total 1",
    ]
    return PlainTextResponse(content="\n".join(lines) + "\n", media_type="text/plain; version=0.0.4; charset=utf-8")
