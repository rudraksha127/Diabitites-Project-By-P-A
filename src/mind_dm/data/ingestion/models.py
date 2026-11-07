"""MIND-DM: Ingestion Domain Models & Canonical Data Contracts.

Defines Pydantic v2 schemas for raw input payloads, canonical observations,
canonical medication events, decoupled timestamps, and quarantine records.

Enforces:
1. 5-tier medication semantics (Prescription -> Dispensing -> Administration -> Self-Report -> Verified Ingestion).
2. Decoupled 4-tier timestamps (effective, recorded, received, available).
3. Dual lab representation (raw verbatim string + canonical metric float).
4. Zero-loss quarantine logging with machine-readable error reasons.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator


class MedicationTier(str, Enum):
    """5-Tier Medication Semantic Hierarchy (PRD-REQ-002, ADR-005)."""
    TIER_1_PRESCRIPTION = "1_PRESCRIPTION"        # Physician clinical order / prescription
    TIER_2_DISPENSING = "2_DISPENSING"            # Pharmacy fulfillment / claim record
    TIER_3_ADMINISTRATION = "3_ADMINISTRATION"    # Clinician / nurse confirmed bedside administration
    TIER_4_SELF_REPORT = "4_SELF_REPORT"          # Patient diary or verbal recall of intake
    TIER_5_VERIFIED_INGESTION = "5_VERIFIED_INGESTION"  # Digital ingestion sensor / smart-cap telemetry


class ObservationType(str, Enum):
    """Supported canonical clinical observation types."""
    CGM_GLUCOSE = "CGM_GLUCOSE"
    LAB_HBA1C = "LAB_HBA1C"
    LAB_FPG = "LAB_FPG"
    LAB_PPG = "LAB_PPG"
    LAB_CREATININE = "LAB_CREATININE"
    LAB_CHOLESTEROL = "LAB_CHOLESTEROL"
    BP_SYSTOLIC = "BP_SYSTOLIC"
    BP_DIASTOLIC = "BP_DIASTOLIC"
    BMI = "BMI"


class QuarantineReasonCode(str, Enum):
    """Taxonomy of data rejection and quarantine reasons (zero silent drops)."""
    PHYSIOLOGICAL_OUT_OF_BOUNDS = "PHYSIOLOGICAL_OUT_OF_BOUNDS"
    UNRECOGNIZED_UNIT = "UNRECOGNIZED_UNIT"
    CORRUPTED_TIMESTAMP = "CORRUPTED_TIMESTAMP"
    QUALITATIVE_NON_NUMERIC = "QUALITATIVE_NON_NUMERIC"
    MISSING_MANDATORY_FIELD = "MISSING_MANDATORY_FIELD"
    SCHEMA_VIOLATION = "SCHEMA_VIOLATION"
    UNRESOLVED_VOCABULARY = "UNRESOLVED_VOCABULARY"
    DUPLICATE_PAYLOAD = "DUPLICATE_PAYLOAD"


class DecoupledTimestamps(BaseModel):
    """Decoupled 4-Tier Timestamps Model.
    
    Prevents time-travel leakage and enforces causality:
    effective_time <= recorded_time <= received_time <= available_time
    """
    model_config = ConfigDict(frozen=True, extra="forbid")

    effective_time: datetime = Field(..., description="Timestamp of physiological event or measurement")
    recorded_time: datetime = Field(..., description="Timestamp recorded by clinic/EHR/sensor")
    received_time: datetime = Field(..., description="Timestamp received at MIND-DM ingestion gateway")
    available_time: datetime = Field(..., description="Timestamp available for inference/clinician display")

    @field_validator("effective_time", "recorded_time", "received_time", "available_time", mode="before")
    @classmethod
    def ensure_tz_aware(cls, v: Any) -> datetime:
        if isinstance(v, str):
            dt = datetime.fromisoformat(v)
        elif isinstance(v, datetime):
            dt = v
        else:
            raise ValueError(f"Invalid timestamp format: {v}")
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    def validate_temporal_order(self) -> bool:
        """Verifies chronological order: effective <= recorded <= received <= available."""
        return (
            self.effective_time <= self.recorded_time
            and self.recorded_time <= self.received_time
            and self.received_time <= self.available_time
        )


class RawRecord(BaseModel):
    """Raw record payload extracted from source files prior to canonicalization."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    source_system: str = Field(..., description="Originating data source identifier (e.g. SHANGHAI_CGM, UCI_130, CLINIC_A)")
    source_file: str = Field(..., description="Relative or absolute file name of raw data file")
    source_row_index: int = Field(..., ge=0, description="Row index in original file")
    patient_identifier: str = Field(..., description="Pseudonymized patient key")
    raw_payload: Dict[str, Any] = Field(..., description="Exact key-value pairs from source line")


class CanonicalObservation(BaseModel):
    """Harmonized clinical observation adhering to Dual Representation invariant."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    observation_id: str = Field(..., description="Deterministic unique identifier (SHA-256 derived)")
    patient_id: str = Field(..., description="Pseudonymous patient key")
    loinc_code: Optional[str] = Field(None, description="Standard LOINC code (e.g. 2339-0, 4548-4)")
    observation_type: ObservationType = Field(..., description="Canonical clinical analyte type")
    timestamps: DecoupledTimestamps = Field(..., description="Decoupled 4-tier timestamps")
    raw_value: str = Field(..., description="Verbatim original recorded string from source")
    raw_unit: Optional[str] = Field(None, description="Verbatim original recorded unit")
    canonical_value: float = Field(..., description="Harmonized numerical float in standard metric unit")
    canonical_unit: str = Field(..., description="UCUM standardized clinical unit (e.g. mg/dL, %)")
    source_system: str = Field(..., description="Source system identifier")
    provenance_hash: str = Field(..., description="SHA-256 provenance hash of raw inputs")
    batch_id: str = Field(..., description="Ingestion batch identifier")


class CanonicalMedication(BaseModel):
    """Harmonized medication event strictly tagged with its tier in the 5-Tier Semantic Hierarchy."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    medication_event_id: str = Field(..., description="Deterministic unique identifier")
    patient_id: str = Field(..., description="Pseudonymous patient key")
    rxnorm_cui: Optional[str] = Field(None, description="Standard RxNorm Concept Unique Identifier")
    medication_name: str = Field(..., description="Canonical generic medication name")
    medication_tier: MedicationTier = Field(..., description="5-tier semantic hierarchy category")
    timestamps: DecoupledTimestamps = Field(..., description="Decoupled 4-tier timestamps")
    raw_dose: Optional[str] = Field(None, description="Verbatim source dosage string")
    canonical_dose: Optional[float] = Field(None, ge=0.0, description="Standardized metric dose")
    canonical_dose_unit: Optional[str] = Field(None, description="UCUM standard dose unit (e.g. mg, units)")
    frequency: Optional[str] = Field(None, description="Dosing regimen frequency (e.g. QD, BID, PRN)")
    source_system: str = Field(..., description="Source system identifier")
    provenance_hash: str = Field(..., description="SHA-256 provenance hash of raw inputs")
    batch_id: str = Field(..., description="Ingestion batch identifier")


class QuarantineRecord(BaseModel):
    """Record of invalid or unresolvable data quarantined with explicit diagnostic reason."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    quarantine_id: str = Field(..., description="Unique quarantine record identifier")
    patient_id: str = Field(..., description="Pseudonymous patient key")
    source_system: str = Field(..., description="Source system identifier")
    source_file: str = Field(..., description="Original raw file path")
    source_row_index: int = Field(..., ge=0, description="Source row index")
    reason_code: QuarantineReasonCode = Field(..., description="Machine-readable rejection reason")
    diagnostic_message: str = Field(..., description="Clinical / technical explanation of error")
    scrubbed_raw_data: Dict[str, Any] = Field(..., description="PII-scrubbed raw payload snippet for reconciliation")
    quarantine_timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    batch_id: str = Field(..., description="Ingestion batch identifier")


class BatchIngestionSummary(BaseModel):
    """Audit summary of an executed ingestion batch."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    batch_id: str = Field(..., description="Unique batch UUID")
    source_file: str = Field(..., description="Source file ingested")
    sha256_checksum: str = Field(..., description="Cryptographic SHA-256 checksum of ingested payload")
    total_records: int = Field(..., ge=0)
    canonical_observations_created: int = Field(..., ge=0)
    canonical_medications_created: int = Field(..., ge=0)
    quarantined_records_count: int = Field(..., ge=0)
    duplicate_records_skipped: int = Field(..., ge=0)
    status: Literal["COMMITTED", "ROLLED_BACK", "PARTIALLY_COMMITTED"] = Field("COMMITTED")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
