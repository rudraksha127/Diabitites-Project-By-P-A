"""MIND-DM Automated Verification Suite: CI/CD, Sovereign Ops & Rollback (V2-P47).

Tests:
1. GitHub Actions CI/CD workflows and multi-environment pipeline schemas.
2. Cloudflare Pages edge configuration & Zoho Catalyst sovereign container specs.
3. Alembic database migrations and zero-downtime expand/contract verification.
4. Prometheus metrics endpoint (/api/v1/system/metrics) and zero-PHI guarantees.
5. Encrypted sovereign backup snapshot creation, restore verification, and RTO/RPO SLAs.
6. End-to-end automated canary rollback drill with zero data loss.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest
import yaml
from fastapi.testclient import TestClient

from mind_dm.api.app import create_app
from mind_dm.security.phi_sanitizer import assert_zero_phi_leak
from scripts.ops.backup_snapshot import create_backup_snapshot
from scripts.ops.restore_snapshot import restore_backup_snapshot
from scripts.ops.rollback_drill import execute_rollback_drill
from scripts.ops.run_migrations import check_pending, run_dry_run


@pytest.fixture
def client() -> TestClient:
    app = create_app()
    return TestClient(app)


def test_github_workflows_syntax_and_jobs():
    """Verify that CI and deployment workflows exist, parse as valid YAML, and contain expected jobs."""
    workflows_dir = Path(".github/workflows")
    assert workflows_dir.is_dir()

    ci_file = workflows_dir / "ci.yml"
    staging_file = workflows_dir / "deploy-staging.yml"
    prod_file = workflows_dir / "deploy-production.yml"

    assert ci_file.exists(), "ci.yml must exist"
    assert staging_file.exists(), "deploy-staging.yml must exist"
    assert prod_file.exists(), "deploy-production.yml must exist"

    # Validate CI YAML
    with open(ci_file, "r", encoding="utf-8") as f:
        ci_yaml = yaml.safe_load(f)
    assert "jobs" in ci_yaml
    expected_ci_jobs = {"lint-and-types", "backend-tests", "frontend-tests", "playwright-e2e", "security-sast-and-phi", "docker-build"}
    assert expected_ci_jobs.issubset(set(ci_yaml["jobs"].keys()))

    # Validate Staging YAML
    with open(staging_file, "r", encoding="utf-8") as f:
        staging_yaml = yaml.safe_load(f)
    assert "deploy-frontend-cloudflare" in staging_yaml["jobs"]
    assert "deploy-backend-zoho-catalyst" in staging_yaml["jobs"]

    # Validate Production YAML
    with open(prod_file, "r", encoding="utf-8") as f:
        prod_yaml = yaml.safe_load(f)
    assert "pre-deploy-backup" in prod_yaml["jobs"]
    assert "canary-verification-and-rollback-guard" in prod_yaml["jobs"]


def test_cloudflare_pages_and_zoho_catalyst_configs():
    """Verify Cloudflare Pages configuration and Zoho Catalyst sovereign container specs."""
    wrangler_file = Path("frontend/wrangler.toml")
    assert wrangler_file.exists()
    wrangler_text = wrangler_file.read_text(encoding="utf-8")
    assert 'name = "mind-dm-frontend"' in wrangler_text
    assert "Content-Security-Policy" in wrangler_text
    assert "Strict-Transport-Security" in wrangler_text

    catalyst_file = Path("catalyst.json")
    assert catalyst_file.exists()
    with open(catalyst_file, "r", encoding="utf-8") as f:
        catalyst_cfg = json.load(f)
    assert catalyst_cfg["region"] == "IN-SOUTH"
    dcs = {dc["location"] for dc in catalyst_cfg["data_centers"]}
    assert "Chennai" in dcs
    assert "Mumbai" in dcs

    dockerfile = Path("backend/Dockerfile")
    assert dockerfile.exists()
    docker_text = dockerfile.read_text(encoding="utf-8")
    assert "USER minddm" in docker_text, "Container must execute as non-root user"
    assert "HEALTHCHECK" in docker_text, "Container must define standard HEALTHCHECK"


def test_alembic_migrations_and_runner():
    """Verify Alembic migration configuration and bidirectional expand/contract scripts."""
    assert Path("backend/alembic.ini").exists()
    assert Path("backend/src/mind_dm/data_platform/migrations/env.py").exists()

    versions_dir = Path("backend/src/mind_dm/data_platform/migrations/versions")
    assert versions_dir.is_dir()
    revs = list(versions_dir.glob("*.py"))
    assert len(revs) >= 2, "Must contain at least 2 canonical migration revisions"

    # Verify dry run and pending checks
    assert check_pending(config_path="backend/alembic.ini"), "Migration head revision check must succeed"
    assert run_dry_run(target="head", config_path="backend/alembic.ini"), "Migration dry-run must pass"


def test_backend_service_root_is_self_contained():
    """Verify that the Render service root contains the canonical API and runtime contract."""
    assert Path("backend/pyproject.toml").exists()
    assert Path("backend/requirements.txt").exists()
    assert Path("backend/src/mind_dm/api/app.py").exists()
    assert not Path("src/mind_dm").exists(), "The canonical API package must live only under backend/"


def test_prometheus_metrics_endpoint(client: TestClient):
    """Verify Prometheus metrics export endpoint adhering to zero-PHI invariant."""
    response = client.get("/api/v1/system/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]

    body = response.text
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
    assert "minddm_active_review_queue_count" in body
    assert "minddm_conformal_coverage_empirical" in body
    assert "minddm_conformal_abstention_rate" in body

    # Zero-PHI assertion
    assert_zero_phi_leak(body)


def test_backup_and_restore_operations():
    """Test sovereign encrypted backup snapshot creation and restore drill satisfying RTO/RPO SLAs."""
    manifest = create_backup_snapshot(
        tenant_id="tenant-apollo-mumbai",
        tag="test-ops-suite",
        output_dir="data/backups",
    )
    assert manifest["backup_id"].startswith("bak-")
    assert manifest["is_encrypted"] is True
    assert manifest["total_records"] >= 1

    report = restore_backup_snapshot(
        backup_id=manifest["backup_id"],
        tenant_id="tenant-apollo-mumbai",
    )
    assert report["integrity_verified"] is True
    assert report["rto_sla_met"] is True
    assert report["rpo_sla_met"] is True
    assert report["status"] == "RESTORE_VERIFIED_SUCCESS"


def test_automated_canary_rollback_drill():
    """Verify end-to-end automated canary rollback drill with zero data loss."""
    drill_result = execute_rollback_drill(
        tenant_id="tenant-apollo-mumbai",
        tag="ci-rollback-verification",
        execute_restore=True,
    )
    assert drill_result["status"] == "PASS"
    assert drill_result["migration_rollback_verified"] is True
    assert drill_result["restore_integrity_verified"] is True
    assert drill_result["rto_sla_met"] is True
    assert drill_result["rpo_sla_met"] is True
    assert drill_result["elapsed_seconds"] < 900.0  # RTO SLA < 15 mins
