"""MIND-DM: Comprehensive Canonical Patient Event Schema & Longitudinal Data Architecture.

Defines normalized, typed, event-oriented Pydantic v2 domain models for all
patient-level observations, time-series telemetry, encounters, diagnoses,
medications, outcomes, quality audits, and cryptographic provenance.

Prompt 09/54 — Canonical Patient Event Schema & Longitudinal Data Architecture.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator


# ==============================================================================
# ENUMERATIONS & VOCABULARIES
# ==============================================================================

class TimestampPrecision(str, Enum):
    """Temporal precision of documented clinical timestamps."""
    EXACT_TIMESTAMP = "EXACT_TIMESTAMP"      # Sub-second or second precision
    MINUTE_ONLY = "MINUTE_ONLY"              # Exact minute (e.g. CGM 15-min grid)
    HOUR_ONLY = "HOUR_ONLY"                  # Exact hour
    DATE_ONLY = "DATE_ONLY"                  # Calendar date (YYYY-MM-DD)
    MONTH_ONLY = "MONTH_ONLY"                # Month and year (YYYY-MM)
    YEAR_ONLY = "YEAR_ONLY"                  # Year only (YYYY)
    UNKNOWN = "UNKNOWN"                      # Precision undetermined


class EventType(str, Enum):
    """Canonical clinical event typology."""
    CGM_MEASUREMENT = "CGM_MEASUREMENT"
    LABORATORY_RESULT = "LABORATORY_RESULT"
    MEDICATION_PRESCRIPTION = "MEDICATION_PRESCRIPTION"
    MEDICATION_ADMINISTRATION = "MEDICATION_ADMINISTRATION"
    MEDICATION_DISPENSING = "MEDICATION_DISPENSING"
    MEDICATION_REFILL = "MEDICATION_REFILL"
    MEDICATION_ADHERENCE = "MEDICATION_ADHERENCE"
    REGIMEN_CHANGE = "REGIMEN_CHANGE"
    DIAGNOSIS_RECORD = "DIAGNOSIS_RECORD"
    ENCOUNTER_EPISODE = "ENCOUNTER_EPISODE"
    OUTCOME_EVENT = "OUTCOME_EVENT"
    SENSOR_STATE_CHANGE = "SENSOR_STATE_CHANGE"


class EventSource(str, Enum):
    """Originating recording device or system."""
    CONTINUOUS_SENSOR = "CONTINUOUS_SENSOR"
    POINT_OF_CARE_STRIP = "POINT_OF_CARE_STRIP"
    HOSPITAL_LAB_EHR = "HOSPITAL_LAB_EHR"
    PHYSICIAN_ORDER = "PHYSICIAN_ORDER"
    PHARMACY_DISPENSING_LOG = "PHARMACY_DISPENSING_LOG"
    ADMINISTRATIVE_DISCHARGE = "ADMINISTRATIVE_DISCHARGE"
    PATIENT_SELF_REPORT = "PATIENT_SELF_REPORT"
    UNKNOWN = "UNKNOWN"


class MissingnessTypology(str, Enum):
    """Formal biomedical missingness category for missing or unmeasured data."""
    PRESENT = "PRESENT"                                     # Value observed and valid
    NOT_MEASURED = "NOT_MEASURED"                           # Clinical test not ordered by physician
    NOT_RECORDED = "NOT_RECORDED"                           # Omitted during clinical data entry
    UNKNOWN = "UNKNOWN"                                     # Missing or unmapped category token
    NOT_APPLICABLE = "NOT_APPLICABLE"                       # Logically inapplicable
    STRUCTURALLY_UNAVAILABLE = "STRUCTURALLY_UNAVAILABLE"   # Feature absent from data source schema
    RESTRICTED = "RESTRICTED"                               # Suppressed due to governance / DUA
    SENSOR_GAP = "SENSOR_GAP"                               # Interstitial telemetry interruption
    SOURCE_FAILURE = "SOURCE_FAILURE"                       # Hardware or transmission error
    UNVERIFIED = "UNVERIFIED"                               # Pending provenance audit


class DataQualityStatus(str, Enum):
    """Detailed observation-level data quality flag."""
    VALID_OBSERVED = "VALID_OBSERVED"
    SUSPECT_PISA_COMPRESSION = "SUSPECT_PISA_COMPRESSION"
    SUSPECT_SENSOR_JUMP = "SUSPECT_SENSOR_JUMP"
    SENSOR_WARMUP = "SENSOR_WARMUP"
    CALIBRATION_CYCLE = "CALIBRATION_CYCLE"
    IMPUTED_SERIES = "IMPUTED_SERIES"
    SIMULATED_MISSING = "SIMULATED_MISSING"
    SYNTHETIC_NOISE = "SYNTHETIC_NOISE"
    UNVERIFIED = "UNVERIFIED"


class ProvenanceType(str, Enum):
    """Epistemic status of data points."""
    OBSERVED = "OBSERVED"
    IMPUTED = "IMPUTED"
    DERIVED = "DERIVED"
    SIMULATED_CORRUPTION = "SIMULATED_CORRUPTION"


class GlucoseUnit(str, Enum):
    """Standardized and raw glucose units."""
    MG_DL = "mg/dL"
    MMOL_L = "mmol/L"


class RegimenChangeType(str, Enum):
    """Pharmacological regimen adjustment categories."""
    INITIATION = "INITIATION"
    DISCONTINUATION = "DISCONTINUATION"
    DOSE_INCREASE = "DOSE_INCREASE"
    DOSE_DECREASE = "DOSE_DECREASE"
    SUBSTITUTION = "SUBSTITUTION"
    MAINTAINED_STEADY = "MAINTAINED_STEADY"
    UNKNOWN = "UNKNOWN"


class EncounterType(str, Enum):
    """Healthcare encounter classifications."""
    INPATIENT_ACUTE = "INPATIENT_ACUTE"
    EMERGENCY_DEPARTMENT = "EMERGENCY_DEPARTMENT"
    OUTPATIENT_AMBULATORY = "OUTPATIENT_AMBULATORY"
    OBSERVATION_UNIT = "OBSERVATION_UNIT"
    VIRTUAL_TELEMETRY = "VIRTUAL_TELEMETRY"
    UNKNOWN = "UNKNOWN"


class ValidationStatus(str, Enum):
    """Cryptographic provenance verification state."""
    CRYPTOGRAPHICALLY_VERIFIED = "CRYPTOGRAPHICALLY_VERIFIED"
    SCHEMA_CONFORMANT = "SCHEMA_CONFORMANT"
    FLAGGED_ANOMALY = "FLAGGED_ANOMALY"
    REJECTED = "REJECTED"


# ==============================================================================
# CANONICAL ENTITY IMPLEMENTATIONS
# ==============================================================================

class PatientRecord(BaseModel):
    """Canonical Patient Entity representing a pseudonymous research participant."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    patient_key: str = Field(
        ...,
        description="Pseudonymous research identifier (e.g. MIND-PAT-a1b2c3d4)",
        pattern=r"^MIND-PAT-[a-zA-Z0-9_\-]+$",
    )
    source_dataset_id: str = Field(..., description="Originating dataset (e.g. SHANGHAI_T1DM, UCI_130_US_HOSPITALS)")
    source_participant_reference: str = Field(..., description="Pseudonymized reference in source data (e.g. T1D_P01)")
    population_type: str = Field(..., description="Clinical population classification (T1D, T2D, INPATIENT_DIABETES)")
    diabetes_type: Optional[str] = Field("UNKNOWN", description="Documented diabetes etiology: T1D, T2D, or UNKNOWN")
    demographic_attributes: Dict[str, Any] = Field(
        default_factory=dict,
        description="Coarse demographic covariates (age_bracket, gender, race) where legally permissible",
    )
    first_observation_time: Optional[datetime] = Field(None, description="Earliest recorded observation timestamp")
    last_observation_time: Optional[datetime] = Field(None, description="Latest recorded observation timestamp")
    cohort_membership: str = Field(..., description="Target experimental cohort assignment")
    record_status: str = Field("ACTIVE", description="ACTIVE, SUPERSEDED, or INACTIVE")
    provenance_reference: str = Field(..., description="Foreign key linking to ProvenanceRecord")

    @field_validator("patient_key")
    @classmethod
    def reject_raw_phi(cls, v: str) -> str:
        """Reject unmasked real-world names, SSNs, MRNs, or raw patient identifiers."""
        forbidden_substrings = ["mrn", "ssn", "name", "id_card", "social_security"]
        for sub in forbidden_substrings:
            if sub in v.lower():
                raise ValueError(f"Patient key contains forbidden PHI substring: {sub}")
        return v


class EventBase(BaseModel):
    """Base event contract for all longitudinal clinical events."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: str = Field(..., description="Unique event identifier (e.g. EVT-01HQ...)")
    patient_key: str = Field(..., description="Foreign key linking to PatientRecord")
    source_dataset_id: str = Field(..., description="Originating dataset identifier")
    event_type: EventType = Field(..., description="Canonical clinical event category")
    event_time: datetime = Field(..., description="Timestamp when clinical phenomenon or measurement occurred")
    recorded_time: Optional[datetime] = Field(None, description="Timestamp when record was logged in source system")
    effective_start_time: Optional[datetime] = Field(None, description="Start of active condition or medication window")
    effective_end_time: Optional[datetime] = Field(None, description="End of active condition or medication window")
    timestamp_precision: TimestampPrecision = Field(
        TimestampPrecision.MINUTE_ONLY,
        description="Temporal resolution of the recorded timestamp",
    )
    timezone_information: str = Field("UNKNOWN", description="Documented local timezone (e.g. Asia/Shanghai, UTC)")
    event_source: EventSource = Field(EventSource.UNKNOWN, description="Hardware, clinical, or administrative source")
    source_record_reference: Optional[str] = Field(None, description="Traceability pointer in raw spreadsheet or table")
    original_value: Optional[Union[float, int, str]] = Field(None, description="Unmodified recorded source value")
    original_unit: Optional[str] = Field(None, description="Unmodified recorded unit in source system")
    canonical_value: Optional[Union[float, str]] = Field(None, description="Harmonized standardized value")
    canonical_unit: Optional[str] = Field(None, description="Harmonized UCUM clinical unit")
    data_quality_status: DataQualityStatus = Field(
        DataQualityStatus.VALID_OBSERVED,
        description="Specific observation quality flag",
    )
    missingness_status: MissingnessTypology = Field(
        MissingnessTypology.PRESENT,
        description="Formal missingness categorization",
    )
    provenance_reference: str = Field(..., description="Foreign key linking to ProvenanceRecord")
    schema_version: str = Field("1.0.0", description="Contract schema version")


class CGMObservationRecord(EventBase):
    """Track A: Specialized Continuous Glucose Monitoring observation."""
    sensor_id: Optional[str] = Field(None, description="Unique sensor serial or probe identifier")
    device_id: str = Field("UNKNOWN", description="Sensor model (e.g. Abbott FreeStyle Libre, Dexcom G4)")
    glucose_original_value: float = Field(..., description="Raw observed glucose reading")
    glucose_original_unit: GlucoseUnit = Field(..., description="Source glucose unit (mg/dL or mmol/L)")
    glucose_canonical_value: float = Field(
        ...,
        ge=20.0,
        le=600.0,
        description="Harmonized interstitial glucose in mg/dL (physiologically bounded: 20–600)",
    )
    glucose_canonical_unit: Literal["mg/dL"] = Field("mg/dL", description="Standardized glucose unit")
    source_sampling_interval_min: float = Field(15.0, description="Nominal sampling interval in minutes")
    rate_of_change: Optional[float] = Field(None, description="First derivative dG/dt in mg/dL/min")
    acceleration: Optional[float] = Field(None, description="Second derivative d^2G/dt^2 in mg/dL/min^2")
    is_pisa_artefact: bool = Field(False, description="True if pressure-induced sensor attenuation suspected")
    is_warmup_period: bool = Field(False, description="True if within initial sensor insertion warmup")
    quality_tier: str = Field("TIER_1_HIGH", description="Sensor accuracy tier: TIER_1_HIGH, TIER_2_MODERATE, TIER_3_UNRELIABLE")
    provenance_type: ProvenanceType = Field(ProvenanceType.OBSERVED, description="OBSERVED, IMPUTED, or SIMULATED")


class ClinicalObservationRecord(EventBase):
    """Track B: Inpatient laboratory chemistry or physiological observation."""
    measurement_name: str = Field(..., description="Analyte or measurement name (e.g. A1Cresult, max_glu_serum, creatinine)")
    loinc_code: Optional[str] = Field(None, description="Standard LOINC identifier (e.g. 4548-4 for HbA1c)")
    measurement_code: Optional[str] = Field(None, description="Local hospital or source system measurement code")
    reference_range: Optional[str] = Field(None, description="Documented laboratory reference interval")
    measurement_method: Optional[str] = Field(None, description="Assay or method (e.g. HPLC, ENZYMATIC_ASSAY)")
    specimen_type: Optional[str] = Field(None, description="Biological specimen (SERUM, PLASMA, WHOLE_BLOOD, URINE)")
    observation_status: str = Field("FINAL", description="FINAL, PRELIMINARY, NOT_ORDERED")


# ------------------------------------------------------------------------------
# MEDICATION EVENTS: STRICT SEPARATION OF CLINICAL ACTIONS
# ------------------------------------------------------------------------------

class PrescriptionEvent(EventBase):
    """Prescription Event: Represents a documented physician prescribing order."""
    medication_concept: str = Field(..., description="Prescribed medication generic concept name (e.g. Metformin)")
    active_ingredient: str = Field(..., description="Primary chemical active ingredient")
    drug_class: str = Field(..., description="Pharmacological class (e.g. Biguanide, Sulfonylurea, Insulin)")
    atc_code: Optional[str] = Field(None, description="WHO Anatomical Therapeutic Chemical code")
    prescribed_dose: Optional[float] = Field(None, ge=0.0, description="Prescribed numerical dose")
    dose_unit: Optional[str] = Field(None, description="Dose unit (mg, units, mcg)")
    route: str = Field("ORAL", description="Administration route (ORAL, SUBCUTANEOUS, INTRAVENOUS)")
    frequency: Optional[str] = Field(None, description="Prescribed dosing schedule (QD, BID, TID, PRN)")
    prescribing_source: str = Field("HOSPITAL_EHR", description="Order origin")


class MedicationAdministrationEvent(EventBase):
    """Medication Administration Event: Represents verified bedside or logged drug intake."""
    medication_concept: str = Field(..., description="Administered medication concept")
    administered_dose: float = Field(..., ge=0.0, description="Confirmed administered dose")
    dose_unit: str = Field(..., description="Dose unit (e.g. units, mg)")
    route: str = Field(..., description="Confirmed route of administration")
    administration_site: Optional[str] = Field(None, description="Injection anatomical site (e.g. abdomen, thigh)")
    administered_by: str = Field("NURSE_BEDSIDE", description="NURSE_BEDSIDE, PATIENT_SELF, CSII_PUMP")


class MedicationDispensingEvent(EventBase):
    """Medication Dispensing Event: Represents pharmacy fulfillment or claims dispensing."""
    medication_concept: str = Field(..., description="Dispensed medication name")
    dispensed_quantity: float = Field(..., ge=0.0, description="Metric quantity dispensed")
    days_supply: int = Field(..., ge=1, description="Calculated days supply")
    ndc_code: Optional[str] = Field(None, description="National Drug Code")
    pharmacy_identifier: Optional[str] = Field(None, description="Dispensing pharmacy identifier")


class RefillEvent(EventBase):
    """Refill Event: Represents documented prescription refill sequence."""
    medication_concept: str = Field(..., description="Refilled medication name")
    refill_number: int = Field(..., ge=0, description="Sequential refill count")
    days_since_prior_refill: Optional[int] = Field(None, ge=0, description="Gap in days since preceding fill")


class AdherenceEvidenceEvent(EventBase):
    """Adherence Event: Represents calculated adherence metrics or pill counts."""
    medication_concept: str = Field(..., description="Target medication name")
    adherence_metric_name: str = Field(..., description="Metric type: PDC (Proportion of Days Covered), MPR, PILL_COUNT")
    adherence_value: float = Field(..., ge=0.0, le=1.0, description="Adherence ratio (bounded between 0.0 and 1.0)")
    surveillance_window_days: int = Field(..., ge=1, description="Observation window duration in days")


class RegimenChangeEvent(EventBase):
    """Regimen Change Event: Inpatient medication modification (titration, switch, cessation)."""
    medication_concept: str = Field(..., description="Target antidiabetic drug name")
    change_type: RegimenChangeType = Field(..., description="INITIATION, DISCONTINUATION, DOSE_INCREASE, DOSE_DECREASE, MAINTAINED_STEADY")
    prior_status: Optional[str] = Field(None, description="Prior state: No, Steady, Up, Down")
    new_status: Optional[str] = Field(None, description="New state: No, Steady, Up, Down")
    clinical_rationale: Optional[str] = Field(None, description="Documented reason for titration")


# ------------------------------------------------------------------------------
# ENCOUNTER, DIAGNOSIS, OUTCOME & PROVENANCE ENTITIES
# ------------------------------------------------------------------------------

class DiagnosisRecord(EventBase):
    """Diagnosis Entity representing documented primary or secondary conditions."""
    diagnosis_concept: str = Field(..., description="Standardized clinical term (e.g. Diabetes with renal manifestations)")
    source_code: str = Field(..., description="Source diagnosis code (e.g. 250.00, 401.9, 414.01)")
    coding_system: str = Field("ICD9_CM", description="Coding vocabulary: ICD9_CM, ICD10_CM, SNOMED_CT")
    diagnosis_type: str = Field(
        "PRIMARY_DISCHARGE_DIAGNOSIS",
        description="PRIMARY_DISCHARGE_DIAGNOSIS, SECONDARY_COMORBIDITY, TERTIARY_COMORBIDITY, ADMITTING_DIAGNOSIS",
    )
    verification_status: str = Field("CONFIRMED", description="CONFIRMED, PROVISIONAL, DIFFERENTIAL, RULED_OUT")


class EncounterRecord(EventBase):
    """Encounter Entity representing an acute hospital admission or clinic visit."""
    encounter_id: str = Field(..., description="Unique encounter identifier (e.g. ENC-101766)")
    encounter_type: EncounterType = Field(EncounterType.INPATIENT_ACUTE, description="Care setting classification")
    care_setting: str = Field("HOSPITAL_NETWORK", description="Health system or facility identifier")
    admit_time: datetime = Field(..., description="Hospital admission timestamp")
    discharge_time: datetime = Field(..., description="Hospital discharge timestamp")
    length_of_stay_days: float = Field(..., ge=0.0, le=365.0, description="Duration in days")
    admission_type: str = Field("EMERGENCY", description="EMERGENCY, URGENT, ELECTIVE, TRAUMA, UNKNOWN")
    admission_source: str = Field("EMERGENCY_ROOM", description="Admission referral pathway")
    discharge_disposition: str = Field("DISCHARGED_HOME", description="DISCHARGED_HOME, SNF, EXPIRED, HOSPICE_HOME, HOSPICE_MEDICAL")
    inpatient_mortality: bool = Field(False, description="True if patient expired in-hospital")


class DeviceSensorRecord(BaseModel):
    """Device / Sensor Entity representing monitoring hardware metadata."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    device_id: str = Field(..., description="Unique hardware identifier")
    patient_key: str = Field(..., description="Foreign key to PatientRecord")
    device_model: str = Field(..., description="Abbott FreeStyle Libre, Dexcom G4, Medtronic Enlite")
    manufacturer: str = Field(..., description="Abbott, Dexcom, Medtronic")
    sampling_interval_nominal_minutes: float = Field(15.0, description="Nominal sampling interval in minutes")
    calibration_type: str = Field("FACTORY_CALIBRATED", description="FACTORY_CALIBRATED or USER_FINGERSTICK_CALIBRATED")
    session_start_time: datetime = Field(..., description="Sensor insertion or telemetry start time")
    session_end_time: Optional[datetime] = Field(None, description="Sensor removal or telemetry end time")
    sensor_wear_location: Optional[str] = Field("POSTERIOR_UPPER_ARM", description="Anatomical placement site")


class DataQualityRecord(BaseModel):
    """Observation-level data quality and sensor anomaly audit record."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    quality_id: str = Field(..., description="Unique quality record identifier")
    target_entity_type: str = Field(..., description="CGM_OBSERVATION, CLINICAL_OBSERVATION, ENCOUNTER")
    target_entity_id: str = Field(..., description="Foreign key to evaluated entity event_id")
    rate_of_change_mg_dl_min: Optional[float] = Field(None, description="Calculated dG/dt")
    is_statistical_outlier_iqr: bool = Field(False, description="True if beyond Tukey 1.5xIQR fence")
    is_physiological_extreme: bool = Field(False, description="True if genuine severe hypo (<54) or hyper (>250)")
    is_pisa_compression_suspect: bool = Field(False, description="True if transient nocturnal drop fits PISA heuristic")
    is_sensor_jump: bool = Field(False, description="True if |ROC| > 5.0 mg/dL/min")
    quality_tier: str = Field("TIER_1_HIGH", description="TIER_1_HIGH, TIER_2_MODERATE, TIER_3_UNRELIABLE")
    quality_audit_timestamp: datetime = Field(..., description="Timestamp of automated quality assessment")


class OutcomeRecord(BaseModel):
    """Research Outcome Entity representing formal prediction targets and endpoints."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    outcome_id: str = Field(..., description="Unique outcome instance identifier")
    patient_key: str = Field(..., description="Foreign key linking to PatientRecord")
    outcome_definition_id: str = Field(
        ...,
        description="Standardized target name (e.g. ACUTE_30D_READMISSION, HYPO_ALERT_30M)",
    )
    index_timestamp: datetime = Field(..., description="Index time t0 when prediction is generated")
    outcome_timestamp: Optional[datetime] = Field(None, description="Timestamp when event occurred (if observed)")
    observation_window_start: datetime = Field(..., description="Start of prospective surveillance window")
    observation_window_end: datetime = Field(..., description="End of prospective surveillance window")
    is_observed: bool = Field(..., description="True if outcome event occurred in window; False otherwise")
    outcome_value_binary: Optional[int] = Field(None, description="1 for event, 0 for non-event")
    outcome_value_numeric: Optional[float] = Field(None, description="Quantitative continuous outcome")
    outcome_value_category: Optional[str] = Field(None, description="Multiclass category (<30, >30, NO)")
    is_censored: bool = Field(False, description="True if surveillance was truncated")
    censoring_reason: Optional[str] = Field(None, description="END_OF_STUDY_WINDOW, IN_HOSPITAL_MORTALITY, LOSS_TO_FOLLOWUP")
    verification_status: str = Field("CONFIRMED_EHR", description="CONFIRMED_EHR, SENSOR_ALGORITHM_DERIVED, ADMINISTRATIVE_CLAIM")
    label_generation_protocol_ref: str = Field("P08_PREDICTION_WINDOW_PROTOCOL", description="Reference protocol")


class ProvenanceRecord(BaseModel):
    """Cryptographic provenance record tracing every canonical entity to immutable raw inputs."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    provenance_id: str = Field(..., description="Unique provenance record identifier (e.g. PROV-01HQ...)")
    target_entity_type: str = Field(..., description="Entity type: PatientRecord, CGMObservationRecord, etc.")
    target_entity_id: str = Field(..., description="Primary key of generated canonical entity")
    source_dataset_id: str = Field(..., description="Source dataset identifier (e.g. SHANGHAI_T1DM, UCI_130_US_HOSPITALS)")
    source_dataset_version: str = Field("v1.0.0", description="Dataset freeze version")
    source_file_path: str = Field(..., description="Relative file path in data/raw/")
    source_table_or_sheet: str = Field(..., description="Table name, CSV name, or Excel sheet name")
    source_row_index: Optional[int] = Field(None, ge=0, description="Row index in source spreadsheet or CSV")
    source_column_name: Optional[str] = Field(None, description="Original column header name")
    source_raw_value: Optional[str] = Field(None, description="Exact raw string from source record")
    source_raw_unit: Optional[str] = Field(None, description="Exact raw unit string from source record")
    mapping_rule_version: str = Field("1.0.0", description="Version of canonical mapping contract applied")
    transformation_description: str = Field(..., description="Description of normalization or parsing performed")
    transformation_timestamp: datetime = Field(..., description="Timestamp when transformation occurred")
    pipeline_code_commit_hash: str = Field(..., description="Git commit hash of running pipeline code")
    validation_status: ValidationStatus = Field(
        ValidationStatus.CRYPTOGRAPHICALLY_VERIFIED,
        description="Provenance audit status",
    )
