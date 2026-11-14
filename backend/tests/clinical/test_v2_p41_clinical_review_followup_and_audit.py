"""Comprehensive Automated Verification Suite for V2-P41 Clinical Review, Followup & Audit.

Statutory Invariants & Acceptance Gates:
1. Acceptance Gate: Only authorized clinician role can perform clinical disposition (ROLE_CLINICIAN_RMP only; Care Coordinator / Admin denied with 403).
2. No automated treatment action: System captures structured physician orders and dispositions without autonomous actions.
3. Strict separation of model output snapshot and human clinical action.
4. Mandatory clinical rationale (>= 10 chars) for OVERRIDDEN and DISMISSED dispositions.
5. Inviolable Non-Causal Vocabulary Contract enforced on clinician notes and rationale.
6. Multi-tenant boundary isolation and tamper-evident SHA-256 provenance hash chain.
7. Structured clinical consultation export report with statutory RMP signoff statement.
"""

import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.clinical.models import (
    ClinicalReviewDisposition,
    ClinicalReviewStatus,
    FollowupActionItem,
    FollowupInterval,
)
from mind_dm.clinical.service import clinician_dashboard_service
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


@pytest.fixture
def other_tenant_headers() -> dict[str, str]:
    """Token headers for an RMP in a different hospital tenant."""
    token = TokenService.create_access_token(
        user_id="usr-dr-manish-999",
        tenant_id="tenant-max-healthcare-02",
        email="dr.manish@max.in",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
    )
    return {"Authorization": f"Bearer {token}"}


def test_rmp_can_record_clinical_acknowledgment(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify that an authorized RMP can acknowledge a patient review with structured follow-ups."""
    payload = {
        "patient_id": "pat-402",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Patient advised regarding dietary adherence and glycemic control.",
        "followup_interval": "MONTHS_3",
        "followup_actions": [
            "ORDER_REPEAT_HBA1C",
            "MEDICATION_ADHERENCE_COUNSELING",
            "DIETITIAN_NUTRITION_REFERRAL",
        ],
    }

    response = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=rmp_headers)
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["is_diagnostic"] is False
    review = data["review"]
    assert review["patient_id"] == "pat-402"
    assert review["status"] == "COMPLETED"

    # Verify model output and human action are strictly separated
    model_snapshot = review["model_snapshot"]
    assert model_snapshot["clinical_tier"] in ["RED", "AMBER", "GREEN", "ABSTAINED"]
    assert model_snapshot["is_diagnostic"] is False
    assert "statutory_disclaimer" in model_snapshot

    human_action = review["human_action"]
    assert human_action["disposition"] == "ACKNOWLEDGED"
    assert human_action["clinician_id"] == "usr-dr-sharma-402"
    assert "ORDER_REPEAT_HBA1C" in human_action["followup_actions"]
    assert human_action["followup_interval"] == "MONTHS_3"

    # Verify cryptographic audit hash
    assert len(review["provenance_hash"]) == 64
    assert review["audit_id"].startswith("aud-")


def test_rmp_can_record_clinical_deferral_with_recall_window(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify that an RMP can defer clinical disposition awaiting fresh laboratory diagnostics."""
    payload = {
        "patient_id": "pat-105",
        "disposition": "DEFERRED",
        "clinical_impression_notes": "Review deferred pending fresh renal panel and fasting blood sugar.",
        "followup_interval": "WEEKS_2",
        "followup_actions": [
            "ORDER_RENAL_PROFILE",
            "HOME_GLUCOSE_MONITORING_SMBG",
        ],
    }

    response = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=rmp_headers)
    assert response.status_code == 200, response.text
    data = response.json()

    review = data["review"]
    assert review["status"] == "DEFERRED_PENDING_LABS"
    assert review["human_action"]["disposition"] == "DEFERRED"
    assert review["human_action"]["followup_interval"] == "WEEKS_2"


def test_rmp_clinical_dismissal_requires_rationale(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify that dismissing a CDS alert requires a mandatory clinical rationale (>= 10 chars)."""
    # Attempt dismissal without rationale
    invalid_payload = {
        "patient_id": "pat-201",
        "disposition": "DISMISSED",
        "clinical_rationale": "Short",  # < 10 chars
    }
    resp = client.post("/api/v1/clinical/reviews/disposition", json=invalid_payload, headers=rmp_headers)
    assert resp.status_code == 422
    assert "at least 10 characters" in resp.json()["detail"]

    # Valid dismissal with thorough clinical rationale
    valid_payload = {
        "patient_id": "pat-201",
        "disposition": "DISMISSED",
        "clinical_rationale": "Patient is in active remission; glycemic targets relaxed per geriatric protocol.",
        "clinical_impression_notes": "Patient clinically stable with no acute hypoglycemic episodes.",
        "followup_interval": "MONTHS_6",
        "followup_actions": ["LIFESTYLE_EXERCISE_GUIDANCE"],
    }
    resp_ok = client.post("/api/v1/clinical/reviews/disposition", json=valid_payload, headers=rmp_headers)
    assert resp_ok.status_code == 200
    assert resp_ok.json()["review"]["status"] == "DISMISSED"


def test_rmp_clinical_override_requires_rationale(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify that overriding a CDS alert requires a mandatory clinical justification (>= 10 chars)."""
    # Overriding with missing rationale
    invalid_payload = {
        "patient_id": "pat-402",
        "disposition": "OVERRIDDEN",
        "clinical_rationale": "",
    }
    resp = client.post("/api/v1/clinical/reviews/disposition", json=invalid_payload, headers=rmp_headers)
    assert resp.status_code == 422
    assert "at least 10 characters" in resp.json()["detail"]

    # Valid override with expert clinical justification
    valid_payload = {
        "patient_id": "pat-402",
        "disposition": "OVERRIDDEN",
        "clinical_rationale": "Overriding high alert: Patient has documented steroid-induced transient hyperglycemia.",
        "clinical_impression_notes": "Tapering prednisolone over next 14 days; oral agent titration deferred.",
        "followup_interval": "MONTH_1",
        "followup_actions": ["ORDER_REPEAT_HBA1C", "HOME_GLUCOSE_MONITORING_SMBG"],
    }
    resp_ok = client.post("/api/v1/clinical/reviews/disposition", json=valid_payload, headers=rmp_headers)
    assert resp_ok.status_code == 200
    review = resp_ok.json()["review"]
    assert review["status"] == "OVERRIDDEN"
    assert "steroid-induced transient hyperglycemia" in review["human_action"]["clinical_rationale"]


def test_inviolable_non_causal_contract_enforced_on_notes(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify that clinical notes asserting causal etiology are rejected with HTTP 422."""
    causal_payload = {
        "patient_id": "pat-105",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Elevated HbA1c was caused by poor diet and missed metformin doses.",
    }
    resp = client.post("/api/v1/clinical/reviews/disposition", json=causal_payload, headers=rmp_headers)
    assert resp.status_code == 422
    assert "Approved Non-Diagnostic Language Violation" in resp.json()["detail"]


def test_rbac_disposition_restricted_to_rmp_only(
    client: TestClient,
    coordinator_headers: dict[str, str],
    admin_headers: dict[str, str],
) -> None:
    """ACCEPTANCE GATE: Verify that only ROLE_CLINICIAN_RMP can record clinical dispositions."""
    payload = {
        "patient_id": "pat-402",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Care coordinator follow-up call recorded.",
    }

    # Care Coordinator denied
    resp_coord = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=coordinator_headers)
    assert resp_coord.status_code == 403
    assert "Forbidden" in resp_coord.json()["title"]

    # Clinic Admin denied
    resp_admin = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=admin_headers)
    assert resp_admin.status_code == 403
    assert "Forbidden" in resp_admin.json()["title"]


def test_get_and_list_patient_clinical_reviews(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify retrieving a review by ID and listing all reviews for a patient in chronological order."""
    # Create two reviews for patient
    payload1 = {
        "patient_id": "pat-305",
        "disposition": "DEFERRED",
        "clinical_impression_notes": "First evaluation deferred awaiting fresh labs.",
        "followup_interval": "MONTH_1",
    }
    resp1 = client.post("/api/v1/clinical/reviews/disposition", json=payload1, headers=rmp_headers)
    review_id_1 = resp1.json()["review"]["review_id"]

    payload2 = {
        "patient_id": "pat-305",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Second evaluation completed after fresh labs arrived.",
        "followup_interval": "MONTHS_3",
    }
    resp2 = client.post("/api/v1/clinical/reviews/disposition", json=payload2, headers=rmp_headers)
    review_id_2 = resp2.json()["review"]["review_id"]

    # Retrieve specific review by ID
    get_resp = client.get(f"/api/v1/clinical/reviews/{review_id_1}", headers=rmp_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["review"]["review_id"] == review_id_1

    # List all reviews for patient
    list_resp = client.get("/api/v1/patients/pat-305/clinical-reviews", headers=rmp_headers)
    assert list_resp.status_code == 200
    reviews = list_resp.json()
    assert len(reviews) >= 2
    # Verify latest review is first (reverse chronological order)
    assert reviews[0]["review_id"] == review_id_2


def test_export_clinical_review_consultation_report(client: TestClient, rmp_headers: dict[str, str]) -> None:
    """Verify generating the official consultation export report with statutory signoff."""
    # Create a review
    payload = {
        "patient_id": "pat-402",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Routine outpatient follow-up consultation completed.",
        "followup_interval": "MONTHS_3",
        "followup_actions": ["ORDER_REPEAT_HBA1C", "DIABETIC_FOOT_ASSESSMENT"],
    }
    create_resp = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=rmp_headers)
    review_id = create_resp.json()["review"]["review_id"]

    # Export report
    export_resp = client.get(f"/api/v1/clinical/reviews/{review_id}/export", headers=rmp_headers)
    assert export_resp.status_code == 200
    report = export_resp.json()

    assert report["review_id"] == review_id
    assert report["uhid"] == "UHID-DEL-2026-0042"
    assert report["full_name"] == "Rajesh Kumar"
    assert report["is_diagnostic"] is False
    assert "Registered Medical Practitioner" in report["signoff_statement"]
    assert "Medical Device Rules 2017" in report["statutory_disclaimer"]


def test_cross_tenant_isolation_on_clinical_reviews(
    client: TestClient,
    rmp_headers: dict[str, str],
    other_tenant_headers: dict[str, str],
) -> None:
    """Verify that an RMP from another hospital tenant cannot access reviews across tenants."""
    payload = {
        "patient_id": "pat-402",
        "disposition": "ACKNOWLEDGED",
        "clinical_impression_notes": "Tenant-specific clinical notes.",
    }
    create_resp = client.post("/api/v1/clinical/reviews/disposition", json=payload, headers=rmp_headers)
    review_id = create_resp.json()["review"]["review_id"]

    # Cross-tenant read must return 404
    cross_resp = client.get(f"/api/v1/clinical/reviews/{review_id}", headers=other_tenant_headers)
    assert cross_resp.status_code == 404
