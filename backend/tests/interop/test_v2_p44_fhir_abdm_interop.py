"""MIND-DM V2-P44 FHIR R4 & ABDM Interoperability Test Suite.

Statutory Verification Gates:
1. Statutory Non-Certification Acceptance Gate (INV-ABDM-CERT):
   - Never claim official ABDM certification from mapping-only tests.
   - Status asserts is_official_nha_certified = False, conformance_status = MAPPING_AND_CONFORMANCE_READY.
2. NRCeS NDHM Implementation Guide Profile Conformance:
   - Patient, Observation, MedicationStatement, Provenance, Document Bundle conform to NRCeS profiles.
3. 5-Tier Medication Semantic Preservation:
   - is_inferred_ingestion = False extension and RxNorm/SNOMED CT coding verified.
4. 4-Tier Decoupled Timestamps:
   - effectiveDateTime (draw time) decoupled from issued (lab signoff) and recorded (arrival).
5. ABDM Milestones M1 & M2 Sandbox Simulation:
   - ABHA number/address validation & HIP patient discovery with care contexts.
6. Non-Causal Vocabulary Contract (POL-CLIN-004):
   - Payloads and narrative text strictly reject causal claims ("caused", "leads to", "because").
"""

from datetime import datetime, timezone
import json
import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.interop.adapter import abdm_fhir_adapter_service, _CAUSAL_REGEX
from mind_dm.interop.mapping import (
    NRCES_BUNDLE_PROFILE,
    NRCES_MEDICATION_STATEMENT_PROFILE,
    NRCES_OBSERVATION_PROFILE,
    NRCES_PATIENT_PROFILE,
    NRCES_PROVENANCE_PROFILE,
    FhirMappingEngine,
)
from mind_dm.medications.models import (
    DecoupledTimestamps,
    MedicationEventCreate,
    MedicationEventResponse,
    MedicationEventType,
    MedicationEvidenceTier,
)
from mind_dm.medications.service import medication_ledger_service
from mind_dm.registry.models import (
    BiologicalSex,
    EventType,
    FreshnessStatus,
    PatientCreate,
    TimelineEventResponse,
)
from mind_dm.registry.service import patient_registry_service
from mind_dm.security.models import Permission, UserRole, UserSecurityContext
from mind_dm.security.tokens import TokenService


@pytest.fixture
def api_client():
    return TestClient(app)


@pytest.fixture
def clinician_token():
    return TokenService.create_access_token(
        user_id="rmp-user-401",
        email="doctor.sharma@apollo.in",
        tenant_id="TENANT_INTEROP_TEST",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        mfa_verified=True,
    )


@pytest.fixture
def test_patient_id():
    tenant_id = "TENANT_INTEROP_TEST"
    req = PatientCreate(
        full_name="Rajeshwar Prasad",
        year_of_birth=1968,
        biological_sex=BiologicalSex.M,
        phone_e164="+919876543210",
        uhid="UHID-DEL-8801",
        abha_id="rajeshwar.prasad@abdm",
        primary_diabetologist="Dr. Rajiv Malhotra",
    )
    actor = UserSecurityContext(
        user_id="actor_coord_01",
        email="coord@apollo.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_CARE_COORDINATOR],
        permissions={Permission.PATIENT_CREATE, Permission.PATIENT_READ},
    )
    patient, _ = patient_registry_service.register_patient(
        tenant_id=tenant_id,
        payload=req,
        actor=actor,
    )

    # Add a prescription to ensure medication statements exist
    med_event = MedicationEventCreate(
        patient_id=patient.id,
        medication_name="Metformin",
        dose=500.0,
        dose_unit="mg",
        frequency="BID",
        event_type=MedicationEventType.PRESCRIPTION_ORDER,
        effective_time=datetime(2026, 10, 20, 10, 0, 0, tzinfo=timezone.utc),
    )
    medication_ledger_service.record_medication_event(
        tenant_id=tenant_id,
        event_data=med_event,
        operator_user_id="rmp-user-401",
    )

    return patient.id


# -----------------------------------------------------------------------------
# 1. Statutory Acceptance Gate: Non-Certification Assertion
# -----------------------------------------------------------------------------

def test_abdm_status_and_non_certification_gate(api_client, clinician_token):
    """Statutory Acceptance Gate: Verify explicit non-certification status and disclaimer."""
    response = api_client.get(
        "/api/v1/interop/abdm/status",
        headers={"Authorization": f"Bearer {clinician_token}"},
    )
    assert response.status_code == 200
    data = response.json()

    # Gate Invariant: Never claim official ABDM certification from mapping-only tests
    assert data["is_official_nha_certified"] is False
    assert data["conformance_status"] == "MAPPING_AND_CONFORMANCE_READY"
    assert "Zoho Cloud" in data["sovereign_hosting_region"]
    assert "statutory acceptance gate" in data["statutory_gate_notice"].lower()

    # Verify Milestones M1, M2, M3 present
    milestones = data["supported_milestones"]
    assert len(milestones) == 3
    assert any("M1:" in m for m in milestones)
    assert any("M2:" in m for m in milestones)
    assert any("M3:" in m for m in milestones)


# -----------------------------------------------------------------------------
# 2. Patient Demographics FHIR R4 Mapping (NRCeS NDHM Profile)
# -----------------------------------------------------------------------------

def test_export_fhir_patient_mapping(api_client, clinician_token, test_patient_id):
    """Verify Patient resource conforms to NRCeS NDHM Patient Profile."""
    response = api_client.get(
        f"/api/v1/interop/fhir/patient/{test_patient_id}",
        headers={"Authorization": f"Bearer {clinician_token}"},
    )
    assert response.status_code == 200
    patient_fhir = response.json()

    assert patient_fhir["resourceType"] == "Patient"
    assert patient_fhir["id"] == test_patient_id
    assert NRCES_PATIENT_PROFILE in patient_fhir["meta"]["profile"]

    # Verify identifiers (UHID and ABHA)
    identifiers = patient_fhir["identifier"]
    systems = [i["system"] for i in identifiers]
    assert "https://healthid.ndhm.gov.in/uhid" in systems
    assert "https://healthid.ndhm.gov.in" in systems

    # Verify name structure
    assert len(patient_fhir["name"]) >= 1
    assert patient_fhir["name"][0]["text"] == "Rajeshwar Prasad"
    assert patient_fhir["gender"] == "male"
    assert len(patient_fhir["telecom"]) >= 1
    assert "210" in patient_fhir["telecom"][0]["value"]


# -----------------------------------------------------------------------------
# 3. Observation Mapping: LOINC Coding and 4-Tier Timestamp Decoupling
# -----------------------------------------------------------------------------

def test_export_observation_loinc_and_timestamp_decoupling():
    """Verify Observation mapping with LOINC codes, raw values, and decoupled draw/issued times."""
    event = TimelineEventResponse(
        event_id="evt-obs-001",
        patient_id="pat-test-01",
        event_type=EventType.LAB_OBSERVATION,
        observation_code="4548-4",
        observation_name="HbA1c",
        raw_value="8.4 % (Bio-Rad D-10 HPLC, NABL)",
        raw_unit="%",
        canonical_value=8.4,
        canonical_unit="%",
        source_system="LIMS_APOLLO",
        source_lab_name="Apollo Diagnostics NABL Lab",
        source_artifact_sha256="abc123hash",
        effective_time="2026-10-15T08:30:00Z",
        recorded_time="2026-10-15T11:45:00Z",
        received_time="2026-10-15T11:47:12Z",
        available_time="2026-10-15T11:47:15Z",
        days_since_observation=24,
        freshness_status=FreshnessStatus.CURRENT,
    )

    obs = FhirMappingEngine.map_observation_to_fhir(
        event=event,
        patient_id="pat-test-01",
    )

    assert obs.resourceType == "Observation"
    assert obs.meta.profile == [NRCES_OBSERVATION_PROFILE]
    assert obs.status == "final"

    # LOINC code check: HbA1c is 4548-4
    codings = obs.code.coding
    assert any(c.system == "http://loinc.org" and c.code == "4548-4" for c in codings)

    # 4-Tier Timestamp Decoupling check
    assert obs.effectiveDateTime == "2026-10-15T08:30:00Z"  # Draw time
    assert obs.issued == "2026-10-15T11:45:00Z"            # Lab signoff
    assert obs.effectiveDateTime != obs.issued             # Must be decoupled!

    # Extensions: Raw source value preservation and NABL accreditation
    raw_ext = next((e for e in obs.extension if "original-raw-value" in e.url), None)
    assert raw_ext is not None
    assert "Bio-Rad D-10 HPLC" in raw_ext.valueString


# -----------------------------------------------------------------------------
# 4. Medication Statement: 5-Tier Semantics & is_inferred_ingestion = False
# -----------------------------------------------------------------------------

def test_export_medication_statement_5tier_semantics():
    """Verify MedicationStatement preserves 5-tier evidence and is_inferred_ingestion = False."""
    med_event = MedicationEventCreate(
        patient_id="pat-test-01",
        medication_name="Empagliflozin",
        dose=10.0,
        dose_unit="mg",
        frequency="QD",
        event_type=MedicationEventType.PRESCRIPTION_ORDER,
        effective_time=datetime(2026, 10, 20, 10, 0, 0, tzinfo=timezone.utc),
    )
    med_entry = medication_ledger_service.record_medication_event(
        tenant_id="TENANT_INTEROP_TEST",
        event_data=med_event,
        operator_user_id="rmp-user-401",
    )

    stmt = FhirMappingEngine.map_medication_to_fhir(
        med=med_entry,
        patient_id="pat-test-01",
    )

    assert stmt.resourceType == "MedicationStatement"
    assert stmt.meta.profile == [NRCES_MEDICATION_STATEMENT_PROFILE]
    assert stmt.status == "active"

    # Coding check: Empagliflozin mapped to RxNorm / SNOMED CT
    codings = stmt.medicationCodeableConcept.coding
    assert any(c.system == "http://www.nlm.nih.gov/research/umls/rxnorm" for c in codings)

    # Invariant: is_inferred_ingestion must be False in extension
    inferred_ext = next((e for e in stmt.extension if "is-inferred-ingestion" in e.url), None)
    assert inferred_ext is not None
    assert inferred_ext.valueBoolean is False

    # Evidence tier extension
    tier_ext = next((e for e in stmt.extension if "medication-evidence-tier" in e.url), None)
    assert tier_ext is not None
    assert "1_PRESCRIPTION" in tier_ext.valueString


# -----------------------------------------------------------------------------
# 5. Full Document Bundle Assembly and Provenance Resource
# -----------------------------------------------------------------------------

def test_export_patient_fhir_bundle(api_client, clinician_token, test_patient_id):
    """Verify complete longitudinal patient history as an NRCeS Document Bundle with Provenance."""
    response = api_client.get(
        f"/api/v1/interop/fhir/patient/{test_patient_id}/bundle",
        headers={"Authorization": f"Bearer {clinician_token}"},
    )
    assert response.status_code == 200
    bundle = response.json()

    assert bundle["resourceType"] == "Bundle"
    assert bundle["type"] == "document"
    assert NRCES_BUNDLE_PROFILE in bundle["meta"]["profile"]
    assert bundle["total"] >= 2  # Patient + at least 1 Provenance or Medication

    # Verify entry composition
    resource_types = [e["resource"]["resourceType"] for e in bundle["entry"]]
    assert "Patient" in resource_types
    assert "Provenance" in resource_types
    assert "MedicationStatement" in resource_types

    # Find Provenance resource
    provenance_entry = next(e for e in bundle["entry"] if e["resource"]["resourceType"] == "Provenance")
    prov = provenance_entry["resource"]
    assert NRCES_PROVENANCE_PROFILE in prov["meta"]["profile"]
    assert prov["agent"][0]["type"]["coding"][0]["code"] == "author"
    assert len(prov["target"]) >= 2


# -----------------------------------------------------------------------------
# 6. NRCeS Profile Validation Engine: Compliant Resources Pass
# -----------------------------------------------------------------------------

def test_validate_fhir_resource_success(api_client, clinician_token):
    """Verify NRCeS validator passes compliant Patient and MedicationStatement resources."""
    valid_patient = {
        "resourceType": "Patient",
        "id": "pat-001",
        "meta": {"profile": [NRCES_PATIENT_PROFILE]},
        "name": [{"text": "Amitabh Sen"}],
        "gender": "male",
    }

    response = api_client.post(
        "/api/v1/interop/fhir/validate",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json={"resource": valid_patient},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["is_valid"] is True
    assert result["profile_checked"] == NRCES_PATIENT_PROFILE
    assert len(result["issues_detected"]) == 0


# -----------------------------------------------------------------------------
# 7. NRCeS Profile Validation Engine: Rejects Invalid or Non-Conforming Payloads
# -----------------------------------------------------------------------------

def test_validate_fhir_resource_rejects_missing_fields(api_client, clinician_token):
    """Verify validator identifies missing mandatory fields and missing extensions."""
    # Missing resourceType
    bad_res_1 = {"id": "res-no-type"}
    res1 = api_client.post(
        "/api/v1/interop/fhir/validate",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json={"resource": bad_res_1},
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["is_valid"] is False
    assert any("resourceType" in issue for issue in data1["issues_detected"])

    # MedicationStatement missing is-inferred-ingestion extension
    bad_med = {
        "resourceType": "MedicationStatement",
        "id": "med-001",
        "meta": {"profile": [NRCES_MEDICATION_STATEMENT_PROFILE]},
        "medicationCodeableConcept": {"text": "Metformin"},
        "subject": {"reference": "Patient/pat-001"},
        "extension": [
            {
                "url": "http://minddm.in/fhir/StructureDefinition/medication-evidence-tier",
                "valueString": "TIER_1",
            }
        ],
    }
    res2 = api_client.post(
        "/api/v1/interop/fhir/validate",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json={"resource": bad_med},
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["is_valid"] is False
    assert any("is-inferred-ingestion" in issue for issue in data2["issues_detected"])


# -----------------------------------------------------------------------------
# 8. ABDM Milestone 1 (M1): ABHA Verification Sandbox
# -----------------------------------------------------------------------------

def test_verify_abha_id_sandbox(api_client, clinician_token):
    """Verify ABDM Milestone 1 ABHA ID & address format checks and KYC sandbox resolution."""
    # 1. Valid 14-digit ABHA number
    req1 = {"abha_id": "91-1234-5678-9012"}
    res1 = api_client.post(
        "/api/v1/interop/abdm/m1/verify-abha",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json=req1,
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["is_valid_format"] is True
    assert data1["verification_status"] == "ACTIVE_VERIFIED"
    assert data1["kyc_status"] == "AADHAAR_KYC_VERIFIED"
    assert "MOBILE_OTP" in data1["auth_methods"]

    # 2. Valid ABHA Address (username@abdm)
    req2 = {"abha_id": "priya.sharma@abdm"}
    res2 = api_client.post(
        "/api/v1/interop/abdm/m1/verify-abha",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json=req2,
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["is_valid_format"] is True
    assert data2["abha_address"] == "priya.sharma@abdm"

    # 3. Invalid format
    req3 = {"abha_id": "invalid-abha-format"}
    res3 = api_client.post(
        "/api/v1/interop/abdm/m1/verify-abha",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json=req3,
    )
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["is_valid_format"] is False
    assert data3["verification_status"] == "INVALID_FORMAT"


# -----------------------------------------------------------------------------
# 9. ABDM Milestone 2 (M2): HIP Patient Discovery & Care Contexts
# -----------------------------------------------------------------------------

def test_hip_patient_discovery(api_client, clinician_token, test_patient_id):
    """Verify ABDM Milestone 2 HIP patient discovery resolves matching patient & care contexts."""
    req = {
        "patient_phone": "+919876543210",
        "gender": "M",
        "year_of_birth": 1968,
    }
    response = api_client.post(
        "/api/v1/interop/abdm/m2/hip/discover",
        headers={"Authorization": f"Bearer {clinician_token}"},
        json=req,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["matched"] is True
    assert data["display_name"] == "Rajeshwar Prasad"
    assert len(data["care_contexts"]) >= 1
    assert "CC-T2DM" in data["care_contexts"][0]["care_context_reference"]


# -----------------------------------------------------------------------------
# 10. Non-Causal Vocabulary Contract Enforcement (POL-CLIN-004)
# -----------------------------------------------------------------------------

def test_non_causal_vocabulary_contract():
    """Verify that interop mappings and statutory status payloads reject causal assertions."""
    forbidden_sample = "HbA1c elevation was caused by poor glycemic control and led to complications because of non-compliance."
    assert _CAUSAL_REGEX.search(forbidden_sample) is not None

    with pytest.raises(Exception) as exc_info:
        abdm_fhir_adapter_service._assert_non_causal_language("Elevated due to medication omission.")
    assert "ERR-CDS-005" in str(exc_info.value) or "Forbidden causal term" in str(exc_info.value)

    status = abdm_fhir_adapter_service.get_abdm_status()
    assert _CAUSAL_REGEX.search(status.disclaimer) is None
    assert _CAUSAL_REGEX.search(status.statutory_gate_notice) is None
    for ms in status.supported_milestones:
        assert _CAUSAL_REGEX.search(ms) is None
