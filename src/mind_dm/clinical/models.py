"""MIND-DM Clinical Dashboard, Review Queue & Pre-Visit Summary Data Models.

Statutory Invariants & Acceptance Gates:
1. Non-Device CDS (US FDA 520(o) | CDSCO Medical Device Rules 2017):
   All models permanently assert is_diagnostic: false and carry statutory disclaimers.
   Registered Medical Practitioners (RMPs) retain 100% clinical authority.
2. Approved Non-Diagnostic Language:
   Reasons and risk drivers describe statistical associations without claiming causality.
   Forbidden causal terms (e.g., caused, due to, resulted in) are strictly rejected.
3. Minimum Data Sufficiency & Freshness (BR-CDS-003):
   Explicit statuses for evaluated, qualified, abstained (sparse/stale), and unrecorded data.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from mind_dm.core.config import settings


class ReviewQueuePriority(str, Enum):
    """Triage priority for outpatient consultation review queue."""
    HIGH_PRIORITY_REVIEW = "HIGH_PRIORITY_REVIEW"            # Red Tier / Imminent Glycemic Drift
    ELEVATED_CARE_COORDINATION = "ELEVATED_CARE_COORDINATION"# Amber Tier / Refill Gap / Lifestyle
    ROUTINE_MONITORING = "ROUTINE_MONITORING"                # Green Tier / Stable Glycemic Control
    DATA_SUFFICIENCY_DEFICIT = "DATA_SUFFICIENCY_DEFICIT"    # Abstained / Sparse or Stale Data
    UNEVALUATED_NEW_PATIENT = "UNEVALUATED_NEW_PATIENT"      # No prior labs / Fresh Intake


class ClinicalTier(str, Enum):
    """Clinical risk tier conforming to POL-CLIN-001."""
    GREEN = "GREEN"          # Calibrated probability < 0.10
    AMBER = "AMBER"          # Calibrated probability 0.10 <= p < 0.75
    RED = "RED"              # Calibrated probability >= 0.75
    ABSTAINED = "ABSTAINED"  # Insufficient or stale data (BR-CDS-003)
    NO_DATA = "NO_DATA"      # No prior encounters logged


class DataFreshnessCategory(str, Enum):
    """Freshness categorization for outpatient trajectory data."""
    FRESH_UNDER_90D = "FRESH_UNDER_90D"       # < 90 days: Optimal outpatient recency
    MODERATE_90_180D = "MODERATE_90_180D"     # 90 to 180 days: Routine follow-up window
    STALE_OVER_180D = "STALE_OVER_180D"       # > 180 days: Due for repeat panel
    CRITICAL_STALE = "CRITICAL_STALE"         # > 540 days: Model abstains (BR-CDS-003)
    NO_RECORDS = "NO_RECORDS"                 # No historical laboratory observations


class SufficiencyStatus(str, Enum):
    """Longitudinal data sufficiency status under BR-CDS-003."""
    SUFFICIENT = "SUFFICIENT"
    SPARSE_DATA = "SPARSE_DATA"                       # < 2 visits
    STALE_DATA = "STALE_DATA"                         # Recency > 540 days (18 months)
    INSUFFICIENT_SPAN = "INSUFFICIENT_SPAN"           # History span < 60 days
    MISSING_BASELINE_HBA1C = "MISSING_BASELINE_HBA1C" # Baseline HbA1c missing
    NO_DATA = "NO_DATA"                               # Zero prior encounters


class QueueItemStatus(str, Enum):
    """Operational workflow status of a patient in today's clinic roster."""
    SCHEDULED = "SCHEDULED"
    CHECKED_IN = "CHECKED_IN"
    IN_WAITING_ROOM = "IN_WAITING_ROOM"
    IN_CONSULTATION = "IN_CONSULTATION"
    COMPLETED = "COMPLETED"


class QueueItem(BaseModel):
    """Patient consultation item in the prioritized clinician review queue."""
    queue_id: str = Field(..., description="Unique queue entry identifier")
    patient_id: str = Field(..., description="Unique patient UUID")
    tenant_id: str = Field(..., description="Clinic organization tenant")
    uhid: str = Field(..., description="Unique Hospital Identification number")
    full_name: str = Field(..., description="Patient legal name")
    year_of_birth: int = Field(..., description="Year of birth")
    age: int = Field(..., description="Computed patient age")
    biological_sex: str = Field(..., description="MALE, FEMALE, or OTHER")
    phone_masked: str = Field(..., description="Masked phone e.g. +91 98*** **410")
    appointment_time: str = Field(..., description="Scheduled appointment or check-in ISO time")
    queue_status: QueueItemStatus = Field(QueueItemStatus.CHECKED_IN, description="Operational status")
    
    # Clinical Triage & Non-Device CDS State
    priority: ReviewQueuePriority = Field(..., description="Calculated queue priority")
    clinical_tier: ClinicalTier = Field(..., description="Clinical risk tier")
    calibrated_risk_score: Optional[float] = Field(None, description="Temperature-calibrated risk probability (0.0 to 1.0)")
    is_calibrated: bool = Field(True, description="Statutory assertion that risk is empirically calibrated")
    is_diagnostic: bool = Field(False, description="Permanent statutory non-diagnostic assertion")
    
    # Longitudinal Data Quality & Freshness
    freshness_days: Optional[float] = Field(None, description="Days elapsed since most recent lab observation")
    freshness_category: DataFreshnessCategory = Field(..., description="Categorized temporal recency")
    data_sufficiency_status: SufficiencyStatus = Field(..., description="Sufficiency determination (BR-CDS-003)")
    abstention_reason: Optional[str] = Field(None, description="Machine-readable abstention code if suppressed")
    
    # Approved Non-Diagnostic Language Explanation
    approved_clinical_reason: str = Field(
        ...,
        description="Plain-language justification using approved non-causal clinical terminology",
    )
    recommended_pathway: str = Field(
        ...,
        description="Actionable next step for RMP or Care Coordinator",
    )
    
    # Quick Clinical Snapshot
    last_hba1c: Optional[float] = Field(None, description="Most recent HbA1c (%)")
    last_egfr: Optional[float] = Field(None, description="Most recent eGFR (mL/min/1.73m²)")
    last_bp: Optional[str] = Field(None, description="Most recent Blood Pressure (e.g. 138/84)")
    active_medications_count: int = Field(0, description="Count of currently active regimens")
    has_quarantine_items: bool = Field(False, description="Whether patient has unresolved quarantined records")


class ReviewQueueSummary(BaseModel):
    """Aggregate statistics for the clinician review queue."""
    total_in_queue: int = 0
    high_priority_count: int = 0
    elevated_coordination_count: int = 0
    routine_monitoring_count: int = 0
    data_deficit_count: int = 0
    completed_count: int = 0


class ReviewQueueResponse(BaseModel):
    """Envelope response for the outpatient review queue."""
    tenant_id: str
    generated_at: str
    summary: ReviewQueueSummary
    items: List[QueueItem]
    regulatory_classification: str = Field(
        "Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)",
        description="Statutory exemption classification",
    )
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class TrajectoryGlance(BaseModel):
    """Glanceable longitudinal metrics for the 30-second pre-visit summary."""
    latest_hba1c: Optional[float] = None
    baseline_hba1c: Optional[float] = None
    hba1c_delta: Optional[float] = None
    latest_hba1c_date: Optional[str] = None
    latest_egfr: Optional[float] = None
    latest_egfr_date: Optional[str] = None
    egfr_slope_24m: Optional[float] = None
    latest_bp: Optional[str] = None
    mean_sbp_90d: Optional[float] = None
    adherence_pdc_180d: Optional[float] = None
    adherence_gap_detected: bool = False
    freshness_category: DataFreshnessCategory = DataFreshnessCategory.NO_RECORDS


class CdsDisposition(BaseModel):
    """Clinical Decision Support disposition for the pre-visit summary."""
    delivery_status: str = Field(..., description="EVALUATED, QUALIFIED_UNCERTAIN, ABSTAINED, or NO_DATA")
    clinical_tier: ClinicalTier = Field(..., description="Clinical risk tier")
    calibrated_risk_score: Optional[float] = Field(None, description="Calibrated risk probability")
    conformal_prediction_set: List[int] = Field(default_factory=list, description="Conformal prediction set {0}, {1}, or {0, 1}")
    conformal_confidence_level: float = Field(0.90, description="1 - alpha")
    coverage_guarantee: str = Field("90% Empirical Coverage (Split Conformal)", description="Statistical guarantee")
    is_sufficient: bool = Field(..., description="Whether data meets BR-CDS-003")
    abstention_reasons: List[str] = Field(default_factory=list, description="Machine-readable abstention reasons")
    approved_reasons: List[str] = Field(default_factory=list, description="Approved non-causal plain-language drivers")
    actionable_checklist: List[str] = Field(default_factory=list, description="Recommended clinical considerations")
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_watermark: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class ActiveMedicationSummary(BaseModel):
    """Summary of an active medication regimen from the 5-tier ledger."""
    drug_concept_id: str
    brand_or_molecule_name: str
    dosage_and_frequency: str
    evidence_tier: str
    is_inferred_ingestion: bool
    start_date: str
    days_of_supply: Optional[int] = None


class RecentLabSummary(BaseModel):
    """Summary of a recent laboratory observation with provenance."""
    observation_id: str
    test_name: str
    canonical_value: float
    canonical_unit: str
    effective_time: str
    recorded_time: str
    lab_facility_name: str
    is_abnormal: bool


class PreVisitSummary(BaseModel):
    """Comprehensive 30-Second Pre-Consultation Summary."""
    patient_id: str
    tenant_id: str
    uhid: str
    full_name: str
    age: int
    biological_sex: str
    phone_masked: str
    abha_id: Optional[str] = None
    primary_diabetologist: str
    generated_at: str
    
    # Core Components
    trajectory_glance: TrajectoryGlance
    cds_disposition: CdsDisposition
    active_regimens: List[ActiveMedicationSummary]
    recent_labs: List[RecentLabSummary]
    has_quarantine_records: bool = False
    
    # Statutory Non-Device CDS Watermark
    regulatory_classification: str = Field(
        "Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)",
        description="Statutory exemption classification",
    )
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class CdsEvaluateRequest(BaseModel):
    """Request payload for formal CDS evaluation (POL-CDS-01)."""
    patient_id: str = Field(..., description="Target patient UUID")
    force_reevaluation: bool = Field(False, description="Force recomputation ignoring caches")


class CdsEvaluateResponse(BaseModel):
    """Formal CDS evaluation response matching frozen API contract."""
    evaluation_id: str
    patient_id: str
    tenant_id: str
    evaluated_at: str
    delivery_status: str
    clinical_tier: ClinicalTier
    calibrated_risk_score: Optional[float] = None
    conformal_prediction_set: List[int] = Field(default_factory=list)
    conformal_confidence_level: float = 0.90
    data_freshness_days: Optional[float] = None
    data_sufficiency_status: SufficiencyStatus
    approved_explanation: str
    actionable_pathway: str
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_watermark: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class CdsAcknowledgeRequest(BaseModel):
    """Request payload for acknowledging or overriding a CDS warning card."""
    disposition: str = Field(..., description="'ACKNOWLEDGED' or 'OVERRIDDEN'")
    clinical_rationale: Optional[str] = Field(
        None,
        description="Mandatory justification when overriding alert (> 5 chars)",
    )


class CdsAcknowledgeResponse(BaseModel):
    """Confirmation payload for alert acknowledgment."""
    warning_id: str
    status: str
    acknowledged_by: str
    timestamp: str
    audit_id: str


# ---------------------------------------------------------------------------
# Clinical Review, Followup & Audit Models (V2-P41)
# ---------------------------------------------------------------------------

class ClinicalReviewDisposition(str, Enum):
    """Permitted clinical disposition actions under NMC ethics and CDSCO guidelines."""
    ACKNOWLEDGED = "ACKNOWLEDGED"
    DEFERRED = "DEFERRED"
    DISMISSED = "DISMISSED"
    OVERRIDDEN = "OVERRIDDEN"


class ClinicalReviewStatus(str, Enum):
    """Lifecycle states for clinical review and consultation encounters."""
    PENDING_REVIEW = "PENDING_REVIEW"
    COMPLETED = "COMPLETED"
    DEFERRED_PENDING_LABS = "DEFERRED_PENDING_LABS"
    DISMISSED = "DISMISSED"
    OVERRIDDEN = "OVERRIDDEN"


class FollowupInterval(str, Enum):
    """Clinical recall and follow-up consultation timeframes."""
    WEEKS_2 = "WEEKS_2"
    MONTH_1 = "MONTH_1"
    MONTHS_3 = "MONTHS_3"
    MONTHS_6 = "MONTHS_6"
    ROUTINE_ANNUAL = "ROUTINE_ANNUAL"
    AS_NEEDED_PRN = "AS_NEEDED_PRN"


class FollowupActionItem(str, Enum):
    """Evidence-based clinical follow-up actions and orders."""
    ORDER_REPEAT_HBA1C = "ORDER_REPEAT_HBA1C"
    ORDER_RENAL_PROFILE = "ORDER_RENAL_PROFILE"
    ORDER_LIPID_PANEL = "ORDER_LIPID_PANEL"
    MEDICATION_ADHERENCE_COUNSELING = "MEDICATION_ADHERENCE_COUNSELING"
    DIETITIAN_NUTRITION_REFERRAL = "DIETITIAN_NUTRITION_REFERRAL"
    OPHTHALMOLOGY_FUNDUS_EXAM = "OPHTHALMOLOGY_FUNDUS_EXAM"
    DIABETIC_FOOT_ASSESSMENT = "DIABETIC_FOOT_ASSESSMENT"
    HOME_GLUCOSE_MONITORING_SMBG = "HOME_GLUCOSE_MONITORING_SMBG"
    LIFESTYLE_EXERCISE_GUIDANCE = "LIFESTYLE_EXERCISE_GUIDANCE"


class ModelOutputSnapshot(BaseModel):
    """Immutable snapshot of algorithmic inference context at review time.
    
    Guarantees strict separation between algorithmic prediction and human clinical action.
    """
    evaluation_id: str
    model_version: str = "v2.0-parsimonious-champion"
    clinical_tier: ClinicalTier
    calibrated_risk_score: Optional[float] = None
    conformal_prediction_set: List[int] = Field(default_factory=list)
    conformal_confidence_level: float = 0.90
    data_sufficiency_status: SufficiencyStatus
    approved_explanation: str
    recommended_pathway: str
    evaluated_at: str
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class HumanClinicalAction(BaseModel):
    """Human Registered Medical Practitioner (RMP) clinical decision and orders.
    
    Preserves physician autonomy and accountability under NMC regulations 2023.
    """
    disposition: ClinicalReviewDisposition
    clinician_id: str
    clinician_name: str
    clinician_registration_no: Optional[str] = None
    clinical_rationale: Optional[str] = Field(
        None,
        description="Mandatory justification when overriding or dismissing alert (min 10 chars)",
    )
    clinical_impression_notes: Optional[str] = Field(
        None,
        max_length=4000,
        description="Physician impression, consultation notes, or counseling documentation",
    )
    followup_interval: FollowupInterval = FollowupInterval.MONTHS_3
    followup_actions: List[FollowupActionItem] = Field(default_factory=list)
    recorded_at: str
    client_ip: Optional[str] = None


class ClinicalReviewRecord(BaseModel):
    """Complete audited clinical review record preserving model vs human duality."""
    review_id: str
    tenant_id: str
    patient_id: str
    status: ClinicalReviewStatus
    model_snapshot: ModelOutputSnapshot
    human_action: HumanClinicalAction
    provenance_hash: str
    audit_id: str
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_watermark: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class RecordReviewDispositionRequest(BaseModel):
    """Request payload for recording a clinician disposition and follow-up plan."""
    patient_id: str = Field(..., description="Target patient UUID")
    evaluation_id: Optional[str] = Field(None, description="Referenced CDS evaluation ID")
    disposition: ClinicalReviewDisposition = Field(..., description="Clinical action taken")
    clinical_rationale: Optional[str] = Field(
        None,
        description="Mandatory clinical rationale when disposition is OVERRIDDEN or DISMISSED (>=10 chars)",
    )
    clinical_impression_notes: Optional[str] = Field(
        None,
        max_length=4000,
        description="Consultation notes and clinical impressions",
    )
    followup_interval: FollowupInterval = Field(
        FollowupInterval.MONTHS_3,
        description="Recommended interval for next follow-up consult",
    )
    followup_actions: List[FollowupActionItem] = Field(
        default_factory=list,
        description="Structured clinical action items and lab orders",
    )


class ClinicalReviewResponse(BaseModel):
    """Response envelope for clinical review recording."""
    review: ClinicalReviewRecord
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)


class ClinicalReviewExportReport(BaseModel):
    """Official clinical consultation and review export report."""
    report_id: str
    tenant_id: str
    patient_id: str
    uhid: str
    full_name: str
    review_id: str
    status: ClinicalReviewStatus
    model_snapshot: ModelOutputSnapshot
    human_action: HumanClinicalAction
    generated_at: str
    signoff_statement: str = Field(
        "I certify as the Registered Medical Practitioner (RMP) that I have independently "
        "reviewed the patient's longitudinal clinical records and determined the care plan. "
        "MIND-DM functioned solely as a non-diagnostic decision support aid under MDR 2017.",
        description="Statutory RMP ethical sign-off statement",
    )
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic assertion")
    statutory_disclaimer: str = Field(settings.NON_DEVICE_CDS_DISCLAIMER)

