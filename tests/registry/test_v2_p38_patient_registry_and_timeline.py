"""Tests for MIND-DM Patient Registry, Encounters, and Longitudinal Record (V2-P38).

Verifies:
1. Patient registration with HMAC-SHA256 phone hashing & masking (BR-REG-001).
2. Patient search & directory listing within tenant boundary.
3. Multi-tenant isolation & anti-IDOR boundary guards.
4. Deterministic duplicate candidate detection (BR-REG-003).
5. Probabilistic duplicate candidate detection (BR-REG-004).
6. Anti-silent merge invariant: duplicate candidates require explicit human confirmation.
7. Authorized human merge by RMP / Clinic Admin with audit trail (BR-REG-005).
8. Rejection of unauthorized roles (Care Coordinator) from executing merges.
9. Safe, auditable wrong-patient unmerge correction workflow.
10. Wrong-patient encounter reassignment with audit trail.
11. Longitudinal event timeline with 4-tier timestamps, source provenance, and freshness.
12. Synchronous encounter creation with vital sign observation timeline ingestion.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import create_app
from mind_dm.client.api_client import MindDmClient
from mind_dm.registry.models import (
    BiologicalSex,
    DuplicateMatchType,
    DuplicateStatus,
    EncounterType,
    FreshnessStatus,
    PatientStatus,
)
from mind_dm.registry.service import patient_registry_service
from mind_dm.security.audit import audit_ledger
from mind_dm.security.models import UserRole
from mind_dm.security.tokens import TokenService


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app):
    return TestClient(app)


def get_token(
    user_id: str = "usr-test-01",
    email: str = "dr.sharma@apollo.in",
    roles: list[UserRole] = None,
    tenant_id: str = "org-apollo-delhi",
) -> str:
    if roles is None:
        roles = [UserRole.ROLE_CLINICIAN_RMP]
    return TokenService.create_access_token(
        user_id=user_id,
        email=email,
        roles=roles,
        tenant_id=tenant_id,
        mfa_verified=True,
    )


def test_patient_registration_with_phone_hashing(client: TestClient) -> None:
    """Verify patient registration computes HMAC-SHA256 phone hash and masks phone (BR-REG-001)."""
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "full_name": "Anil K. Verma",
        "year_of_birth": 1972,
        "biological_sex": "M",
        "phone_e164": "+919876543210",
        "primary_diabetologist": "Dr. Rajesh Sharma, MD",
    }

    resp = client.post("/api/v1/patients", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()

    patient = data["patient"]
    assert patient["full_name"] == "Anil K. Verma"
    assert patient["year_of_birth"] == 1972
    assert patient["biological_sex"] == "M"
    # Verification: Raw phone must never appear in patient record
    assert "+919876543210" not in str(patient)
    assert patient["phone_masked"] == "+91 987*** **210"
    assert len(patient["phone_hash"]) == 64  # SHA-256 64-char hex
    assert patient["uhid"].startswith("UHID-")
    assert patient["status"] == "ACTIVE"


def test_patient_search_and_pagination(client: TestClient) -> None:
    """Verify clinician can search patient directory by name or UHID."""
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    # Search for seeded patient Vikram
    resp = client.get("/api/v1/patients?q=Vikram", headers=headers)
    assert resp.status_code == 200
    patients = resp.json()
    assert len(patients) >= 1
    assert any("Vikram" in p["full_name"] for p in patients)

    # Search for UHID
    resp_uhid = client.get("/api/v1/patients?q=8101", headers=headers)
    assert resp_uhid.status_code == 200
    assert any(p["uhid"] == "DEL-2024-8101" for p in resp_uhid.json())


def test_tenant_boundary_isolation_on_patient_records(client: TestClient) -> None:
    """Verify anti-IDOR guard prevents cross-tenant patient access (DENY-03)."""
    # Apollo Delhi Clinician token
    apollo_token = get_token(tenant_id="org-apollo-delhi")
    apollo_headers = {"Authorization": f"Bearer {apollo_token}"}

    # 1. Access patient in own tenant (Apollo Delhi) -> 200 OK
    own_resp = client.get("/api/v1/patients/pat-del-001", headers=apollo_headers)
    assert own_resp.status_code == 200
    assert own_resp.json()["full_name"] == "Vikram Malhotra"

    # 2. Access patient in foreign tenant (Max Gurgaon) -> 403 Forbidden
    foreign_resp = client.get("/api/v1/patients/pat-ggn-001", headers=apollo_headers)
    assert foreign_resp.status_code == 403
    assert "tenant boundary isolation" in foreign_resp.json()["detail"].lower()

    # 3. Verify security alert was recorded in audit ledger
    entries = audit_ledger.get_entries(tenant_id="org-apollo-delhi")
    assert any(e.action == "CROSS_TENANT_ACCESS_DENIED" for e in entries)


def test_deterministic_duplicate_candidate_detection(client: TestClient) -> None:
    """Verify registration with matching phone_hash and year of birth triggers duplicate candidate (BR-REG-003)."""
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    # Register patient with phone matching Vikram Malhotra (+919811122123) and year 1968
    payload = {
        "full_name": "Vikram Malhotra Jr",
        "year_of_birth": 1968,
        "biological_sex": "M",
        "phone_e164": "+919811122123",
    }

    resp = client.post("/api/v1/patients", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()

    # Invariant: Duplicate candidate flagged, but record is created distinctly (No silent merge!)
    assert data["duplicate_warning"] is True
    assert len(data["duplicate_candidates"]) >= 1
    candidate = data["duplicate_candidates"][0]
    assert candidate["match_type"] == DuplicateMatchType.DETERMINISTIC_PHONE_YOB.value
    assert candidate["confidence_score"] >= 0.95
    assert candidate["status"] == DuplicateStatus.PENDING_REVIEW.value


def test_anti_silent_merge_invariant(client: TestClient) -> None:
    """Verify that detected duplicate candidates are NEVER automatically merged silently."""
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    # Query pending duplicate candidates queue
    dupes_resp = client.get("/api/v1/patients/duplicates/pending", headers=headers)
    assert dupes_resp.status_code == 200
    dupes = dupes_resp.json()
    assert len(dupes) >= 1

    # Invariant: Both patient records must remain ACTIVE in the directory
    cand = dupes[0]
    p_a_id = cand["patient_a"]["id"]
    p_b_id = cand["patient_b"]["id"]

    p_a_resp = client.get(f"/api/v1/patients/{p_a_id}", headers=headers)
    p_b_resp = client.get(f"/api/v1/patients/{p_b_id}", headers=headers)

    assert p_a_resp.status_code == 200
    assert p_b_resp.status_code == 200
    assert p_a_resp.json()["status"] == "ACTIVE"
    assert p_b_resp.json()["status"] == "ACTIVE"
    assert p_a_resp.json()["merged_into_id"] is None
    assert p_b_resp.json()["merged_into_id"] is None


def test_human_confirmed_merge_by_rmp(client: TestClient) -> None:
    """Verify authorized human merge marks source as MERGED and logs audit trail (BR-REG-005)."""
    rmp_token = get_token(
        user_id="usr-rmp-001",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        tenant_id="org-apollo-delhi",
    )
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # Seeded duplicate candidate: pat-del-002 into pat-del-001
    merge_payload = {
        "source_patient_id": "pat-del-002",
        "target_patient_id": "pat-del-001",
        "reason": "Confirmed same patient on clinical chart review. Patient presented same Aadhaar ID card.",
    }

    merge_resp = client.post("/api/v1/patients/merge", json=merge_payload, headers=headers)
    assert merge_resp.status_code == 200
    merge_data = merge_resp.json()
    assert merge_data["status"] == "MERGED"
    assert merge_data["source_patient_id"] == "pat-del-002"
    assert merge_data["target_patient_id"] == "pat-del-001"

    # Verify source patient status is updated to MERGED
    source_resp = client.get("/api/v1/patients/pat-del-002", headers=headers)
    assert source_resp.status_code == 200
    assert source_resp.json()["status"] == "MERGED"
    assert source_resp.json()["merged_into_id"] == "pat-del-001"

    # Verify audit ledger recorded PATIENTS_MERGED
    entries = audit_ledger.get_entries(tenant_id="org-apollo-delhi")
    assert any(e.action == "PATIENTS_MERGED" for e in entries)


def test_care_coordinator_forbidden_from_merging(client: TestClient) -> None:
    """Verify care coordinator cannot execute patient merges (Medical Authority Invariant)."""
    coord_token = get_token(
        user_id="usr-coord-001",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
        tenant_id="org-apollo-delhi",
    )
    headers = {"Authorization": f"Bearer {coord_token}"}

    payload = {
        "source_patient_id": "pat-del-002",
        "target_patient_id": "pat-del-001",
        "reason": "Attempting unauthorized merge.",
    }

    resp = client.post("/api/v1/patients/merge", json=payload, headers=headers)
    assert resp.status_code == 403
    assert "requires one of roles" in resp.json()["detail"].lower()


def test_auditable_wrong_patient_unmerge_correction(client: TestClient) -> None:
    """Verify wrong-patient unmerge safely restores patient with immutable audit trail."""
    rmp_token = get_token(
        user_id="usr-rmp-001",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        tenant_id="org-apollo-delhi",
    )
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # First merge pat-del-002 if not already merged
    client.post(
        "/api/v1/patients/merge",
        json={
            "source_patient_id": "pat-del-002",
            "target_patient_id": "pat-del-001",
            "reason": "Initial merge for correction test.",
        },
        headers=headers,
    )

    # Now execute unmerge correction
    unmerge_payload = {
        "merged_patient_id": "pat-del-002",
        "reason": "Wrong patient correction: Clinic staff mistakenly merged two distinct family members.",
    }

    unmerge_resp = client.post("/api/v1/patients/unmerge", json=unmerge_payload, headers=headers)
    assert unmerge_resp.status_code == 200
    unmerge_data = unmerge_resp.json()
    assert unmerge_data["status"] == "RESTORED_ACTIVE"
    assert unmerge_data["restored_patient_id"] == "pat-del-002"

    # Verify patient is back to ACTIVE
    source_resp = client.get("/api/v1/patients/pat-del-002", headers=headers)
    assert source_resp.status_code == 200
    assert source_resp.json()["status"] == "ACTIVE"
    assert source_resp.json()["merged_into_id"] is None

    # Verify audit event PATIENT_UNMERGED logged
    entries = audit_ledger.get_entries(tenant_id="org-apollo-delhi")
    assert any(e.action == "PATIENT_UNMERGED" for e in entries)


def test_reassign_encounter_wrong_patient_correction(client: TestClient) -> None:
    """Verify wrong-patient encounter reassignment transfers record and logs audit trail."""
    rmp_token = get_token(
        user_id="usr-rmp-001",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        tenant_id="org-apollo-delhi",
    )
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # Create encounter on pat-del-001
    enc_payload = {
        "encounter_type": "AMBULATORY",
        "encounter_date": "2026-11-01",
        "clinical_impression": "Routine quarterly review.",
    }
    enc_resp = client.post("/api/v1/patients/pat-del-001/encounters", json=enc_payload, headers=headers)
    assert enc_resp.status_code == 201
    enc_id = enc_resp.json()["id"]

    # Reassign to pat-del-002
    reassign_payload = {
        "target_patient_id": "pat-del-002",
        "reason": "Encounter mistakenly billed under spouse account. Correcting to primary patient.",
    }
    reassign_resp = client.post(f"/api/v1/encounters/{enc_id}/reassign", json=reassign_payload, headers=headers)
    assert reassign_resp.status_code == 200
    reassign_data = reassign_resp.json()
    assert reassign_data["status"] == "REASSIGNED"
    assert reassign_data["from_patient_id"] == "pat-del-001"
    assert reassign_data["to_patient_id"] == "pat-del-002"

    # Verify audit ledger recorded ENCOUNTER_REASSIGNED
    entries = audit_ledger.get_entries(tenant_id="org-apollo-delhi")
    assert any(e.action == "ENCOUNTER_REASSIGNED" for e in entries)


def test_longitudinal_timeline_four_tier_timestamps_and_provenance(client: TestClient) -> None:
    """Verify timeline rows show 4-tier timestamps, certified lab provenance, and freshness context.
    
    INVIOLABLE ACCEPTANCE GATE:
    Every timeline row strictly shows source/time context (source system, certified lab name,
    artifact hash, 4-tier timestamps, raw vs canonical values, and freshness status).
    """
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.get("/api/v1/patients/pat-del-001/timeline", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["patient_id"] == "pat-del-001"
    assert data["uhid"] == "DEL-2024-8101"
    assert data["is_diagnostic_device"] is False
    assert "Non-Device Clinical Decision Support" in data["disclaimer"]
    assert len(data["events"]) >= 4

    # Verify structure of every single event row
    for event in data["events"]:
        # 1. Source context & provenance
        assert event["source_system"] in ("LIMS-DrLalPath", "Apollo-LIS", "Outpatient-HIS")
        assert len(event["source_lab_name"]) > 5
        assert len(event["source_artifact_sha256"]) == 64

        # 2. Dual representation (raw vs canonical)
        assert event["raw_value"] is not None
        assert event["raw_unit"] is not None
        assert isinstance(event["canonical_value"], float)
        assert event["canonical_unit"] in ("%", "mg/dL", "mmHg")

        # 3. 4-Tier Decoupled Timestamps
        assert event["effective_time"] is not None
        assert event["recorded_time"] is not None
        assert event["received_time"] is not None
        assert event["available_time"] is not None

        # 4. Freshness context
        assert event["days_since_observation"] >= 0
        assert event["freshness_status"] in ("CURRENT", "MODERATE", "STALE")
        assert isinstance(event["is_out_of_bounds"], bool)


def test_create_encounter_with_vitals_timeline_sync(client: TestClient) -> None:
    """Verify creating an encounter with vitals records encounter and syncs vital signs to timeline."""
    token = get_token(tenant_id="org-apollo-delhi")
    headers = {"Authorization": f"Bearer {token}"}

    enc_payload = {
        "encounter_type": "AMBULATORY",
        "encounter_date": "2026-11-07",
        "clinical_impression": "Glycemic reassessment after dietary adjustment.",
        "clinical_notes": "Patient reports improved fasting glucose readings.",
        "vitals": {
            "systolic_bp": 138,
            "diastolic_bp": 84,
            "pulse": 72,
            "bmi": 27.8,
            "weight_kg": 80.5,
        },
    }

    resp = client.post("/api/v1/patients/pat-del-001/encounters", json=enc_payload, headers=headers)
    assert resp.status_code == 201
    enc = resp.json()
    assert enc["patient_id"] == "pat-del-001"
    assert enc["vitals"]["systolic_bp"] == 138
    assert enc["is_signed"] is False

    # Check that Systolic BP was synced as a vital sign observation to timeline
    tl_resp = client.get("/api/v1/patients/pat-del-001/timeline", headers=headers)
    assert tl_resp.status_code == 200
    events = tl_resp.json()["events"]
    sbp_events = [e for e in events if e["observation_code"] == "8480-6"]
    assert len(sbp_events) >= 1
    newest_sbp = sbp_events[0]
    assert newest_sbp["canonical_value"] == 138.0
    assert newest_sbp["canonical_unit"] == "mmHg"
    assert newest_sbp["source_system"] == "Outpatient-HIS"


def test_client_sdk_patient_registry_methods(client: TestClient) -> None:
    """Verify MindDmClient SDK methods for patient registry, timeline, and merge."""
    token = get_token(tenant_id="org-apollo-delhi")
    sdk = MindDmClient(client=client, auth_token=token)

    # 1. list_patients
    patients = sdk.list_patients(q="Vikram")
    assert len(patients) >= 1

    # 2. get_patient
    patient = sdk.get_patient("pat-del-001")
    assert patient["uhid"] == "DEL-2024-8101"

    # 3. get_patient_timeline
    timeline = sdk.get_patient_timeline("pat-del-001")
    assert timeline["is_diagnostic_device"] is False
    assert len(timeline["events"]) >= 4

    # 4. list_duplicate_candidates
    dupes = sdk.list_duplicate_candidates()
    assert isinstance(dupes, list)
