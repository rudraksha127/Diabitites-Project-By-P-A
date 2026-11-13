"""MIND-DM Patient Registry, Encounters, and Longitudinal Record Models.

Defines schemas and invariants for patient demographics, source identifiers,
duplicate matching, deterministic human-confirmed merge, wrong-patient correction,
and longitudinal event timelines with 4-tier decoupled timestamps and source provenance.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BiologicalSex(str, Enum):
    M = "M"
    F = "F"
    O = "O"


class PatientStatus(str, Enum):
    ACTIVE = "ACTIVE"
    MERGED = "MERGED"
    INACTIVE = "INACTIVE"
    DISSOCIATED_CLINICAL_ARCHIVE = "DISSOCIATED_CLINICAL_ARCHIVE"


class DuplicateMatchType(str, Enum):
    DETERMINISTIC_PHONE_YOB = "DETERMINISTIC_PHONE_YOB"
    PROBABILISTIC_NAME_AGE = "PROBABILISTIC_NAME_AGE"


class DuplicateStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    MERGED = "MERGED"
    DISMISSED = "DISMISSED"


class EncounterType(str, Enum):
    AMBULATORY = "AMBULATORY"
    TELECONSULTATION = "TELECONSULTATION"
    ACUTE_EVALUATION = "ACUTE_EVALUATION"


class EncounterStatus(str, Enum):
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    FINALIZED = "FINALIZED"
    AMENDED = "AMENDED"


class EventType(str, Enum):
    LAB_OBSERVATION = "LAB_OBSERVATION"
    VITAL_SIGN = "VITAL_SIGN"
    MEDICATION_EVENT = "MEDICATION_EVENT"
    ENCOUNTER_NOTE = "ENCOUNTER_NOTE"


class FreshnessStatus(str, Enum):
    CURRENT = "CURRENT"          # < 90 days
    MODERATE = "MODERATE"        # 90 - 180 days
    STALE = "STALE"              # > 180 days


class VitalsDto(BaseModel):
    """Clinical vital signs recorded during encounter or intake."""
    systolic_bp: Optional[int] = Field(None, ge=40, le=300, description="Systolic Blood Pressure (mmHg)")
    diastolic_bp: Optional[int] = Field(None, ge=30, le=200, description="Diastolic Blood Pressure (mmHg)")
    pulse: Optional[int] = Field(None, ge=30, le=250, description="Pulse Rate (bpm)")
    bmi: Optional[float] = Field(None, ge=10.0, le=80.0, description="Body Mass Index (kg/m2)")
    weight_kg: Optional[float] = Field(None, ge=15.0, le=300.0, description="Body Weight (kg)")


class PatientCreate(BaseModel):
    """Schema for registering a new patient."""
    full_name: str = Field(..., min_length=2, max_length=150, description="Patient's legal full name")
    year_of_birth: int = Field(..., ge=1900, le=2026, description="Year of birth")
    biological_sex: BiologicalSex = Field(..., description="Biological sex (M/F/O)")
    phone_e164: str = Field(..., description="Indian or International E.164 phone number, e.g. +919876543210")
    uhid: Optional[str] = Field(None, description="Universal Hospital Identifier / MRN")
    abha_id: Optional[str] = Field(None, description="Ayushman Bharat Health Account (ABHA) address")
    primary_diabetologist: Optional[str] = Field(None, description="Assigned clinician RMP name")


class PatientResponse(BaseModel):
    """Schema for returning patient profile."""
    id: str
    tenant_id: str
    full_name: str
    name: Optional[str] = None
    year_of_birth: int
    age: Optional[int] = None
    biological_sex: BiologicalSex
    gender: Optional[str] = None
    phone_masked: str
    phone_hash: str
    uhid: str
    abha_id: Optional[str] = None
    primary_diabetologist: str
    status: PatientStatus
    merged_into_id: Optional[str] = None
    created_at: str
    updated_at: str

    def model_post_init(self, __context: Any) -> None:
        if self.name is None:
            self.name = self.full_name
        if self.gender is None:
            self.gender = self.biological_sex.value
        if self.age is None:
            self.age = max(0, 2026 - self.year_of_birth)


class DuplicateCandidateResponse(BaseModel):
    """Duplicate candidate pair requiring human clinical/administrative review."""
    candidate_id: str
    tenant_id: str
    patient_a: PatientResponse
    patient_b: PatientResponse
    match_type: DuplicateMatchType
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    status: DuplicateStatus
    detected_at: str


class MergeRequest(BaseModel):
    """Request payload to merge two duplicate patient records."""
    source_patient_id: str = Field(..., description="Patient record to be merged and deactivated")
    target_patient_id: str = Field(..., description="Primary patient record retaining active status")
    reason: str = Field(..., min_length=5, description="Auditable justification for merging records")


class MergeResponse(BaseModel):
    """Confirmation of human-confirmed patient merge."""
    merge_id: str
    tenant_id: str
    source_patient_id: str
    target_patient_id: str
    merged_by: str
    merged_at: str
    audit_id: str
    status: str = "MERGED"


class UnmergeRequest(BaseModel):
    """Request payload for safe, auditable wrong-patient correction / unmerge."""
    merged_patient_id: str = Field(..., description="Patient record currently in MERGED status to be restored")
    reason: str = Field(..., min_length=5, description="Clinical justification for reversing merge")


class UnmergeResponse(BaseModel):
    """Confirmation of patient unmerge correction."""
    unmerge_id: str
    tenant_id: str
    restored_patient_id: str
    unmerged_by: str
    unmerged_at: str
    audit_id: str
    status: str = "RESTORED_ACTIVE"


class ReassignEncounterRequest(BaseModel):
    """Request payload for wrong-patient encounter reassignment."""
    target_patient_id: str = Field(..., description="Correct patient ID to assign this encounter to")
    reason: str = Field(..., min_length=5, description="Clinical justification for transferring encounter")


class ReassignEncounterResponse(BaseModel):
    """Confirmation of encounter transfer."""
    encounter_id: str
    from_patient_id: str
    to_patient_id: str
    reassigned_by: str
    reassigned_at: str
    audit_id: str
    status: str = "REASSIGNED"


class EncounterCreate(BaseModel):
    """Schema for documenting a clinical consultation encounter."""
    encounter_type: EncounterType = Field(default=EncounterType.AMBULATORY)
    encounter_date: str = Field(..., description="ISO 8601 date, e.g. 2026-11-07")
    clinical_impression: Optional[str] = Field(None, max_length=500)
    clinical_notes: Optional[str] = Field(None, max_length=5000)
    vitals: Optional[VitalsDto] = None


class EncounterResponse(BaseModel):
    """Schema for consultation encounter details."""
    id: str
    tenant_id: str
    patient_id: str
    clinician_id: str
    clinician_name: str
    encounter_type: EncounterType
    encounter_date: str
    status: EncounterStatus
    clinical_impression: Optional[str] = None
    clinical_notes: Optional[str] = None
    vitals: Optional[VitalsDto] = None
    is_signed: bool = False
    signed_by: Optional[str] = None
    signed_at: Optional[str] = None


class TimelineEventResponse(BaseModel):
    """Schema for individual row in the longitudinal patient timeline.
    
    Inviolable Acceptance Gate:
    Every timeline row strictly shows certified source lab provenance, original
    vs canonical values, 4-tier decoupled timestamps, and freshness context.
    """
    event_id: str
    patient_id: str
    event_type: EventType
    observation_code: str = Field(..., description="Standardized LOINC / RxNorm code")
    observation_name: str = Field(..., description="Human-readable concept name")
    raw_value: str = Field(..., description="Original raw value string from source report")
    raw_unit: str = Field(..., description="Original raw unit from source report")
    canonical_value: float = Field(..., description="Normalized canonical value in SI unit")
    canonical_unit: str = Field(..., description="Standardized SI unit")
    source_system: str = Field(..., description="Originating LIMS / EHR / CSV system")
    source_lab_name: str = Field(..., description="Accredited laboratory facility name")
    source_artifact_sha256: str = Field(..., description="Cryptographic hash of originating source file")
    effective_time: str = Field(..., description="Biological specimen draw / measurement timestamp")
    recorded_time: str = Field(..., description="Laboratory certification timestamp")
    received_time: str = Field(..., description="System ingestion timestamp")
    available_time: str = Field(..., description="Clinician availability timestamp")
    days_since_observation: int = Field(..., ge=0, description="Freshness delta in days from observation")
    freshness_status: FreshnessStatus
    is_out_of_bounds: bool = Field(default=False, description="Flag indicating biological boundary alert")


class PatientTimelineResponse(BaseModel):
    """Complete longitudinal timeline response envelope with statutory disclaimers."""
    patient_id: str
    uhid: str
    full_name: str
    total_events: int
    events: List[TimelineEventResponse]
    is_diagnostic_device: bool = False
    disclaimer: str = (
        "Non-Device Clinical Decision Support. All historical values trace to source "
        "laboratory artifacts. Registered Medical Practitioner retains final clinical judgment."
    )
