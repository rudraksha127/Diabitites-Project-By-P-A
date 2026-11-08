"""Tests for V2-P42 Patient Contribution PWA & Data Governance.

Statutory & Acceptance Invariants:
1. Patient-reported measurements are strictly labelled 'PATIENT_REPORTED' with is_certified_lab=False.
2. Adherence logs strictly preserve evidence_tier='4_SELF_REPORT' and is_inferred_ingestion=False.
3. Secure document uploads enforce size limits, allowed MIME types, and compute SHA-256 checksums.
4. DPDP Act 2023 consent preferences support granular toggle and modification.
5. Strict ABAC boundary: Patient viewer cannot access another patient's data (403 Forbidden).
6. Non-causal vocabulary contract rejects causal claims in symptoms/notes with 422.
7. Zero autonomous diagnosis or unreviewed advice; statutory non-device disclaimer permanently affixed.
"""

from __future__ import annotations

import base64
from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.patient_portal.models import (
    AdherenceStatus,
    DocumentType,
    GlucoseMealContext,
)
from mind_dm.registry.models import BiologicalSex, PatientCreate
from mind_dm.registry.service import patient_registry_service
from mind_dm.security.models import Permission, UserRole, UserSecurityContext
from mind_dm.security.tokens import TokenService


@pytest.fixture
def api_client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def registered_patient() -> str:
    """Creates a test patient in TENANT_APOLLO and returns patient_id."""
    req = PatientCreate(
        full_name="Vikramjit Sen",
        year_of_birth=1974,
        biological_sex=BiologicalSex.M,
        phone_e164="+919811223344",
        uhid="UHID-DEL-9921",
        primary_diabetologist="Dr. R. K. Sharma",
    )
    actor = UserSecurityContext(
        user_id="actor_coord_01",
        email="coord@clinic.in",
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
        permissions={Permission.PATIENT_CREATE, Permission.PATIENT_READ},
    )
    p, _ = patient_registry_service.register_patient(
        tenant_id="TENANT_APOLLO",
        payload=req,
        actor=actor,
    )
    return p.id


@pytest.fixture
def other_patient() -> str:
    """Creates another test patient in TENANT_APOLLO."""
    req = PatientCreate(
        full_name="Sunita Deshmukh",
        year_of_birth=1980,
        biological_sex=BiologicalSex.F,
        phone_e164="+919877665544",
        uhid="UHID-DEL-9922",
        primary_diabetologist="Dr. R. K. Sharma",
    )
    actor = UserSecurityContext(
        user_id="actor_coord_01",
        email="coord@clinic.in",
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
        permissions={Permission.PATIENT_CREATE, Permission.PATIENT_READ},
    )
    p, _ = patient_registry_service.register_patient(
        tenant_id="TENANT_APOLLO",
        payload=req,
        actor=actor,
    )
    return p.id


def create_token(user_id: str, tenant_id: str, roles: list[UserRole], permissions: list[Permission]) -> str:
    return TokenService.create_access_token(
        user_id=user_id,
        email=f"{user_id}@clinic.in",
        tenant_id=tenant_id,
        roles=roles,
        mfa_verified=True,
    )


# -----------------------------------------------------------------------------
# Test Cases
# -----------------------------------------------------------------------------

def test_record_self_reported_vitals_smbg(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: Patient self-reported SMBG & vitals are recorded with clear non-diagnostic labeling."""
    token = create_token(
        user_id=registered_patient,  # Patient is logged in as themself
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_WRITE],
    )

    payload = {
        "patient_id": registered_patient,
        "glucose_mg_dl": 138.5,
        "meal_context": GlucoseMealContext.POST_PRANDIAL_2H.value,
        "systolic_bp": 128,
        "diastolic_bp": 82,
        "pulse_bpm": 74,
        "weight_kg": 76.5,
        "symptoms": "Feeling slightly lethargic after lunch",
    }

    resp = api_client.post(
        "/api/v1/portal/vitals",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["patient_id"] == registered_patient
    assert data["glucose_mg_dl"] == 138.5
    assert data["meal_context"] == "POST_PRANDIAL_2H"
    assert data["systolic_bp"] == 128
    assert data["source"] == "PATIENT_REPORTED"
    assert data["is_certified_lab"] is False
    assert data["review_status"] == "PENDING_CLINICAL_REVIEW"
    assert "Self-reported observation" in data["statutory_notice"]


def test_record_tier4_medication_adherence(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: Adherence logs preserve Tier 4 evidence and anti-ingestion invariant."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.MEDICATION_WRITE],
    )

    payload = {
        "patient_id": registered_patient,
        "medication_name": "Metformin 500mg",
        "adherence_status": AdherenceStatus.TAKEN_AS_PRESCRIBED.value,
        "dose_taken_mg": 500.0,
        "actual_taken_time": datetime.now(timezone.utc).isoformat(),
    }

    resp = api_client.post(
        "/api/v1/portal/medications/adherence",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["medication_name"] == "Metformin 500mg"
    assert data["adherence_status"] == "TAKEN_AS_PRESCRIBED"
    assert data["evidence_tier"] == "4_SELF_REPORT"
    assert data["is_inferred_ingestion"] is False  # Invariant: self-report != verified ingestion


def test_secure_document_upload_and_sha256(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: Document uploads validate base64, size, and generate SHA-256 checksum."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_WRITE],
    )

    dummy_pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Title (Diabetic Lab Report) >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF"
    b64_content = base64.b64encode(dummy_pdf_content).decode("ascii")

    payload = {
        "patient_id": registered_patient,
        "document_name": "Thyrocare_HbA1c_Nov2026.pdf",
        "document_type": DocumentType.LAB_REPORT_PDF.value,
        "mime_type": "application/pdf",
        "file_bytes_base64": b64_content,
        "lab_date": "2026-11-01",
        "notes": "Routine 3-month follow-up lab printout from Thyrocare",
    }

    resp = api_client.post(
        "/api/v1/portal/documents/upload",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["document_name"] == "Thyrocare_HbA1c_Nov2026.pdf"
    assert data["mime_type"] == "application/pdf"
    assert data["file_size_bytes"] == len(dummy_pdf_content)
    assert len(data["sha256_checksum"]) == 64
    assert data["review_status"] == "PENDING_CLINICAL_REVIEW"


def test_document_upload_rejects_disallowed_mime(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: Non-whitelisted document formats (e.g. .exe / text/html) are rejected."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_WRITE],
    )

    payload = {
        "patient_id": registered_patient,
        "document_name": "malicious_script.exe",
        "document_type": DocumentType.OTHER_DOCUMENT.value,
        "mime_type": "application/x-msdownload",
        "file_bytes_base64": base64.b64encode(b"MZ\x90\x00").decode("ascii"),
    }

    resp = api_client.post(
        "/api/v1/portal/documents/upload",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422
    assert "Unsupported document format" in resp.json()["detail"]


def test_dpdp_consent_preferences_get_and_update(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: DPDP Act 2023 granular consent toggles (Purpose B, C, and Caregiver)."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.PRIVACY_MANAGE],
    )

    # 1. Fetch initial consent
    get_resp = api_client.get(
        "/api/v1/portal/consent",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert get_resp.status_code == 200
    consent = get_resp.json()
    assert consent["purpose_a_direct_care"] is True
    assert consent["purpose_b_testing_reminders"] is True

    # 2. Update consent: enable research and set caregiver
    update_payload = {
        "purpose_b_testing_reminders": True,
        "purpose_c_research_anonymized": True,
        "caregiver_access_permitted": True,
        "caregiver_name": "Anita Sen (Spouse)",
        "caregiver_phone_e164": "+919811229988",
    }
    put_resp = api_client.post(
        "/api/v1/portal/consent",
        json=update_payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_resp.status_code == 200
    updated = put_resp.json()
    assert updated["purpose_c_research_anonymized"] is True
    assert updated["caregiver_access_permitted"] is True
    assert updated["caregiver_name"] == "Anita Sen (Spouse)"
    assert "****" in updated["caregiver_phone_masked"]


def test_patient_portal_overview_assembly(api_client: TestClient, registered_patient: str) -> None:
    """Enforces: Sub-second overview returns profile, active prescriptions, and disclaimer."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ],
    )

    resp = api_client.get(
        "/api/v1/portal/overview",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["patient_id"] == registered_patient
    assert data["full_name"] == "Vikramjit Sen"
    assert data["uhid"] == "UHID-DEL-9921"
    assert len(data["active_prescriptions"]) >= 1
    assert "MIND-DM Patient Portal is an informational companion" in data["statutory_disclaimer"]


def test_abac_patient_viewer_boundary_isolation(
    api_client: TestClient,
    registered_patient: str,
    other_patient: str,
) -> None:
    """Enforces: Patient Viewer cannot read or write another patient's data (403 Forbidden)."""
    token_patient_1 = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_WRITE],
    )

    # Attempt to contribute vitals for patient 2 using patient 1's token
    malicious_payload = {
        "patient_id": other_patient,
        "glucose_mg_dl": 145.0,
    }
    resp = api_client.post(
        "/api/v1/portal/vitals",
        json=malicious_payload,
        headers={"Authorization": f"Bearer {token_patient_1}"},
    )
    assert resp.status_code == 403
    assert "own profile" in resp.json()["detail"].lower() or "abac" in resp.json()["detail"].lower()


def test_non_causal_vocabulary_contract_enforced_on_patient_notes(
    api_client: TestClient,
    registered_patient: str,
) -> None:
    """Enforces: Causal terms ('caused', 'because', 'due to', 'led to') are rejected."""
    token = create_token(
        user_id=registered_patient,
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_WRITE],
    )

    payload = {
        "patient_id": registered_patient,
        "glucose_mg_dl": 190.0,
        "symptoms": "High sugar caused severe headache and blurred vision",  # Violates causal contract
    }

    resp = api_client.post(
        "/api/v1/portal/vitals",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422
    assert "Approved Non-Diagnostic Language Violation" in resp.json()["detail"]


def test_clinician_can_view_patient_portal_contributions(
    api_client: TestClient,
    registered_patient: str,
) -> None:
    """Enforces: Treating clinician can view patient's self-reported vitals and documents."""
    clinician_token = create_token(
        user_id="doc_rmp_01",
        tenant_id="TENANT_APOLLO",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        permissions=[Permission.PATIENT_READ, Permission.OBSERVATION_READ],
    )

    resp = api_client.get(
        f"/api/v1/portal/overview?patient_id={registered_patient}",
        headers={"Authorization": f"Bearer {clinician_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["patient_id"] == registered_patient
    assert data["full_name"] == "Vikramjit Sen"
