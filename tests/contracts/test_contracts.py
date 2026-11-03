"""Tests for MIND-DM Data Contracts and Validation Schemas."""

from datetime import datetime, timezone
import pytest
from pydantic import ValidationError

from mind_dm.data_engineering.schemas import (
    ActionableWarningEvent,
    AlertSeverity,
    CanonicalCGMRecord,
    CanonicalLabRecord,
    CanonicalMedicationEvent,
    DataProvenanceType,
    GlucoseForecastOutput,
    GlucoseUnit,
    MedicationRecordType,
    PatientIdentityRecord,
    QualityTier,
    SensorHardware,
)


def test_canonical_cgm_record_valid():
    """Verify that a valid CGM observation passes schema validation."""
    now = datetime.now(timezone.utc)
    record = CanonicalCGMRecord(
        pseudonym_id="PID-a1b2c3d4e5f67890",
        timestamp=now,
        glucose_mg_dl=125.0,
        glucose_raw_value=6.94,
        raw_unit=GlucoseUnit.MMOL_L,
        provenance_type=DataProvenanceType.OBSERVED,
        sensor_hardware=SensorHardware.FREESTYLE_LIBRE_2,
        rate_of_change=-0.5,
        acceleration=0.01,
        is_pisa_artefact=False,
        is_warmup_period=False,
        quality_tier=QualityTier.TIER_1_HIGH,
    )
    assert record.glucose_mg_dl == 125.0
    assert record.sensor_hardware == SensorHardware.FREESTYLE_LIBRE_2
    assert record.raw_unit == GlucoseUnit.MMOL_L


def test_canonical_cgm_record_out_of_bounds_raises():
    """Verify that physically impossible glucose values (<20 or >600) trigger ValidationError."""
    now = datetime.now(timezone.utc)
    with pytest.raises(ValidationError):
        CanonicalCGMRecord(
            pseudonym_id="PID-test",
            timestamp=now,
            glucose_mg_dl=12.0,  # Below physical minimum of 20 mg/dL
            glucose_raw_value=12.0,
            raw_unit=GlucoseUnit.MG_DL,
        )

    with pytest.raises(ValidationError):
        CanonicalCGMRecord(
            pseudonym_id="PID-test",
            timestamp=now,
            glucose_mg_dl=750.0,  # Above physical maximum of 600 mg/dL
            glucose_raw_value=750.0,
            raw_unit=GlucoseUnit.MG_DL,
        )


def test_medication_event_record_type_distinction():
    """Verify that prescription vs adherence distinction is strictly maintained."""
    now = datetime.now(timezone.utc)
    prescription = CanonicalMedicationEvent(
        pseudonym_id="PID-test",
        timestamp=now,
        record_type=MedicationRecordType.PRESCRIPTION,
        atc_code="A10BA02",
        drug_class="Biguanides",
        drug_name="Metformin",
        daily_dose_mg=1000.0,
        days_supply=90,
    )
    assert prescription.record_type == MedicationRecordType.PRESCRIPTION
    assert prescription.daily_dose_mg == 1000.0

    adherence = CanonicalMedicationEvent(
        pseudonym_id="PID-test",
        timestamp=now,
        record_type=MedicationRecordType.DOCUMENTED_ADHERENCE,
        atc_code="A10BA02",
        drug_class="Biguanides",
        drug_name="Metformin",
        possession_ratio_pdc=0.85,
    )
    assert adherence.record_type == MedicationRecordType.DOCUMENTED_ADHERENCE
    assert adherence.possession_ratio_pdc == 0.85


def test_actionable_warning_event_immutability():
    """Verify that warning events are frozen and cannot be mutated in place."""
    now = datetime.now(timezone.utc)
    warning = ActionableWarningEvent(
        warning_id="WARN-123e4567-e89b-12d3-a456-426614174000",
        pseudonym_id="PID-test",
        created_timestamp=now,
        predicted_event_timestamp=now,
        warning_lead_time_minutes=25.0,
        severity=AlertSeverity.RED,
        clinical_event_type="LEVEL_2_HYPO",
        trigger_rule="Predicted G(t+30) < 54 mg/dL",
        contributing_factors=["Rapid glucose fall (-3.2 mg/dL/min)", "Recent bolus insulin"],
    )
    assert warning.severity == AlertSeverity.RED
    assert warning.warning_lead_time_minutes == 25.0

    # Test immutability
    with pytest.raises(ValidationError):
        warning.severity = AlertSeverity.GREEN  # Frozen model mutation denied
