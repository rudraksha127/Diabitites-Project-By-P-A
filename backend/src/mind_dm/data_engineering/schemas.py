"""MIND-DM: Canonical Data Contracts and Schemas.

Formal Pydantic v2 validation models for observations, predictions,
evaluations, and warning events.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class DataProvenanceType(str, Enum):
    """Provenance state of numerical data."""
    OBSERVED = "OBSERVED"
    IMPUTED = "IMPUTED"
    DERIVED = "DERIVED"
    SIMULATED_CORRUPTION = "SIMULATED_CORRUPTION"


class GlucoseUnit(str, Enum):
    """Standardized and raw glucose measurement units."""
    MG_DL = "mg/dL"
    MMOL_L = "mmol/L"


class HbA1cUnit(str, Enum):
    """Glycated hemoglobin reporting units."""
    PERCENT = "%"
    MMOL_MOL = "mmol/mol"


class SensorHardware(str, Enum):
    """CGM sensor hardware manufacturers and models."""
    DEXCOM_G6 = "Dexcom G6"
    DEXCOM_G7 = "Dexcom G7"
    FREESTYLE_LIBRE_1 = "FreeStyle Libre 1"
    FREESTYLE_LIBRE_2 = "FreeStyle Libre 2"
    FREESTYLE_LIBRE_3 = "FreeStyle Libre 3"
    MEDTRONIC_GUARDIAN = "Medtronic Guardian"
    UNKNOWN = "Unknown Sensor"


class QualityTier(str, Enum):
    """Data quality and sensor reliability tiers."""
    TIER_1_HIGH = "TIER_1_HIGH"
    TIER_2_MODERATE = "TIER_2_MODERATE"
    TIER_3_UNRELIABLE = "TIER_3_UNRELIABLE"


class AlertSeverity(str, Enum):
    """Clinical triage alert severity tiers."""
    GREEN = "GREEN"
    AMBER = "AMBER"
    RED = "RED"


class MedicationRecordType(str, Enum):
    """Distinction between prescription, dispensing, and adherence."""
    PRESCRIPTION = "PRESCRIPTION"
    DISPENSING = "DISPENSING"
    DOCUMENTED_ADHERENCE = "DOCUMENTED_ADHERENCE"


class PatientIdentityRecord(BaseModel):
    """Salted research pseudonym patient record."""
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="HMAC-SHA256 salted research identifier")
    dataset_source: str = Field(..., description="Originating dataset source")
    cohort_type: str = Field(..., description="Type 1 Diabetes, Type 2 Diabetes, or Control")
    baseline_age: Optional[float] = Field(None, ge=0.0, le=125.0)
    sex: Optional[str] = Field(None)
    enrollment_timestamp: Optional[datetime] = Field(None)


class CanonicalCGMRecord(BaseModel):
    """Standardized 5-minute continuous glucose monitoring observation."""
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="Measurement timestamp (UTC)")
    glucose_mg_dl: float = Field(..., ge=20.0, le=600.0, description="Standardized glucose in mg/dL")
    glucose_raw_value: float = Field(..., description="Original raw recorded value")
    raw_unit: GlucoseUnit = Field(..., description="Original unit in source dataset")
    provenance_type: DataProvenanceType = Field(DataProvenanceType.OBSERVED)
    sensor_hardware: SensorHardware = Field(SensorHardware.UNKNOWN)
    
    rate_of_change: Optional[float] = Field(None, description="dG/dt in mg/dL/min")
    acceleration: Optional[float] = Field(None, description="d^2G/dt^2 in mg/dL/min^2")
    is_pisa_artefact: bool = Field(False, description="True if compression artefact")
    is_warmup_period: bool = Field(False, description="True if within initial sensor warmup")
    quality_tier: QualityTier = Field(QualityTier.TIER_1_HIGH)


class CanonicalLabRecord(BaseModel):
    """Standardized outpatient laboratory chemistry observation."""
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="Specimen collection timestamp")
    loinc_code: str = Field(..., description="LOINC code (e.g., 4548-4 for HbA1c)")
    test_name: str = Field(..., description="Analyte name")
    value_numeric: float = Field(..., description="Harmonized laboratory numerical value")
    standard_unit: str = Field(..., description="Harmonized clinical unit")
    raw_value: str = Field(..., description="Raw string from source record")
    provenance_type: DataProvenanceType = Field(DataProvenanceType.OBSERVED)


class CanonicalMedicationEvent(BaseModel):
    """Standardized pharmacotherapy event."""
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="Event timestamp")
    record_type: MedicationRecordType = Field(..., description="Prescription vs Dispensing vs Adherence")
    atc_code: str = Field(..., description="WHO ATC code (e.g., A10BA02)")
    rxnorm_cui: Optional[str] = Field(None)
    drug_class: str = Field(..., description="Standardized class (Metformin, SGLT2i, etc.)")
    drug_name: str = Field(..., description="Generic pharmaceutical name")
    daily_dose_mg: Optional[float] = Field(None, ge=0.0)
    days_supply: Optional[int] = Field(None, ge=0)
    possession_ratio_pdc: Optional[float] = Field(None, ge=0.0, le=1.0)


class GlucoseForecastOutput(BaseModel):
    """Task A forecasting prediction output."""
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Patient identifier")
    prediction_timestamp: datetime = Field(..., description="Index time t0")
    horizon_minutes: int = Field(..., description="Forecast horizon: 30, 45, or 60 min")
    target_timestamp: datetime = Field(..., description="Target time t0 + horizon")
    
    predicted_glucose_mg_dl: float = Field(...)
    conformal_lower_bound: float = Field(...)
    conformal_upper_bound: float = Field(...)
    epistemic_uncertainty: float = Field(...)
    aleatoric_uncertainty: float = Field(...)
    
    task_e_abstained: bool = Field(False)
    abstention_reason: Optional[str] = Field(None)
    model_version_id: str = Field(...)


class ActionableWarningEvent(BaseModel):
    """Task B/C actionable early-warning dispatch record."""
    model_config = ConfigDict(frozen=True)

    warning_id: str = Field(..., description="Unique UUID")
    pseudonym_id: str = Field(..., description="Patient identifier")
    created_timestamp: datetime = Field(...)
    predicted_event_timestamp: datetime = Field(...)
    warning_lead_time_minutes: float = Field(..., ge=0.0)
    severity: AlertSeverity = Field(...)
    clinical_event_type: str = Field(...)
    trigger_rule: str = Field(...)
    contributing_factors: List[str] = Field(default_factory=list)
    acknowledged_by_clinician: bool = Field(False)
    clinician_action_taken: Optional[str] = Field(None)


# Canonical Schema Re-exports (Prompt 09)
from mind_dm.data_engineering.canonical_schemas import (
    AdherenceEvidenceEvent,
    ClinicalObservationRecord,
    DataQualityRecord,
    DataQualityStatus,
    DeviceSensorRecord,
    DiagnosisRecord,
    EncounterRecord,
    EncounterType,
    EventBase,
    EventSource,
    EventType,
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

