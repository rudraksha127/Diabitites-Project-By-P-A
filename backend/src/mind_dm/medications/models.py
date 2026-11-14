"""MIND-DM Medication Ledger & Import Models.

Defines the Canonical Medication Event Ledger adhering to the 5-Tier Semantic
Hierarchy (ADR-005, PRD-REQ-002, ADR-023), Evidence Taxonomy, Decoupled
4-Tier Timestamps, and Controlled Batch Import/Quarantine Schemas.

Statutory Notice:
This system provides non-device clinical decision support (CDS) under US FDA 520(o)
and CDSCO Medical Device Rules 2017. All medication records maintain is_diagnostic: false.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class MedicationEventType(str, Enum):
    """8-Class Medication Evidence Taxonomy (ADR-023, CANONICAL-ERD)."""
    PRESCRIPTION_ORDER = "PRESCRIPTION_ORDER"          # Physician clinical order / prescription issued
    REGIMEN_START = "REGIMEN_START"                    # Regimen initiated or scheduled to start
    DOSE_CHANGE = "DOSE_CHANGE"                        # Dose / frequency titration
    DISCONTINUATION = "DISCONTINUATION"                # Deprescribing / clinical stop order
    DISPENSING = "DISPENSING"                          # Pharmacy fulfillment / claim record
    ADMINISTRATION = "ADMINISTRATION"                  # Nurse / hospital bedside verified administration
    SELF_REPORT = "SELF_REPORT"                        # Patient diary / verbal recall of intake
    ADHERENCE_INSTRUMENT = "ADHERENCE_INSTRUMENT"      # Validated adherence score (MARS-5, MMAS-8)


class MedicationEvidenceTier(str, Enum):
    """5-Tier Medication Semantic Hierarchy (PRD-REQ-002, ADR-005)."""
    TIER_1_PRESCRIPTION = "1_PRESCRIPTION"             # Clinical order
    TIER_2_DISPENSING = "2_DISPENSING"                 # Pharmacy dispensing
    TIER_3_ADMINISTRATION = "3_ADMINISTRATION"         # Bedside / confirmed intake
    TIER_4_SELF_REPORT = "4_SELF_REPORT"               # Patient recall / diary
    TIER_5_VERIFIED_INGESTION = "5_VERIFIED_INGESTION" # Smart-cap / sensor telemetry


class ImportStatus(str, Enum):
    """Lifecycle state of a batch import job."""
    PENDING = "PENDING"
    PREVIEWED = "PREVIEWED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    PARTIALLY_QUARANTINED = "PARTIALLY_QUARANTINED"


class QuarantineReason(str, Enum):
    """Reason taxonomy for quarantining uncertain medication import rows (zero silent drops)."""
    MISSING_PATIENT_ID = "MISSING_PATIENT_ID"
    MISSING_MEDICATION_NAME = "MISSING_MEDICATION_NAME"
    UNRECOGNIZED_EVENT_TYPE = "UNRECOGNIZED_EVENT_TYPE"
    INVALID_TIMESTAMP = "INVALID_TIMESTAMP"
    TEMPORAL_ORDER_VIOLATION = "TEMPORAL_ORDER_VIOLATION"
    INVALID_DOSE_VALUE = "INVALID_DOSE_VALUE"
    PATIENT_NOT_FOUND = "PATIENT_NOT_FOUND"
    AMBIGUOUS_DRUG_CONCEPT = "AMBIGUOUS_DRUG_CONCEPT"
    SCHEMA_VALIDATION_ERROR = "SCHEMA_VALIDATION_ERROR"


class QuarantineStatus(str, Enum):
    """Resolution status of a quarantined row."""
    PENDING_REVIEW = "PENDING_REVIEW"
    RECONCILED = "RECONCILED"
    DISMISSED = "DISMISSED"


class DecoupledTimestamps(BaseModel):
    """4-Tier Decoupled Timestamps model preventing time-travel leakage."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    effective_time: datetime = Field(..., description="Timestamp event occurred or was intended to apply")
    recorded_time: datetime = Field(..., description="Timestamp recorded by source system")
    received_time: datetime = Field(..., description="Timestamp ingested into MIND-DM")
    available_time: datetime = Field(..., description="Timestamp presented to clinician / prediction engine")

    @field_validator("effective_time", "recorded_time", "received_time", "available_time", mode="before")
    @classmethod
    def parse_datetime(cls, v: Any) -> datetime:
        if isinstance(v, str):
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
        elif isinstance(v, datetime):
            dt = v
        else:
            raise ValueError(f"Invalid timestamp: {v}")
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt


class MedicationEventCreate(BaseModel):
    """Payload to record an individual medication event into the patient ledger."""
    patient_id: str = Field(..., description="Target patient unique identifier")
    medication_name: str = Field(..., min_length=2, description="Generic drug name (e.g. Metformin)")
    brand_name: Optional[str] = Field(None, description="Commercial brand name (e.g. Glycomet)")
    rxnorm_cui: Optional[str] = Field(None, description="Standard RxNorm Concept Unique Identifier")
    atc_code: Optional[str] = Field(None, description="WHO ATC anatomical chemical code (e.g. A10BA02)")
    drug_class: Optional[str] = Field(None, description="Pharmacological class (e.g. Biguanide, SGLT2i)")
    event_type: MedicationEventType = Field(..., description="Class in 8-part evidence taxonomy")
    effective_time: datetime = Field(..., description="When the order, dispense, or intake took place")
    recorded_time: Optional[datetime] = Field(None, description="When recorded in clinic EHR / pharmacy")
    dose: Optional[float] = Field(None, ge=0.0, description="Dose numerical amount")
    dose_unit: Optional[str] = Field("mg", description="UCUM standardized unit (e.g. mg, units, ml)")
    frequency: Optional[str] = Field(None, description="Dosing frequency (e.g. QD, BID, TID, QHS)")
    route: Optional[str] = Field("ORAL", description="Administration route (ORAL, SUBCUTANEOUS, etc.)")
    duration_days: Optional[int] = Field(None, ge=1, description="Prescribed duration in days")
    source_system: str = Field("CLINIC_EHR", description="Originating source system")
    prescriber_name: Optional[str] = Field(None, description="Treating Registered Medical Practitioner")
    prescriber_reg_no: Optional[str] = Field(None, description="State Medical Council RMP Registration No.")
    reason_for_change: Optional[str] = Field(None, description="Clinical rationale for dose change or stop")
    confidence_score: float = Field(1.0, ge=0.0, le=1.0, description="Confidence in recorded event (1.0 = direct)")


class MedicationEventResponse(BaseModel):
    """Canonical Medication Event output from ledger."""
    event_id: str
    patient_id: str
    tenant_id: str
    medication_name: str
    brand_name: Optional[str] = None
    rxnorm_cui: Optional[str] = None
    atc_code: Optional[str] = None
    drug_class: Optional[str] = None
    event_type: MedicationEventType
    evidence_tier: MedicationEvidenceTier
    timestamps: DecoupledTimestamps
    dose: Optional[float] = None
    dose_unit: Optional[str] = None
    frequency: Optional[str] = None
    route: Optional[str] = None
    duration_days: Optional[int] = None
    source_system: str
    prescriber_name: Optional[str] = None
    prescriber_reg_no: Optional[str] = None
    reason_for_change: Optional[str] = None
    is_active: bool
    is_inferred_ingestion: bool = False  # INVARIANT: never inferred from prescription or dispensing
    confidence_score: float
    provenance_hash: str
    import_job_id: Optional[str] = None
    idempotency_key: str
    created_at: datetime
    is_diagnostic: bool = False


class PatientMedicationLedgerResponse(BaseModel):
    """Consolidated longitudinal medication ledger for a patient."""
    patient_id: str
    tenant_id: str
    total_events: int
    active_regimens_count: int
    events: List[MedicationEventResponse]
    is_diagnostic: bool = False
    statutory_disclaimer: str = (
        "Non-Device Clinical Decision Support. Medication event records are descriptive "
        "and do not constitute automated prescribing, dispensing, or ingestion verification. "
        "Intended solely for Registered Medical Practitioners (RMPs) under US FDA 520(o) "
        "and CDSCO Medical Device Rules 2017."
    )


class FieldMappingConfig(BaseModel):
    """Configuration mapping custom file column headers to canonical ledger fields."""
    patient_id_column: str = Field("patient_id", description="CSV column for Patient Identifier")
    medication_name_column: str = Field("medication_name", description="CSV column for Medication Name")
    event_type_column: str = Field("event_type", description="CSV column for Event Type / Action")
    effective_date_column: str = Field("effective_date", description="CSV column for Effective Timestamp")
    dose_column: Optional[str] = Field("dose", description="CSV column for Dosage Amount")
    dose_unit_column: Optional[str] = Field("dose_unit", description="CSV column for Dosage Unit")
    frequency_column: Optional[str] = Field("frequency", description="CSV column for Frequency / Sig")
    route_column: Optional[str] = Field("route", description="CSV column for Route")
    source_system_column: Optional[str] = Field("source_system", description="CSV column for Source System")
    brand_name_column: Optional[str] = Field("brand_name", description="CSV column for Brand Name")


class QuarantinedRecordResponse(BaseModel):
    """Quarantined row requiring human reconciliation."""
    quarantine_id: str
    job_id: str
    row_index: int
    patient_identifier: Optional[str] = None
    raw_payload: Dict[str, Any]
    reason_code: QuarantineReason
    diagnostic_message: str
    status: QuarantineStatus
    reconciled_by: Optional[str] = None
    reconciled_at: Optional[datetime] = None
    resolution_note: Optional[str] = None
    created_at: datetime


class ImportPreviewResponse(BaseModel):
    """Preview analysis returned prior to executing batch import."""
    filename: str
    file_hash_sha256: str
    detected_columns: List[str]
    suggested_mapping: FieldMappingConfig
    total_rows_detected: int
    valid_rows_count: int
    duplicate_rows_count: int
    quarantine_rows_count: int
    sample_valid_rows: List[Dict[str, Any]]
    sample_quarantine_rows: List[Dict[str, Any]]
    is_diagnostic: bool = False


class ImportExecuteRequest(BaseModel):
    """Payload to confirm and commit a previously analyzed batch import."""
    file_content_base64: Optional[str] = Field(None, description="Base64 encoded CSV / XLSX content")
    csv_text: Optional[str] = Field(None, description="Raw CSV plain text content")
    filename: str = Field(..., description="Original filename (e.g. clinic_meds_jan2026.csv)")
    idempotency_key: Optional[str] = Field(None, description="Unique client key or SHA-256 for idempotency")
    field_mapping: Optional[FieldMappingConfig] = Field(default_factory=FieldMappingConfig)


class ImportJobResponse(BaseModel):
    """Status summary of a batch import job."""
    job_id: str
    tenant_id: str
    filename: str
    file_hash_sha256: str
    idempotency_key: str
    status: ImportStatus
    total_rows: int
    imported_count: int
    duplicate_count: int
    quarantined_count: int
    quarantined_records: List[QuarantinedRecordResponse] = Field(default_factory=list)
    created_by: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_summary: Optional[str] = None
    is_diagnostic: bool = False


class ReconcileQuarantineRequest(BaseModel):
    """Payload to resolve a quarantined medication record."""
    action: str = Field(..., description="'RECONCILE' to re-ingest with corrected data, or 'DISMISS'")
    corrected_data: Optional[MedicationEventCreate] = Field(None, description="Corrected event payload")
    resolution_note: str = Field(..., min_length=5, description="Clinical or administrative justification")
