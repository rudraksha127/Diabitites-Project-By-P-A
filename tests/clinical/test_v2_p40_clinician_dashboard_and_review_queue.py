"""Comprehensive Automated Verification Suite for V2-P40 Clinician Dashboard & Review Queue.

Statutory Invariants & Acceptance Gates:
1. No unvalidated predictions presented as clinical facts (is_diagnostic: false).
2. Controls respect role access (RMP vs Care Coordinator).
3. Approved Non-Diagnostic Language contract (zero causal claims: 'caused', 'due to', etc.).
4. Minimum data sufficiency & freshness bounds (BR-CDS-003):
   - Single-visit patients abstain with ABSTAINED_SPARSE_DATA.
   - Lab records > 540 days abstain with ABSTAINED_STALE_DATA.
   - Zero-encounter patients handled gracefully with NO_DATA.
5. Meaningful loading, empty, and error states.
"""

import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.api.errors import ValidationException
from mind_dm.clinical.models import (
    CdsAcknowledgeRequest,
    CdsEvaluateRequest,
    ClinicalTier,
    DataFreshnessCategory,
    ReviewQueuePriority,
    SufficiencyStatus,
)
from mind_dm.clinical.service import _CAUSAL_REGEX, clinician_dashboard_service
from mind_dm.security.authorization import TokenService
from mind_dm.security.models import UserRole


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def rmp_headers() -> dict[str, str]:
    """Token headers for an authenticated Registered Medical Practitioner (RMP)."""
    token = TokenService.create_access_token(
        user_id="usr-dr-sharma-402",
        tenant_id="tenant-apollo-01",
        email="dr.sharma@apollo.in",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def coordinator_headers() -> dict[str, str]:
    """Token headers for a Care Coordinator."""
    token = TokenService.create_access_token(
        user_id="usr-coord-neha-101",
        tenant_id="tenant-apollo-01",
        email="neha.coord@apollo.in",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers() -> dict[str, str]:
    """Token headers for a Clinic Administrator."""
    token = TokenService.create_access_token(
        user_id="usr-admin-raj-001",
        tenant_id="tenant-apollo-01",
        email="raj.admin@apollo.in",
        roles=[UserRole.ROLE_CLINIC_ADMIN],
    )
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# Test 1: Prioritized Review Queue Sorting & Triage
# ---------------------------------------------------------------------------

def test_review_queue_triage_sorting_and_summary(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify queue items are prioritized: High Priority -> Coordination -> Routine -> Deficit -> Unevaluated."""
    resp = client.get("/api/v1/dashboard/queue", headers=rmp_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["tenant_id"] == "tenant-apollo-01"
    assert data["is_diagnostic"] is False
    assert "US FDA 520(o)" in data["regulatory_classification"]
    assert "statutory_disclaimer" in data

    items = data["items"]
    assert len(items) >= 5

    # Check triage priority order
    priorities = [i["priority"] for i in items]
    assert priorities[0] == ReviewQueuePriority.HIGH_PRIORITY_REVIEW.value
    assert priorities[1] == ReviewQueuePriority.ELEVATED_CARE_COORDINATION.value
    assert priorities[2] == ReviewQueuePriority.ROUTINE_MONITORING.value
    assert ReviewQueuePriority.DATA_SUFFICIENCY_DEFICIT.value in priorities
    assert ReviewQueuePriority.UNEVALUATED_NEW_PATIENT.value in priorities

    # Check Summary counts
    summary = data["summary"]
    assert summary["total_in_queue"] >= 5
    assert summary["high_priority_count"] >= 1
    assert summary["elevated_coordination_count"] >= 1
    assert summary["routine_monitoring_count"] >= 1
    assert summary["data_deficit_count"] >= 1


# ---------------------------------------------------------------------------
# Test 2: Inviolable Non-Causal Approved Language Contract
# ---------------------------------------------------------------------------

def test_approved_non_causal_language_invariants(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify all queue reasons and pre-visit explanations use approved correlational framing without causal claims."""
    resp = client.get("/api/v1/dashboard/queue", headers=rmp_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]

    # Invariant: Every reason must pass _CAUSAL_REGEX check
    for item in items:
        reason = item["approved_clinical_reason"]
        pathway = item["recommended_pathway"]
        assert not _CAUSAL_REGEX.search(reason), f"Forbidden causal claim in reason: '{reason}'"
        assert not _CAUSAL_REGEX.search(pathway), f"Forbidden causal claim in pathway: '{pathway}'"

    # Verify that injecting a causal claim is intercepted and rejected
    with pytest.raises(ValidationException) as exc_info:
        clinician_dashboard_service._assert_non_causal_language(
            "Elevated HbA1c caused acute renal deterioration."
        )
    assert "Approved Non-Diagnostic Language Violation" in str(exc_info.value.detail)

    with pytest.raises(ValidationException) as exc_info:
        clinician_dashboard_service._assert_non_causal_language(
            "Medication refill gap led to glycemic failure."
        )
    assert "prohibited" in str(exc_info.value.detail)


# ---------------------------------------------------------------------------
# Test 3: Data Sufficiency & Algorithmic Abstention (BR-CDS-003)
# ---------------------------------------------------------------------------

def test_data_sufficiency_and_abstention_gates(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify BR-CDS-003: Stale labs (> 540 days) or sparse history abstain with explicit justification."""
    resp = client.get("/api/v1/dashboard/queue?priority=DATA_SUFFICIENCY_DEFICIT", headers=rmp_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1

    stale_item = items[0]
    assert stale_item["priority"] == ReviewQueuePriority.DATA_SUFFICIENCY_DEFICIT.value
    assert stale_item["clinical_tier"] == ClinicalTier.ABSTAINED.value
    assert stale_item["calibrated_risk_score"] is None  # Suppressed!
    assert stale_item["freshness_category"] == DataFreshnessCategory.CRITICAL_STALE.value
    assert stale_item["freshness_days"] > 540.0
    assert "CDS Abstained" in stale_item["approved_clinical_reason"]
    assert "stale data" in stale_item["approved_clinical_reason"].lower()


# ---------------------------------------------------------------------------
# Test 4: Fresh Intake / Zero Data State
# ---------------------------------------------------------------------------

def test_fresh_intake_zero_data_state(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify newly registered patients with zero previous labs render meaningful empty state without raw predictions."""
    resp = client.get("/api/v1/dashboard/queue?priority=UNEVALUATED_NEW_PATIENT", headers=rmp_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1

    new_patient = items[0]
    assert new_patient["priority"] == ReviewQueuePriority.UNEVALUATED_NEW_PATIENT.value
    assert new_patient["clinical_tier"] == ClinicalTier.NO_DATA.value
    assert new_patient["calibrated_risk_score"] is None
    assert new_patient["last_hba1c"] is None
    assert new_patient["last_egfr"] is None
    assert new_patient["data_sufficiency_status"] == SufficiencyStatus.NO_DATA.value
    assert "Fresh intake" in new_patient["approved_clinical_reason"]


# ---------------------------------------------------------------------------
# Test 5: Role-Based Access Boundaries
# ---------------------------------------------------------------------------

def test_role_based_access_boundaries(
    client: TestClient,
    rmp_headers: dict[str, str],
    coordinator_headers: dict[str, str],
    admin_headers: dict[str, str],
) -> None:
    """Verify queue is visible to clinical staff, while CDS evaluation & override are strictly restricted to RMP."""
    # 1. Queue is accessible to RMP, Coordinator, and Admin
    assert client.get("/api/v1/dashboard/queue", headers=rmp_headers).status_code == 200
    assert client.get("/api/v1/dashboard/queue", headers=coordinator_headers).status_code == 200
    assert client.get("/api/v1/dashboard/queue", headers=admin_headers).status_code == 200

    # 2. Queue is DENIED to unauthenticated requests
    assert client.get("/api/v1/dashboard/queue").status_code == 401

    # 3. Pre-Visit Summary is accessible to RMP and Coordinator
    assert client.get("/api/v1/patients/pat-402/pre-visit-summary", headers=rmp_headers).status_code == 200
    assert client.get("/api/v1/patients/pat-402/pre-visit-summary", headers=coordinator_headers).status_code == 200

    # 4. Formal CDS Evaluation is RMP ONLY (403 for Coordinator and Admin)
    eval_payload = {"patient_id": "pat-402"}
    resp_rmp_eval = client.post("/api/v1/cds/evaluate", json=eval_payload, headers=rmp_headers)
    assert resp_rmp_eval.status_code == 200

    resp_coord_eval = client.post("/api/v1/cds/evaluate", json=eval_payload, headers=coordinator_headers)
    assert resp_coord_eval.status_code == 403

    resp_admin_eval = client.post("/api/v1/cds/evaluate", json=eval_payload, headers=admin_headers)
    assert resp_admin_eval.status_code == 403

    # 5. CDS Warning Acknowledgment is RMP ONLY
    ack_payload = {"disposition": "ACKNOWLEDGED"}
    resp_coord_ack = client.post("/api/v1/cds/warnings/warn-1/ack", json=ack_payload, headers=coordinator_headers)
    assert resp_coord_ack.status_code == 403


# ---------------------------------------------------------------------------
# Test 6: 30-Second Pre-Visit Summary Assembly
# ---------------------------------------------------------------------------

def test_pre_visit_summary_assembly(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify 30-second summary aggregates demographics, trajectory glance, CDS disposition, and 5-tier medications."""
    resp = client.get("/api/v1/patients/pat-402/pre-visit-summary", headers=rmp_headers)
    assert resp.status_code == 200
    summary = resp.json()

    assert summary["patient_id"] == "pat-402"
    assert summary["uhid"] == "UHID-DEL-2026-0042"
    assert summary["full_name"] == "Rajesh Kumar"
    assert summary["is_diagnostic"] is False

    # Trajectory Glance
    glance = summary["trajectory_glance"]
    assert glance["latest_hba1c"] == 8.4
    assert glance["latest_egfr"] == 64.0
    assert glance["latest_bp"] is not None
    assert glance["adherence_pdc_180d"] is not None

    # CDS Disposition
    cds = summary["cds_disposition"]
    assert cds["clinical_tier"] in [ClinicalTier.RED.value, ClinicalTier.AMBER.value, ClinicalTier.GREEN.value]
    assert cds["is_sufficient"] is True
    assert "90% Empirical Coverage" in cds["coverage_guarantee"]
    assert len(cds["approved_reasons"]) >= 1
    assert len(cds["actionable_checklist"]) >= 1

    # Active Regimens (5-tier evidence badges)
    active_meds = summary["active_regimens"]
    assert len(active_meds) >= 1
    for med in active_meds:
        assert "evidence_tier" in med
        assert "is_inferred_ingestion" in med
        assert med["is_inferred_ingestion"] is False  # Anti-prescription-as-ingestion invariant

    # Recent Labs with Decoupled Timestamps and Provenance
    recent_labs = summary["recent_labs"]
    assert len(recent_labs) >= 1
    for lab in recent_labs:
        assert "canonical_value" in lab
        assert "effective_time" in lab
        assert "recorded_time" in lab
        assert "lab_facility_name" in lab


# ---------------------------------------------------------------------------
# Test 7: CDS Warning Override with Mandatory Rationale
# ---------------------------------------------------------------------------

def test_cds_warning_override_requires_clinical_rationale(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify clinical override requires at least 5 characters of physician justification."""
    # Attempt override without rationale
    resp_empty_override = client.post(
        "/api/v1/cds/warnings/eval-test-01/ack",
        json={"disposition": "OVERRIDDEN", "clinical_rationale": "  "},
        headers=rmp_headers,
    )
    assert resp_empty_override.status_code == 422
    assert "at least 5 characters" in resp_empty_override.json()["detail"]

    # Valid override with clinical rationale
    resp_valid_override = client.post(
        "/api/v1/cds/warnings/eval-test-01/ack",
        json={
            "disposition": "OVERRIDDEN",
            "clinical_rationale": "Patient initiated GLP-1RA therapy last week at private clinic; awaiting next lab cycle.",
        },
        headers=rmp_headers,
    )
    assert resp_valid_override.status_code == 200
    data = resp_valid_override.json()
    assert data["status"] == "OVERRIDDEN"
    assert "audit_id" in data


# ---------------------------------------------------------------------------
# Test 8: Queue Filtering and Search
# ---------------------------------------------------------------------------

def test_queue_filtering_and_search(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify filtering by search term, priority, and freshness."""
    # Search by Name
    resp_search = client.get("/api/v1/dashboard/queue?search=Priya", headers=rmp_headers)
    assert resp_search.status_code == 200
    items = resp_search.json()["items"]
    assert len(items) == 1
    assert "Priya" in items[0]["full_name"]

    # Filter by Priority
    resp_prio = client.get("/api/v1/dashboard/queue?priority=HIGH_PRIORITY_REVIEW", headers=rmp_headers)
    assert resp_prio.status_code == 200
    items_prio = resp_prio.json()["items"]
    assert all(i["priority"] == ReviewQueuePriority.HIGH_PRIORITY_REVIEW.value for i in items_prio)

    # Filter by Freshness
    resp_fresh = client.get("/api/v1/dashboard/queue?freshness=CRITICAL_STALE", headers=rmp_headers)
    assert resp_fresh.status_code == 200
    items_fresh = resp_fresh.json()["items"]
    assert all(i["freshness_category"] == DataFreshnessCategory.CRITICAL_STALE.value for i in items_fresh)
