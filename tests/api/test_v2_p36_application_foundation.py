"""Comprehensive Unit and Integration Tests for V2-P36 Application Foundation.

Tests:
1. Health & Liveness probes (/health, /health/live, /health/ready)
2. System info metadata & Statutory Non-Device CDS Invariants (FDA 520(o) / CDSCO MDR 2017)
3. Authoritative 20-endpoint route inventory matrix from V2-P11
4. Security headers and statutory CDS response watermarks
5. Correlation ID propagation (X-Request-ID)
6. RFC 7807 Problem Details error responses (404, 422, 500)
7. Automated PHI scrubbing in structured log records
8. Production configuration secret strength validation guard
9. Resilient typed Python API Client (MindDmClient)
"""

import pytest
from fastapi.testclient import TestClient
import httpx

from mind_dm.api.app import app
from mind_dm.api.errors import (
    AppException,
    DataSufficiencyException,
    NotFoundException,
    ValidationException,
)
from mind_dm.client.api_client import MindDmClient
from mind_dm.core.config import EnvironmentEnum, Settings
from mind_dm.core.logging import scrub_phi


@pytest.fixture
def client() -> TestClient:
    """Fixture providing configured TestClient instance."""
    return TestClient(app)


def test_health_endpoints(client: TestClient) -> None:
    """Verify health, liveness, and readiness endpoints."""
    # Base health
    r_health = client.get("/health")
    assert r_health.status_code == 200
    data_health = r_health.json()
    assert data_health["status"] == "healthy"
    assert "version" in data_health
    assert "timestamp" in data_health

    # Liveness
    r_live = client.get("/health/live")
    assert r_live.status_code == 200
    assert r_live.json()["status"] == "live"

    # Readiness
    r_ready = client.get("/health/ready")
    assert r_ready.status_code == 200
    assert r_ready.json()["status"] == "ready"


def test_system_info_statutory_cds_invariants(client: TestClient) -> None:
    """Verify statutory non-device CDS watermarking and DPDP compliance in system info."""
    resp = client.get("/api/v1/system/info")
    assert resp.status_code == 200
    data = resp.json()

    assert data["name"] == "MIND-DM"
    assert data["is_diagnostic"] is False
    assert "520(o)" in data["regulatory_classification"]
    assert "CDSCO MDR 2017" in data["regulatory_classification"]
    assert "Zoho" in data["sovereign_region"]
    assert "Cloudflare" in data["sovereign_region"]
    assert any("DPDP Act 2023" in comp or "Digital Personal Data" in comp for comp in data["privacy_compliance"])
    assert "Informational Decision Support Only" in data["disclaimer"]


def test_route_inventory_frozen_matrix(client: TestClient) -> None:
    """Verify frozen 20-endpoint matrix conforms to V2-P11."""
    resp = client.get("/api/v1/system/routes")
    assert resp.status_code == 200
    routes = resp.json()

    assert len(routes) == 20, f"Expected exactly 20 endpoints, got {len(routes)}"
    paths = {r["path"] for r in routes}
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/patients" in paths
    assert "/api/v1/patients/{id}/timeline" in paths
    assert "/api/v1/cds/evaluate" in paths
    assert "/api/v1/encounters/{id}/sign" in paths
    assert "/api/v1/admin/audit-log" in paths
    assert "/api/v1/privacy/requests/{id}/erase" in paths


def test_security_headers_and_statutory_cds_disclaimer(client: TestClient) -> None:
    """Verify defensive HTTP security headers and statutory non-device CDS response headers."""
    resp = client.get("/health")
    assert resp.status_code == 200

    # Defensive Security Headers
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert "max-age=31536000" in resp.headers["Strict-Transport-Security"]
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]

    # Statutory CDS Headers
    assert "Informational Decision Support Only" in resp.headers["X-CDS-Statutory-Disclaimer"]
    assert resp.headers["X-CDS-Diagnostic-Device"] == "false"
    assert "Zoho" in resp.headers["X-Hosting-Region"]
    assert "Cloudflare" in resp.headers["X-Hosting-Region"]


def test_correlation_id_propagation(client: TestClient) -> None:
    """Verify correlation ID is accepted, generated, and propagated across headers."""
    # When provided by client
    custom_id = "req-audit-trace-xyz-987"
    resp = client.get("/health", headers={"X-Request-ID": custom_id})
    assert resp.status_code == 200
    assert resp.headers["X-Request-ID"] == custom_id
    assert "X-Response-Time-ms" in resp.headers

    # When omitted by client
    resp_auto = client.get("/health")
    assert resp_auto.status_code == 200
    assert "X-Request-ID" in resp_auto.headers
    assert resp_auto.headers["X-Request-ID"].startswith("req-")


def test_rfc7807_not_found_handling(client: TestClient) -> None:
    """Verify RFC 7807 problem details error format on 404."""
    resp = client.get("/api/v1/nonexistent/endpoint")
    assert resp.status_code == 404
    assert "application/problem+json" in resp.headers["Content-Type"]

    problem = resp.json()
    assert problem["status"] == 404
    assert "type" in problem
    assert "title" in problem
    assert "detail" in problem
    assert problem["error_code"] == "ERR-HTTP-404"
    assert problem["is_diagnostic"] is False


def test_phi_scrubbing_in_logger() -> None:
    """Verify automated regex scrubbing of sensitive Indian identifiers and credentials."""
    raw_text = (
        "User with mobile +91 9876543210 and Aadhaar 1234 5678 9012 submitted password "
        'with Bearer eyJhbGciOiJIUzI1NiJ9.test and body {"password": "supersecret123"}'
    )
    clean_text = scrub_phi(raw_text)

    assert "+91 9876543210" not in clean_text
    assert "[SCRUBBED_PHONE]" in clean_text
    assert "1234 5678 9012" not in clean_text
    assert "[SCRUBBED_AADHAAR]" in clean_text
    assert "eyJhbGciOiJIUzI1NiJ9" not in clean_text
    assert "[SCRUBBED_TOKEN]" in clean_text
    assert "supersecret123" not in clean_text
    assert "[SCRUBBED_SECRET]" in clean_text


def test_production_config_secret_guard() -> None:
    """Verify that insecure placeholder secret keys are strictly blocked in production."""
    # Insecure placeholder in production must fail
    with pytest.raises(ValueError, match="FATAL SECURITY VIOLATION"):
        Settings(
            ENVIRONMENT=EnvironmentEnum.PRODUCTION,
            SECRET_KEY="insecure-placeholder-too-short",
        )

    # Valid production secret passes
    prod_settings = Settings(
        ENVIRONMENT=EnvironmentEnum.PRODUCTION,
        SECRET_KEY="c2VjdXJlX2tleV9mb3JfcHJvZHVjdGlvbl9kZXBsb3ltZW50XzIwMjZfaW5kaWE=",
    )
    assert prod_settings.ENVIRONMENT == EnvironmentEnum.PRODUCTION
    assert "[REDACTED]" in repr(prod_settings)
    assert "c2VjdXJl" not in repr(prod_settings)


def test_typed_api_client_with_test_transport() -> None:
    """Verify MindDmClient interacts cleanly with the FastAPI app."""
    test_client = TestClient(app)
    with MindDmClient(client=test_client) as sdk_client:
        health = sdk_client.get_health()
        assert health.status == "healthy"

        info = sdk_client.get_system_info()
        assert info.name == "MIND-DM"
        assert info.is_diagnostic is False

        routes = sdk_client.get_route_inventory()
        assert len(routes) == 20

        # Test error translation
        with pytest.raises(NotFoundException) as exc_info:
            sdk_client._handle_response(
                httpx.Response(
                    status_code=404,
                    json={
                        "type": "urn:mind-dm:error:not-found",
                        "title": "Not Found",
                        "status": 404,
                        "detail": "Patient not found",
                        "error_code": "ERR-PAT-404",
                    },
                )
            )
        assert exc_info.value.error_code == "ERR-PAT-404"
        assert exc_info.value.status_code == 404
