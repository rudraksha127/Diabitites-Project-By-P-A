"""Unit and Contract Tests for MIND-DM Canonical Patient Event Schemas (Prompt 09).

Tests validation rules, timestamp precision, missingness states, medication
event semantics, referential integrity, and sensitive identifier rejection.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import pytest
from pydantic import ValidationError

from tests.paths import REPO_ROOT

from mind_dm.data_engineering.canonical_schemas import (
    AdherenceEvidenceEvent,
    CGMObservationRecord,
    ClinicalObservationRecord,
    DataQualityRecord,
    DataQualityStatus,
    DeviceSensorRecord,
    DiagnosisRecord,
    EncounterRecord,
    EncounterType,
    EventSource,
    EventType,
    GlucoseUnit,
    MedicationAdministrationEvent,
    MedicationDispensingEvent,
    MissingnessTypology,
    OutcomeRecord,
    PatientRecord,
    PrescriptionEvent,
    ProvenanceRecord,
    ProvenanceType,
    RefillEvent,
    RegimenChangeEvent,
    RegimenChangeType,
    TimestampPrecision,
    ValidationStatus,
)


class TestPatientRecordValidation:
    """Tests for canonical patient entity and pseudonymity guards."""

    def test_valid_patient_record(self) -> None:
        patient = PatientRecord(
            patient_key="MIND-PAT-1001",
            source_dataset_id="SHANGHAI_T1DM",
            source_participant_reference="T1D_P01",
            population_type="TYPE_1_DIABETES",
            diabetes_type="T1D",
            demographic_attributes={"gender": "FEMALE", "age": 34.2, "race": "ASIAN"},
            cohort_membership="TRACK_A_DEVELOPMENT",
            record_status="ACTIVE",
            provenance_reference="PROV-01HQ789",
        )
        assert patient.patient_key == "MIND-PAT-1001"
        assert patient.diabetes_type == "T1D"
        assert patient.demographic_attributes["gender"] == "FEMALE"

    def test_sensitive_phi_identifier_rejection(self) -> None:
        """Verify that raw MRN or SSN in patient_key is strictly rejected."""
        with pytest.raises(ValidationError):
            PatientRecord(
                patient_key="MIND-PAT-MRN-987654",  # Forbidden substring 'mrn'
                source_dataset_id="UCI_130_US_HOSPITALS",
                source_participant_reference="P01",
                population_type="INPATIENT_DIABETES",
                cohort_membership="TRACK_B_DEVELOPMENT",
                provenance_reference="PROV-01HQ789",
            )

    def test_forbidden_extra_attributes(self) -> None:
        """Verify that extra unregistered fields are rejected (extra='forbid')."""
        with pytest.raises(ValidationError):
            PatientRecord(
                patient_key="MIND-PAT-2001",
                source_dataset_id="SHANGHAI_T2DM",
                source_participant_reference="T2D_P01",
                population_type="TYPE_2_DIABETES",
                cohort_membership="TRACK_A_DEVELOPMENT",
                provenance_reference="PROV-01HQ789",
                unregistered_field="illegal_value",
            )


class TestCGMObservationValidation:
    """Tests for Track A high-frequency CGM telemetry contracts."""

    def test_valid_cgm_observation(self) -> None:
        now = datetime.now(timezone.utc)
        cgm = CGMObservationRecord(
            event_id="EVT-CGM-001",
            patient_key="MIND-PAT-1001",
            source_dataset_id="SHANGHAI_T1DM",
            event_type=EventType.CGM_MEASUREMENT,
            event_time=now,
            timestamp_precision=TimestampPrecision.MINUTE_ONLY,
            timezone_information="Asia/Shanghai",
            event_source=EventSource.CONTINUOUS_SENSOR,
            glucose_original_value=8.5,
            glucose_original_unit=GlucoseUnit.MMOL_L,
            glucose_canonical_value=153.15,
            glucose_canonical_unit="mg/dL",
            source_sampling_interval_min=15.0,
            rate_of_change=0.5,
            is_pisa_artefact=False,
            provenance_type=ProvenanceType.OBSERVED,
            provenance_reference="PROV-001",
        )
        assert cgm.glucose_canonical_value == 153.15
        assert cgm.timestamp_precision == TimestampPrecision.MINUTE_ONLY
        assert cgm.timezone_information == "Asia/Shanghai"

    def test_cgm_glucose_out_of_bounds_rejected(self) -> None:
        """Verify that glucose < 20 or > 600 mg/dL raises ValidationError."""
        now = datetime.now(timezone.utc)
        with pytest.raises(ValidationError):
            CGMObservationRecord(
                event_id="EVT-CGM-002",
                patient_key="MIND-PAT-1001",
                source_dataset_id="SHANGHAI_T1DM",
                event_type=EventType.CGM_MEASUREMENT,
                event_time=now,
                glucose_original_value=15.0,
                glucose_original_unit=GlucoseUnit.MG_DL,
                glucose_canonical_value=15.0,  # Below 20.0 physiological bound
                glucose_canonical_unit="mg/dL",
                provenance_reference="PROV-001",
            )


class TestMedicationEventSemantics:
    """Tests verifying rigorous separation between Prescription, Administration, Dispensing, and Regimen Change."""

    def test_prescription_event(self) -> None:
        now = datetime.now(timezone.utc)
        rx = PrescriptionEvent(
            event_id="EVT-RX-001",
            patient_key="MIND-PAT-71518",
            source_dataset_id="UCI_130_US_HOSPITALS",
            event_type=EventType.MEDICATION_PRESCRIPTION,
            event_time=now,
            medication_concept="Metformin",
            active_ingredient="Metformin Hydrochloride",
            drug_class="Biguanide",
            prescribed_dose=500.0,
            dose_unit="mg",
            route="ORAL",
            frequency="BID",
            prescribing_source="INPATIENT_PHYSICIAN_ORDER",
            provenance_reference="PROV-RX-001",
        )
        assert rx.medication_concept == "Metformin"
        assert rx.prescribed_dose == 500.0

    def test_regimen_change_event(self) -> None:
        now = datetime.now(timezone.utc)
        change = RegimenChangeEvent(
            event_id="EVT-CHG-001",
            patient_key="MIND-PAT-71518",
            source_dataset_id="UCI_130_US_HOSPITALS",
            event_type=EventType.REGIMEN_CHANGE,
            event_time=now,
            medication_concept="Insulin",
            change_type=RegimenChangeType.DOSE_INCREASE,
            prior_status="Steady",
            new_status="Up",
            clinical_rationale="Persistent postprandial hyperglycemia",
            provenance_reference="PROV-CHG-001",
        )
        assert change.change_type == RegimenChangeType.DOSE_INCREASE
        assert change.new_status == "Up"

    def test_administration_vs_dispensing_distinction(self) -> None:
        now = datetime.now(timezone.utc)
        admin = MedicationAdministrationEvent(
            event_id="EVT-ADM-001",
            patient_key="MIND-PAT-1001",
            source_dataset_id="SHANGHAI_T1DM",
            event_type=EventType.MEDICATION_ADMINISTRATION,
            event_time=now,
            medication_concept="Regular Insulin",
            administered_dose=6.0,
            dose_unit="units",
            route="SUBCUTANEOUS",
            administered_by="PATIENT_SELF",
            provenance_reference="PROV-ADM-001",
        )
        disp = MedicationDispensingEvent(
            event_id="EVT-DISP-001",
            patient_key="MIND-PAT-1001",
            source_dataset_id="COMMUNITY_PHARMACY",
            event_type=EventType.MEDICATION_DISPENSING,
            event_time=now,
            medication_concept="Regular Insulin",
            dispensed_quantity=10.0,
            days_supply=30,
            provenance_reference="PROV-DISP-001",
        )
        assert admin.administered_dose == 6.0
        assert disp.days_supply == 30
        assert admin.event_type != disp.event_type


class TestMissingnessAndQualityContracts:
    """Tests for missingness typologies and data quality indicators."""

    def test_explicit_unmeasured_laboratory_result(self) -> None:
        now = datetime.now(timezone.utc)
        lab = ClinicalObservationRecord(
            event_id="EVT-LAB-001",
            patient_key="MIND-PAT-71518",
            source_dataset_id="UCI_130_US_HOSPITALS",
            event_type=EventType.LABORATORY_RESULT,
            event_time=now,
            measurement_name="A1Cresult",
            loinc_code="4548-4",
            original_value=None,
            observation_status="NOT_ORDERED",
            missingness_status=MissingnessTypology.NOT_MEASURED,
            provenance_reference="PROV-LAB-001",
        )
        assert lab.missingness_status == MissingnessTypology.NOT_MEASURED
        assert lab.observation_status == "NOT_ORDERED"

    def test_data_quality_pisa_audit(self) -> None:
        now = datetime.now(timezone.utc)
        audit = DataQualityRecord(
            quality_id="QUAL-001",
            target_entity_type="CGM_OBSERVATION",
            target_entity_id="EVT-CGM-100",
            rate_of_change_mg_dl_min=-2.8,
            is_pisa_compression_suspect=True,
            quality_tier="TIER_2_MODERATE",
            quality_audit_timestamp=now,
        )
        assert audit.is_pisa_compression_suspect is True
        assert audit.quality_tier == "TIER_2_MODERATE"


class TestEncounterAndOutcomeValidation:
    """Tests for encounter hospitalization and outcome contracts."""

    def test_inpatient_encounter_record(self) -> None:
        admit = datetime(2005, 5, 1, 10, 0, 0, tzinfo=timezone.utc)
        disch = datetime(2005, 5, 5, 14, 0, 0, tzinfo=timezone.utc)
        enc = EncounterRecord(
            event_id="EVT-ENC-001",
            encounter_id="ENC-101766",
            patient_key="MIND-PAT-71518",
            source_dataset_id="UCI_130_US_HOSPITALS",
            event_type=EventType.ENCOUNTER_EPISODE,
            event_time=disch,
            admit_time=admit,
            discharge_time=disch,
            length_of_stay_days=4.17,
            encounter_type=EncounterType.INPATIENT_ACUTE,
            care_setting="HOSPITAL_NETWORK",
            discharge_disposition="DISCHARGED_HOME",
            inpatient_mortality=False,
            provenance_reference="PROV-ENC-001",
        )
        assert enc.length_of_stay_days == 4.17
        assert enc.inpatient_mortality is False

    def test_outcome_record_acute_readmission(self) -> None:
        disch = datetime(2005, 5, 5, 14, 0, 0, tzinfo=timezone.utc)
        window_end = datetime(2005, 6, 4, 14, 0, 0, tzinfo=timezone.utc)
        outcome = OutcomeRecord(
            outcome_id="OUT-001",
            patient_key="MIND-PAT-71518",
            outcome_definition_id="ACUTE_30D_READMISSION",
            index_timestamp=disch,
            outcome_timestamp=datetime(2005, 5, 20, 9, 30, 0, tzinfo=timezone.utc),
            observation_window_start=disch,
            observation_window_end=window_end,
            is_observed=True,
            outcome_value_binary=1,
            outcome_value_category="<30",
            is_censored=False,
            verification_status="CONFIRMED_EHR",
        )
        assert outcome.outcome_value_binary == 1
        assert outcome.outcome_value_category == "<30"
        assert outcome.is_observed is True


class TestJsonSchemaIntegrity:
    """Verifies that all 8 required JSON Schema files exist, are non-empty, and parse cleanly."""

    def test_json_schemas_exist_and_parse(self) -> None:
        schemas_dir = REPO_ROOT / "schemas"
        assert schemas_dir.exists(), "schemas directory must exist"
        required_schema_files = [
            "patient.schema.json",
            "cgm_observation.schema.json",
            "clinical_observation.schema.json",
            "medication_event.schema.json",
            "diagnosis.schema.json",
            "encounter.schema.json",
            "outcome.schema.json",
            "provenance.schema.json",
        ]
        for filename in required_schema_files:
            schema_path = schemas_dir / filename
            assert schema_path.exists(), f"Missing schema file: {filename}"
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_json = json.load(f)
            assert "$schema" in schema_json or "properties" in schema_json
            assert "title" in schema_json
            assert "properties" in schema_json
            assert len(schema_json["properties"]) > 0
