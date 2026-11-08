"""MIND-DM Patient Contribution PWA & Data Governance Models.

Defines schemas and invariants for patient self-reported vitals (SMBG, BP, Pulse, Weight),
Tier 4 medication adherence reporting, secure lab document uploads, and DPDP Act 2023
granular consent management.

Statutory Notice:
This module adheres strictly to US FDA Section 520(o) and CDSCO Medical Device Rules 2017.
Patient portal records are strictly informational and patient-reported. All records maintain
is_diagnostic: false and require clinician review before clinical decisions.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class GlucoseMealContext(str, Enum):
    """Contextual timing for capillary self-monitoring blood glucose (SMBG)."""
    FASTING = "FASTING"
    POST_PRANDIAL_2H = "POST_PRANDIAL_2H"
    RANDOM = "RANDOM"
    PRE_MEAL = "PRE_MEAL"
    BEDTIME = "BEDTIME"


class AdherenceStatus(str, Enum):
    """Tier 4 self-reported medication intake status."""
    TAKEN_AS_PRESCRIBED = "TAKEN_AS_PRESCRIBED"
    MISSED_DOSE = "MISSED_DOSE"
    MODIFIED_DOSE = "MODIFIED_DOSE"
    SIDE_EFFECT_SKIPPED = "SIDE_EFFECT_SKIPPED"


class DocumentType(str, Enum):
    """Categories of diagnostic documents uploaded by patients."""
    LAB_REPORT_PDF = "LAB_REPORT_PDF"
    PRESCRIPTION_SCAN = "PRESCRIPTION_SCAN"
    GLUCOSE_LOG_IMAGE = "GLUCOSE_LOG_IMAGE"
    OTHER_DOCUMENT = "OTHER_DOCUMENT"


class DocumentReviewStatus(str, Enum):
    """Clinical review state of patient-contributed documents."""
    PENDING_CLINICAL_REVIEW = "PENDING_CLINICAL_REVIEW"
    VERIFIED_BY_CLINICIAN = "VERIFIED_BY_CLINICIAN"
    DISMISSED_NOT_RELEVANT = "DISMISSED_NOT_RELEVANT"


class PatientVitalsReadingCreate(BaseModel):
    """Payload to record a patient-contributed measurement."""
    model_config = ConfigDict(extra="forbid")

    patient_id: str = Field(..., description="Target patient UUID")
    recorded_time: Optional[datetime] = Field(None, description="Observation time; defaults to UTC now")
    glucose_mg_dl: Optional[float] = Field(None, ge=20.0, le=800.0, description="Capillary blood glucose in mg/dL")
    meal_context: Optional[GlucoseMealContext] = Field(None, description="Meal context for SMBG measurement")
    systolic_bp: Optional[int] = Field(None, ge=50, le=280, description="Systolic blood pressure (mmHg)")
    diastolic_bp: Optional[int] = Field(None, ge=30, le=180, description="Diastolic blood pressure (mmHg)")
    pulse_bpm: Optional[int] = Field(None, ge=30, le=220, description="Pulse rate (beats per minute)")
    weight_kg: Optional[float] = Field(None, ge=20.0, le=300.0, description="Body weight (kg)")
    symptoms: Optional[str] = Field(None, max_length=500, description="Patient-reported symptoms or physical notes")

    @field_validator("recorded_time", mode="before")
    @classmethod
    def parse_datetime(cls, v: Any) -> Optional[datetime]:
        if v is None:
            return datetime.now(timezone.utc)
        if isinstance(v, str):
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
        elif isinstance(v, datetime):
            dt = v
        else:
            raise ValueError(f"Invalid timestamp: {v}")
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt


class PatientVitalsReadingResponse(BaseModel):
    """Output representation of patient-reported vital reading."""
    reading_id: str
    patient_id: str
    tenant_id: str
    recorded_time: str
    created_at: str
    glucose_mg_dl: Optional[float] = None
    meal_context: Optional[GlucoseMealContext] = None
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    pulse_bpm: Optional[int] = None
    weight_kg: Optional[float] = None
    symptoms: Optional[str] = None
    source: str = "PATIENT_REPORTED"
    is_certified_lab: bool = False
    review_status: DocumentReviewStatus = DocumentReviewStatus.PENDING_CLINICAL_REVIEW
    statutory_notice: str = (
        "Self-reported observation for informational tracking. "
        "Not a certified laboratory diagnostic. Pending treating clinician review."
    )


class PatientAdherenceLogCreate(BaseModel):
    """Payload to log a Tier 4 self-reported medication intake."""
    model_config = ConfigDict(extra="forbid")

    patient_id: str = Field(..., description="Target patient UUID")
    medication_name: str = Field(..., min_length=2, max_length=150, description="Name of prescribed medication")
    scheduled_time: Optional[datetime] = Field(None, description="Scheduled intake time; defaults to now")
    actual_taken_time: Optional[datetime] = Field(None, description="When dose was actually consumed")
    adherence_status: AdherenceStatus = Field(..., description="Intake compliance status")
    dose_taken_mg: Optional[float] = Field(None, ge=0.0, description="Amount taken in milligrams")
    reason_if_missed: Optional[str] = Field(None, max_length=300, description="Patient rationale if dose missed")
    side_effects_reported: Optional[str] = Field(None, max_length=300, description="Reported adverse symptoms")

    @field_validator("scheduled_time", "actual_taken_time", mode="before")
    @classmethod
    def parse_datetime(cls, v: Any) -> Optional[datetime]:
        if v is None:
            return None
        if isinstance(v, str):
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
        elif isinstance(v, datetime):
            dt = v
        else:
            raise ValueError(f"Invalid timestamp: {v}")
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt


class PatientAdherenceLogResponse(BaseModel):
    """Output representation of patient-reported medication adherence."""
    log_id: str
    patient_id: str
    tenant_id: str
    medication_name: str
    scheduled_time: str
    actual_taken_time: Optional[str] = None
    adherence_status: AdherenceStatus
    dose_taken_mg: Optional[float] = None
    reason_if_missed: Optional[str] = None
    side_effects_reported: Optional[str] = None
    evidence_tier: str = "4_SELF_REPORT"
    is_inferred_ingestion: bool = False  # Preserving invariant: self-report != verified biological ingestion
    created_at: str


class PatientDocumentUploadCreate(BaseModel):
    """Payload for patient document and lab report upload."""
    model_config = ConfigDict(extra="forbid")

    patient_id: str = Field(..., description="Target patient UUID")
    document_name: str = Field(..., min_length=3, max_length=200, description="Original filename")
    document_type: DocumentType = Field(..., description="Document classification")
    mime_type: str = Field(..., description="MIME type, e.g. application/pdf, image/jpeg, image/png")
    file_bytes_base64: str = Field(..., description="Base64 encoded file payload")
    lab_date: Optional[str] = Field(None, description="Report date indicated on document (YYYY-MM-DD)")
    notes: Optional[str] = Field(None, max_length=500, description="Patient notes or context")


class PatientDocumentResponse(BaseModel):
    """Metadata response for an uploaded patient report."""
    document_id: str
    patient_id: str
    tenant_id: str
    document_name: str
    document_type: DocumentType
    mime_type: str
    file_size_bytes: int
    sha256_checksum: str
    uploaded_at: str
    review_status: DocumentReviewStatus = DocumentReviewStatus.PENDING_CLINICAL_REVIEW
    clinical_notes: Optional[str] = None
    statutory_notice: str = (
        "Patient-uploaded document stored securely in sovereign Indian cloud vault. "
        "Requires clinician verification prior to clinical EHR incorporation."
    )


class DpdpConsentPreferences(BaseModel):
    """DPDP Act 2023 Granular Consent Specification."""
    purpose_a_direct_care: bool = Field(True, description="Direct clinical care & outpatient record keeping (Mandatory)")
    purpose_b_testing_reminders: bool = Field(True, description="Automated testing & visit alerts via SMS/WhatsApp")
    purpose_c_research_anonymized: bool = Field(False, description="De-identified research cohort contribution")
    caregiver_access_permitted: bool = Field(False, description="Designated family caregiver viewing access")
    caregiver_name: Optional[str] = Field(None, description="Authorized caregiver name")
    caregiver_phone_masked: Optional[str] = Field(None, description="Masked caregiver phone")
    last_updated_at: str
    notice: str = "Consent may be withdrawn or modified at any time under DPDP Act 2023 Section 6."


class UpdateConsentRequest(BaseModel):
    """Payload to update patient DPDP consent preferences."""
    model_config = ConfigDict(extra="forbid")

    purpose_b_testing_reminders: bool
    purpose_c_research_anonymized: bool
    caregiver_access_permitted: bool = False
    caregiver_name: Optional[str] = None
    caregiver_phone_e164: Optional[str] = None


class ActivePrescriptionView(BaseModel):
    """Patient-safe read-only view of clinician-prescribed medication."""
    medication_name: str
    dosage: str
    frequency: str
    route: str = "ORAL"
    prescribed_by: str
    instructions: Optional[str] = None
    is_active: bool = True


class PatientPortalOverviewResponse(BaseModel):
    """Sub-second consolidated overview for the responsive PWA."""
    patient_id: str
    tenant_id: str
    full_name: str
    uhid: str
    age: int
    gender: str
    primary_diabetologist: str
    recent_readings: List[PatientVitalsReadingResponse] = Field(default_factory=list)
    active_prescriptions: List[ActivePrescriptionView] = Field(default_factory=list)
    recent_adherence_logs: List[PatientAdherenceLogResponse] = Field(default_factory=list)
    recent_documents: List[PatientDocumentResponse] = Field(default_factory=list)
    consent_preferences: DpdpConsentPreferences
    upcoming_followup: Optional[str] = None
    statutory_disclaimer: str = (
        "MIND-DM Patient Portal is an informational companion for personal tracking and "
        "communication with your doctor. It does NOT provide diagnosis, emergency triaging, "
        "or treatment changes. If you experience acute symptoms (e.g. chest pain, extreme dizziness, "
        "loss of consciousness), seek immediate emergency medical care."
    )
