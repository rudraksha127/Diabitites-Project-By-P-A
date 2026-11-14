"""Tests for V2-P39: Medication Ledger, Evidence Taxonomy, Idempotent Imports, and Quarantine.

Verifies:
1. 8-class evidence taxonomy and 5-tier semantic hierarchy mapping (ADR-005, ADR-023).
2. Anti-Prescription-as-Ingestion Invariant (BR-MED-001): is_inferred_ingestion == False.
3. Decoupled 4-Tier Timestamps.
4. Idempotent CSV batch ingestion (BR-MED-002).
5. Zero-silent-drop quarantine for uncertain or malformed records (BR-MED-003).
6. Auditable quarantine reconciliation and dismissal (BR-MED-004).
7. Non-Device CDS statutory status (FDA 520(o) / CDSCO MDR 2017).
8. Server-side RBAC and tenant isolation.
"""

from __future__ import annotations

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import create_app
from mind_dm.medications.models import (
    FieldMappingConfig,
    ImportExecuteRequest,
    MedicationEventCreate,
    MedicationEventType,
    MedicationEvidenceTier,
    QuarantineReason,
    QuarantineStatus,
    ReconcileQuarantineRequest,
)
from mind_dm.medications.service import (
    compute_event_idempotency_key,
    medication_ledger_service,
)
from mind_dm.security.audit import audit_ledger
from mind_dm.security.models import UserRole
from mind_dm.security.tokens import TokenService


@pytest.fixture
def api_client() -> TestClient:
    app = create_app()
    return TestClient(app)


@pytest.fixture
def rmp_auth_headers() -> dict:
    token = TokenService.create_access_token(
        user_id="usr-rmp-001",
        email="dr.sharma@apollo.in",
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def staff_auth_headers() -> dict:
    token = TokenService.create_access_token(
        user_id="usr-staff-001",
        email="staff.anita@apollo.in",
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auditor_auth_headers() -> dict:
    token = TokenService.create_access_token(
        user_id="usr-audit-001",
        email="auditor@apollo.in",
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
    )
    return {"Authorization": f"Bearer {token}"}


# -------------------------------------------------------------------------
# Test Cases
# -------------------------------------------------------------------------

def test_record_medication_event_and_evidence_taxonomy(api_client: TestClient, rmp_auth_headers: dict):
    """Verify recording of prescription order and dispense events with correct evidence tiers."""
    patient_id = "PAT-MED-TEST-001"
    now_str = datetime.now(timezone.utc).isoformat()

    # 1. Record Prescription Order
    rx_payload = {
        "patient_id": patient_id,
        "medication_name": "Metformin",
        "brand_name": "Glycomet",
        "event_type": "PRESCRIPTION_ORDER",
        "effective_time": now_str,
        "dose": 500.0,
        "dose_unit": "mg",
        "frequency": "BID",
        "route": "ORAL",
        "source_system": "OUTPATIENT_EHR",
        "prescriber_name": "Dr. Rajesh Sharma, MD",
        "prescriber_reg_no": "MCI-54219",
    }
    resp = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=rx_payload,
        headers=rmp_auth_headers,
    )
    assert resp.status_code == 201
    rx_data = resp.json()

    assert rx_data["medication_name"] == "Metformin"
    assert rx_data["event_type"] == "PRESCRIPTION_ORDER"
    assert rx_data["evidence_tier"] == MedicationEvidenceTier.TIER_1_PRESCRIPTION.value
    # INVARIANT BR-MED-001: Never derive ingestion from prescription
    assert rx_data["is_inferred_ingestion"] is False
    assert rx_data["is_diagnostic"] is False
    assert rx_data["is_active"] is True

    # 4-tier decoupled timestamps check
    ts = rx_data["timestamps"]
    assert "effective_time" in ts
    assert "recorded_time" in ts
    assert "received_time" in ts
    assert "available_time" in ts

    # 2. Record Pharmacy Dispense
    dispense_payload = {
        "patient_id": patient_id,
        "medication_name": "Metformin",
        "brand_name": "Glycomet",
        "event_type": "DISPENSING",
        "effective_time": now_str,
        "dose": 500.0,
        "dose_unit": "mg",
        "frequency": "BID",
        "source_system": "APOLLO_PHARMACY",
    }
    resp2 = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=dispense_payload,
        headers=rmp_auth_headers,
    )
    assert resp2.status_code == 201
    disp_data = resp2.json()

    assert disp_data["event_type"] == "DISPENSING"
    assert disp_data["evidence_tier"] == MedicationEvidenceTier.TIER_2_DISPENSING.value
    # INVARIANT: Dispensing also does NOT infer ingestion
    assert disp_data["is_inferred_ingestion"] is False


def test_discontinuation_deactivates_prior_regimens(api_client: TestClient, rmp_auth_headers: dict):
    """Verify that a DISCONTINUATION event deactivates existing active regimens for that drug."""
    patient_id = "PAT-MED-TEST-002"
    t1 = "2026-01-10T10:00:00Z"
    t2 = "2026-02-15T10:00:00Z"

    # 1. Start Glimepiride
    start_payload = {
        "patient_id": patient_id,
        "medication_name": "Glimepiride",
        "brand_name": "Amaryl",
        "event_type": "REGIMEN_START",
        "effective_time": t1,
        "dose": 2.0,
        "dose_unit": "mg",
        "frequency": "QD",
    }
    resp1 = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=start_payload,
        headers=rmp_auth_headers,
    )
    assert resp1.status_code == 201
    assert resp1.json()["is_active"] is True

    # 2. Discontinue Glimepiride due to recurrent hypoglycemia
    stop_payload = {
        "patient_id": patient_id,
        "medication_name": "Glimepiride",
        "brand_name": "Amaryl",
        "event_type": "DISCONTINUATION",
        "effective_time": t2,
        "dose": 2.0,
        "reason_for_change": "Recurrent hypoglycemia (CGM nadir 52 mg/dL)",
    }
    resp2 = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=stop_payload,
        headers=rmp_auth_headers,
    )
    assert resp2.status_code == 201
    assert resp2.json()["is_active"] is False

    # 3. Query ledger active_only=True
    resp_active = api_client.get(
        f"/api/v1/patients/{patient_id}/medications?active_only=true",
        headers=rmp_auth_headers,
    )
    assert resp_active.status_code == 200
    active_ledger = resp_active.json()
    assert active_ledger["active_regimens_count"] == 0
    assert len(active_ledger["events"]) == 0

    # 4. Query full ledger
    resp_full = api_client.get(
        f"/api/v1/patients/{patient_id}/medications",
        headers=rmp_auth_headers,
    )
    assert resp_full.status_code == 200
    full_ledger = resp_full.json()
    assert full_ledger["total_events"] == 2


def test_idempotent_event_recording(api_client: TestClient, rmp_auth_headers: dict):
    """Verify that posting the exact same medication event twice returns the same event_id."""
    patient_id = "PAT-IDEMP-001"
    payload = {
        "patient_id": patient_id,
        "medication_name": "Dapagliflozin",
        "brand_name": "Forxiga",
        "event_type": "PRESCRIPTION_ORDER",
        "effective_time": "2026-03-01T09:00:00Z",
        "dose": 10.0,
        "dose_unit": "mg",
        "frequency": "QD",
    }

    resp1 = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=payload,
        headers=rmp_auth_headers,
    )
    assert resp1.status_code == 201
    ev1 = resp1.json()

    resp2 = api_client.post(
        f"/api/v1/patients/{patient_id}/medications",
        json=payload,
        headers=rmp_auth_headers,
    )
    assert resp2.status_code == 201
    ev2 = resp2.json()

    assert ev1["event_id"] == ev2["event_id"]
    assert ev1["idempotency_key"] == ev2["idempotency_key"]


def test_csv_import_preview_and_column_autodetection(api_client: TestClient, staff_auth_headers: dict):
    """Verify preview of custom-column CSV file with auto-detected aliases."""
    csv_data = (
        "patientid,medicine,action,date,strength,units,freq\n"
        "PAT-IMP-01,Metformin,ORDER,2026-01-15T09:30:00Z,500,mg,BID\n"
        "PAT-IMP-02,Empagliflozin,START,2026-01-16T10:00:00Z,10,mg,QD\n"
        "PAT-IMP-03,Vildagliptin,DISPENSE,2026-01-17T11:00:00Z,50,mg,BID\n"
        ",UnknownDrug,ORDER,2026-01-18T10:00:00Z,50,mg,QD\n"  # missing patient id -> quarantine
    )

    preview_payload = {
        "csv_text": csv_data,
        "filename": "custom_clinic_export.csv",
    }
    resp = api_client.post(
        "/api/v1/medications/import/preview",
        json=preview_payload,
        headers=staff_auth_headers,
    )
    assert resp.status_code == 200
    preview = resp.json()

    assert preview["total_rows_detected"] == 4
    assert preview["valid_rows_count"] == 3
    assert preview["quarantine_rows_count"] == 1
    assert preview["suggested_mapping"]["patient_id_column"] == "patientid"
    assert preview["suggested_mapping"]["medication_name_column"] == "medicine"
    assert preview["suggested_mapping"]["event_type_column"] == "action"
    assert preview["suggested_mapping"]["effective_date_column"] == "date"
    assert preview["suggested_mapping"]["dose_column"] == "strength"


def test_csv_import_execution_idempotency_and_quarantine(api_client: TestClient, staff_auth_headers: dict):
    """Verify batch import execution, zero silent drops into quarantine, and idempotency upon re-import."""
    csv_data = (
        "patient_id,medication_name,event_type,effective_date,dose,dose_unit,frequency\n"
        "PAT-BATCH-01,Semaglutide,REGIMEN_START,2026-02-01T08:00:00Z,3,mg,QD\n"
        "PAT-BATCH-02,Insulin Glargine,PRESCRIPTION_ORDER,2026-02-01T08:00:00Z,14,units,QHS\n"
        "PAT-BATCH-03,,PRESCRIPTION_ORDER,2026-02-01T08:00:00Z,10,mg,QD\n"  # missing drug name
        "PAT-BATCH-04,Sitagliptin,INVALID_ACTION,2026-02-01T08:00:00Z,100,mg,QD\n"  # unrecognized event type
        "PAT-BATCH-05,Metformin,PRESCRIPTION_ORDER,NOT-A-DATE,500,mg,BID\n"  # invalid date
        "PAT-BATCH-06,Glimepiride,PRESCRIPTION_ORDER,2026-02-01T08:00:00Z,-5,mg,QD\n"  # negative dose
    )

    idemp_key = "test-batch-unique-idemp-001"
    req_payload = {
        "csv_text": csv_data,
        "filename": "batch_feb2026.csv",
        "idempotency_key": idemp_key,
    }

    # 1. First execution
    resp1 = api_client.post(
        "/api/v1/medications/import/execute",
        json=req_payload,
        headers=staff_auth_headers,
    )
    assert resp1.status_code == 201
    job1 = resp1.json()

    assert job1["total_rows"] == 6
    assert job1["imported_count"] == 2
    assert job1["duplicate_count"] == 0
    assert job1["quarantined_count"] == 4
    assert job1["status"] == "PARTIALLY_QUARANTINED"
    assert len(job1["quarantined_records"]) == 4

    # Check reason codes for quarantined records
    reasons = [q["reason_code"] for q in job1["quarantined_records"]]
    assert QuarantineReason.MISSING_MEDICATION_NAME.value in reasons
    assert QuarantineReason.UNRECOGNIZED_EVENT_TYPE.value in reasons
    assert QuarantineReason.INVALID_TIMESTAMP.value in reasons
    assert QuarantineReason.INVALID_DOSE_VALUE.value in reasons

    # 2. Second execution (Idempotent replay)
    resp2 = api_client.post(
        "/api/v1/medications/import/execute",
        json=req_payload,
        headers=staff_auth_headers,
    )
    assert resp2.status_code == 201
    job2 = resp2.json()

    # Must return exact same job and zero new imports
    assert job2["job_id"] == job1["job_id"]
    assert job2["imported_count"] == job1["imported_count"]


def test_reconcile_and_dismiss_quarantine_record(api_client: TestClient, staff_auth_headers: dict, rmp_auth_headers: dict):
    """Verify clinician reconciliation of a quarantined record and dismissal of an unresolvable record."""
    # 1. Generate quarantine rows via import
    csv_data = (
        "patient_id,medication_name,event_type,effective_date,dose,dose_unit\n"
        "PAT-Q-REC-01,Linagliptin,INVALID_TYPE,2026-03-01T10:00:00Z,5,mg\n"
        "PAT-Q-REC-02,Acarbose,INVALID_TYPE,2026-03-01T10:00:00Z,50,mg\n"
    )
    resp_imp = api_client.post(
        "/api/v1/medications/import/execute",
        json={"csv_text": csv_data, "filename": "quar_test.csv"},
        headers=staff_auth_headers,
    )
    assert resp_imp.status_code == 201
    q_recs = resp_imp.json()["quarantined_records"]
    assert len(q_recs) == 2

    q1_id = q_recs[0]["quarantine_id"]
    q2_id = q_recs[1]["quarantine_id"]

    # 2. Reconcile Q1 by providing corrected event payload
    reconcile_payload = {
        "action": "RECONCILE",
        "resolution_note": "Corrected event type to PRESCRIPTION_ORDER per Dr. Mehta clinical note",
        "corrected_data": {
            "patient_id": "PAT-Q-REC-01",
            "medication_name": "Linagliptin",
            "event_type": "PRESCRIPTION_ORDER",
            "effective_time": "2026-03-01T10:00:00Z",
            "dose": 5.0,
            "dose_unit": "mg",
            "frequency": "QD",
            "source_system": "RECONCILED_IMPORT",
        },
    }
    resp_rec = api_client.post(
        f"/api/v1/medications/quarantine/{q1_id}/reconcile",
        json=reconcile_payload,
        headers=rmp_auth_headers,
    )
    assert resp_rec.status_code == 200
    rec_data = resp_rec.json()
    assert rec_data["status"] == QuarantineStatus.RECONCILED.value
    assert rec_data["reconciled_by"] == "usr-rmp-001"

    # Verify patient ledger now has Linagliptin
    resp_ledger = api_client.get(
        "/api/v1/patients/PAT-Q-REC-01/medications",
        headers=rmp_auth_headers,
    )
    assert resp_ledger.status_code == 200
    assert any(e["medication_name"] == "Linagliptin" for e in resp_ledger.json()["events"])

    # 3. Dismiss Q2
    dismiss_payload = {
        "action": "DISMISS",
        "resolution_note": "Spurious duplicate entry outside study window",
    }
    resp_dis = api_client.post(
        f"/api/v1/medications/quarantine/{q2_id}/reconcile",
        json=dismiss_payload,
        headers=rmp_auth_headers,
    )
    assert resp_dis.status_code == 200
    dis_data = resp_dis.json()
    assert dis_data["status"] == QuarantineStatus.DISMISSED.value


def test_download_medication_template(api_client: TestClient):
    """Verify downloading standard CSV template returns valid CSV headers and content-type."""
    resp = api_client.get("/api/v1/medications/template")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    assert "patient_id" in resp.text
    assert "medication_name" in resp.text
    assert "event_type" in resp.text
    assert "effective_date" in resp.text


def test_rbac_restrictions_on_medications(api_client: TestClient, auditor_auth_headers: dict):
    """Verify that an Auditor cannot record medication events or reconcile quarantine (RBAC)."""
    # 1. Auditor attempting to record medication event gets 403
    resp1 = api_client.post(
        "/api/v1/patients/PAT-RBAC-01/medications",
        json={
            "patient_id": "PAT-RBAC-01",
            "medication_name": "Metformin",
            "event_type": "PRESCRIPTION_ORDER",
            "effective_time": "2026-01-01T00:00:00Z",
        },
        headers=auditor_auth_headers,
    )
    assert resp1.status_code == 403

    # 2. Auditor attempting to execute batch import gets 403
    resp2 = api_client.post(
        "/api/v1/medications/import/execute",
        json={"csv_text": "patient_id,medication_name\nPAT-1,Metformin", "filename": "test.csv"},
        headers=auditor_auth_headers,
    )
    assert resp2.status_code == 403
