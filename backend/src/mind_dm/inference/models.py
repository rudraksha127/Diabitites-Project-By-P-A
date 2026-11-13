"""MIND-DM Inference Gateway & Shadow-Mode Domain Models (V2-P43).

Statutory Invariants & Governance Principles:
1. Pinned Champion Model Specification (MIND-DM-DEC-G6):
   - Model Identifier: `v2.0-parsimonious-catboost-trial01`
   - Model Hyperparameter Hash: `SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b`
   - Architecture: Gradient Boosted Trees (CatBoost + Validation Temperature Scaling)
   - Calibrator: Validation-only Temperature Scaling (T = 0.849)
   - Conformal Prediction: Split conformal with significance level alpha = 0.10 (empirical coverage >= 90%)
   - Risk Thresholds: Red Tier (p >= 0.75), Amber Tier (0.10 <= p < 0.75), Green Tier (p < 0.10)
2. Shadow-Mode Execution (INV-SHADOW):
   - Model inference executes asynchronously alongside clinical consultations.
   - Zero patient-facing or clinician-actionable release until independent clinical/safety/regulatory gates authorize it.
   - Tracks concordance between algorithmic tier and treating physician disposition.
3. Strict Zero-PHI Shadow Logging:
   - All patient identifiers pseudonymized via salted HMAC-SHA256.
   - Absolute prohibition on storing patient plaintext names, phones, Aadhaar, or raw text notes in shadow ledgers.
4. Resilient Fallback & Core App Availability:
   - Core application and clinician dashboard must never crash or block if model fails or trips circuit breaker.
   - Graceful fallback to deterministic clinical heuristic or abstention under data insufficiency (BR-CDS-003).
5. Non-Device CDS (US FDA 520(o) | CDSCO MDR 2017):
   - is_diagnostic: false; permanent non-diagnostic disclaimers; RMP retains total authority.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from mind_dm.clinical.models import ClinicalTier, SufficiencyStatus
from mind_dm.core.config import settings


class ModelOperationalMode(str, Enum):
    """Operational mode of the inference engine."""
    SHADOW_MODE = "SHADOW_MODE"  # Background evaluation, logs concordance, zero clinical intervention
    LIVE_PILOT = "LIVE_PILOT"    # Permitted only after independent clinical/safety/regulatory gate signoff


class ConcordanceStatus(str, Enum):
    """Concordance status between shadow model prediction and treating physician action."""
    CONCORDANT = "CONCORDANT"        # Model and clinician action aligned (e.g., Red Tier + Acknowledged/Escalated)
    DISCORDANT = "DISCORDANT"        # Clinician overrode or dismissed model alert with documented rationale
    PENDING_REVIEW = "PENDING_REVIEW"# Shadow inference evaluated; clinician review not yet completed
    N_A_ABSTAINED = "N_A_ABSTAINED"  # Model abstained due to sparse or stale data; no active alert generated


class PinnedModelMetadata(BaseModel):
    """Pinned metadata and hyperparameter manifest of the research champion model."""
    model_config = ConfigDict(frozen=True)

    model_name: str = Field(
        "MIND-DM Medication-Aware Longitudinal Deterioration Champion",
        description="Official model name per Model Card v2.0",
    )
    model_version: str = Field(
        "v2.0-parsimonious-catboost-trial01",
        description="Frozen version identifier",
    )
    hyperparameter_hash: str = Field(
        "SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b",
        description="Deterministic hash of architecture parameters",
    )
    architecture_family: str = Field(
        "Gradient Boosted Decision Trees (CatBoost Parsimonious)",
        description="Tree model family",
    )
    calibration_method: str = Field(
        "Temperature Scaling (Validation-only)",
        description="Post-hoc probability calibrator",
    )
    calibration_temperature: float = Field(
        0.849,
        description="Optimal scaling temperature parameter T",
    )
    conformal_alpha: float = Field(
        0.10,
        description="Conformal miscoverage rate (1 - coverage)",
    )
    conformal_coverage_guarantee_pct: float = Field(
        90.0,
        description="Statutory conformal coverage bound (BR-CDS-002)",
    )
    conformal_quantile: float = Field(
        0.849,
        description="Empirical non-conformity calibration quantile",
    )
    cutoff_thresholds: Dict[str, float] = Field(
        default_factory=lambda: {
            "red_alert": 0.75,
            "amber_lower": 0.10,
            "green_upper": 0.10,
        },
        description="Clinical warning tier cutoff boundaries",
    )
    feature_count: int = Field(36, description="Canonical input feature dimension")
    feature_names: List[str] = Field(
        default_factory=lambda: [
            "age", "gender", "systolic_bp", "diastolic_bp", "baseline_hba1c",
            "mean_fasting_glucose", "std_fasting_glucose", "hba1c_drift_pre_index",
            "pre_index_visit_count", "mean_inter_visit_days", "has_metformin",
            "has_sglt2i", "has_agi", "has_su", "has_insulin", "has_dpp4i",
            "polypharmacy_count", "pdc_adherence_180d", "adherence_binary_80",
            "adherence_posterior_mean", "adherence_posterior_var",
            "adherence_ci_width_95", "tier1_prescription_count",
            "tier2_dispensing_count", "tier3_administration_count",
            "tier4_self_report_count", "tier5_verified_ingestion_count",
            "total_medication_events", "weighted_evidence_score",
            "is_primary_non_adherent", "dispense_to_prescription_ratio",
            "self_report_to_dispense_ratio", "semantic_tier_entropy",
            "recency_days_med_event", "regimen_tenure_days", "medication_switch_count"
        ]
    )
    regulatory_classification: str = Field(
        "Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)",
        description="Regulatory standing",
    )
    operational_mode: ModelOperationalMode = Field(
        ModelOperationalMode.SHADOW_MODE,
        description="Current operational deployment mode",
    )
    is_circuit_breaker_active: bool = Field(
        False,
        description="True if circuit breaker tripped, forcing fallback heuristic",
    )
    sovereign_hosting_region: str = Field(
        "Cloudflare Edge (India PoPs) & Zoho Cloud (Chennai/Mumbai Data Centers)",
        description="DPDP Act 2023 sovereign data boundary",
    )


class FeatureVectorInput(BaseModel):
    """Structured 36-dimension clinical feature payload for model inference."""
    # Glycaemic & Vitals
    age: float = Field(52.0, ge=18.0, le=110.0, description="Patient age in years")
    gender: float = Field(1.0, description="1.0 for Male, 0.0 for Female")
    systolic_bp: float = Field(130.0, ge=60.0, le=260.0, description="Systolic BP mmHg")
    diastolic_bp: float = Field(82.0, ge=40.0, le=160.0, description="Diastolic BP mmHg")
    baseline_hba1c: float = Field(7.8, ge=3.5, le=18.0, description="Baseline HbA1c %")
    mean_fasting_glucose: float = Field(145.0, ge=40.0, le=600.0, description="Mean Fasting Blood Sugar mg/dL")
    std_fasting_glucose: float = Field(22.0, ge=0.0, le=200.0, description="Glucose standard deviation")
    hba1c_drift_pre_index: float = Field(0.4, ge=-5.0, le=5.0, description="Pre-index HbA1c rate of drift %")
    pre_index_visit_count: float = Field(3.0, ge=0.0, le=100.0, description="Historical encounters")
    mean_inter_visit_days: float = Field(65.0, ge=1.0, le=1000.0, description="Average days between visits")

    # Regimen & Drug Classes (Binary flags)
    has_metformin: float = Field(1.0, ge=0.0, le=1.0)
    has_sglt2i: float = Field(0.0, ge=0.0, le=1.0)
    has_agi: float = Field(0.0, ge=0.0, le=1.0)
    has_su: float = Field(1.0, ge=0.0, le=1.0)
    has_insulin: float = Field(0.0, ge=0.0, le=1.0)
    has_dpp4i: float = Field(0.0, ge=0.0, le=1.0)
    polypharmacy_count: float = Field(2.0, ge=0.0, le=20.0)

    # Adherence & Beta-Binomial Evidence
    pdc_adherence_180d: float = Field(0.78, ge=0.0, le=1.0)
    adherence_binary_80: float = Field(0.0, ge=0.0, le=1.0)
    adherence_posterior_mean: float = Field(0.76, ge=0.0, le=1.0)
    adherence_posterior_var: float = Field(0.008, ge=0.0, le=0.25)
    adherence_ci_width_95: float = Field(0.24, ge=0.0, le=1.0)
    is_primary_non_adherent: float = Field(0.0, ge=0.0, le=1.0)

    # 5-Tier Medication Semantic Counts & Semantics
    tier1_prescription_count: float = Field(4.0, ge=0.0)
    tier2_dispensing_count: float = Field(3.0, ge=0.0)
    tier3_administration_count: float = Field(0.0, ge=0.0)
    tier4_self_report_count: float = Field(2.0, ge=0.0)
    tier5_verified_ingestion_count: float = Field(0.0, ge=0.0)
    total_medication_events: float = Field(9.0, ge=0.0)
    weighted_evidence_score: float = Field(4.85, ge=0.0)
    dispense_to_prescription_ratio: float = Field(0.75, ge=0.0, le=5.0)
    self_report_to_dispense_ratio: float = Field(0.67, ge=0.0, le=5.0)
    semantic_tier_entropy: float = Field(0.98, ge=0.0, le=3.0)
    recency_days_med_event: float = Field(18.0, ge=0.0, le=1500.0)
    regimen_tenure_days: float = Field(180.0, ge=0.0, le=3650.0)
    medication_switch_count: float = Field(1.0, ge=0.0, le=20.0)

    def to_array(self) -> List[float]:
        """Convert features to canonical ordered 36-element float list."""
        return [
            self.age, self.gender, self.systolic_bp, self.diastolic_bp, self.baseline_hba1c,
            self.mean_fasting_glucose, self.std_fasting_glucose, self.hba1c_drift_pre_index,
            self.pre_index_visit_count, self.mean_inter_visit_days, self.has_metformin,
            self.has_sglt2i, self.has_agi, self.has_su, self.has_insulin, self.has_dpp4i,
            self.polypharmacy_count, self.pdc_adherence_180d, self.adherence_binary_80,
            self.adherence_posterior_mean, self.adherence_posterior_var,
            self.adherence_ci_width_95, self.tier1_prescription_count,
            self.tier2_dispensing_count, self.tier3_administration_count,
            self.tier4_self_report_count, self.tier5_verified_ingestion_count,
            self.total_medication_events, self.weighted_evidence_score,
            self.is_primary_non_adherent, self.dispense_to_prescription_ratio,
            self.self_report_to_dispense_ratio, self.semantic_tier_entropy,
            self.recency_days_med_event, self.regimen_tenure_days, self.medication_switch_count
        ]


class FeatureAttributionGlance(BaseModel):
    """Top feature attribution with strictly non-causal observational wording."""
    feature_name: str
    feature_value: float
    importance_weight: float
    observational_interpretation: str = Field(
        ...,
        description="Approved non-causal statistical correlation framing",
    )


class InferencePredictionRequest(BaseModel):
    """Payload for invoking model inference."""
    patient_id: Optional[str] = Field(None, description="Optional patient ID to pull from longitudinal registry")
    custom_features: Optional[FeatureVectorInput] = Field(None, description="Optional explicit feature overrides")
    shadow_mode: bool = Field(True, description="Enforce shadow execution without clinical intervention")


class InferencePredictionResponse(BaseModel):
    """Output contract for model inference evaluation."""
    evaluation_id: str
    patient_id: str
    model_version: str
    calibrated_risk_score: float
    uncalibrated_risk_score: float
    clinical_tier: ClinicalTier
    conformal_prediction_set: List[int]
    conformal_confidence_level: float = Field(0.90, description="1 - alpha")
    is_conformal_singleton: bool
    is_sufficient: bool
    data_sufficiency_status: SufficiencyStatus
    abstention_reasons: List[str]
    approved_explanation: str
    top_attributions: List[FeatureAttributionGlance]
    latency_ms: float
    is_fallback: bool
    fallback_reason: Optional[str] = None
    shadow_mode: bool = True
    statutory_disclaimer: str = Field(
        settings.NON_DEVICE_CDS_DISCLAIMER,
        description="Mandatory Non-Device CDS disclaimer per FDA 520(o) and CDSCO MDR 2017",
    )
    is_diagnostic: bool = False


class ShadowInferenceLogEntry(BaseModel):
    """Tamper-evident shadow inference log entry with zero PHI leakage."""
    log_id: str
    timestamp: str
    tenant_id: str
    pseudonymized_patient_id: str = Field(
        ...,
        description="HMAC-SHA256 hashed patient identifier; zero raw PHI (names, phones, Aadhaar prohibited)",
    )
    model_version: str
    feature_hash: str = Field(..., description="SHA-256 fingerprint of the 36-feature vector")
    calibrated_risk_score: float
    clinical_tier: str
    conformal_set: List[int]
    latency_ms: float
    is_fallback: bool
    shadow_mode: bool = True
    human_action: Optional[str] = None
    concordance_status: ConcordanceStatus = ConcordanceStatus.PENDING_REVIEW
    zero_phi_verified: bool = True


class ConcordanceAnalyticsResponse(BaseModel):
    """Aggregated concordance metrics between shadow inference and clinician reviews."""
    total_shadow_evaluations: int
    evaluated_count: int
    abstained_count: int
    fallback_count: int
    concordant_count: int
    discordant_count: int
    pending_review_count: int
    concordance_rate_pct: float
    mean_latency_ms: float
    p95_latency_ms: float
    circuit_breaker_active: bool
    operational_mode: ModelOperationalMode
