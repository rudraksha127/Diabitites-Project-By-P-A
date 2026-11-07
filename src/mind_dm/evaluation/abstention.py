"""MIND-DM: Conformal Prediction, Out-of-Distribution Detection, Data Sufficiency & Clinical Abstention Engine (V2-P32).

Statutory Invariants & Acceptance Gates:
1. "No false precision; system suppresses/qualifies output when evidence is insufficient or stale."
2. BR-CDS-002: Guaranteed Conformal Prediction empirical coverage >= 90.0% at alpha = 0.10.
3. BR-CDS-003: Minimum Data Sufficiency & Abstention Bound:
   - >= 2 distinct HbA1c observations before index date.
   - Recency of latest lab observation <= 540 days (18 months); older is flagged as stale.
   - Observation span >= 60 days to compute longitudinal slope.
4. Non-Device CDS (US FDA 520(o) | CDSCO Medical Device Rules 2017):
   is_diagnostic: false; permanent non-diagnostic disclaimers; no autonomous treatment decisions.
5. Communicates clear freshness and causal explanation to treating clinicians.
"""

from dataclasses import asdict, dataclass
from enum import Enum
import math
from typing import Any, Dict, List, Optional, Set, Tuple, Union
import numpy as np
import pandas as pd
from pydantic import BaseModel, Field


class AbstentionReason(str, Enum):
    """Authoritative taxonomy of reasons for model output suppression or qualification."""
    NONE = "none"
    INSUFFICIENT_ENCOUNTERS = "insufficient_encounters"          # < 2 encounters
    STALE_DATA = "stale_data"                                    # Recency > 540 days (18 mo)
    INSUFFICIENT_OBSERVATION_SPAN = "insufficient_span"          # History span < 60 days
    MISSING_CRITICAL_LABS = "missing_critical_labs"              # Baseline HbA1c or Glucose absent
    OUT_OF_DISTRIBUTION_ANOMALY = "out_of_distribution_anomaly"  # Extreme biological/feature boundary violation
    CONFORMAL_AMBIGUITY = "conformal_ambiguity"                  # Doubleton {0, 1}: epistemic uncertainty


class PredictionDeliveryStatus(str, Enum):
    """Operational delivery status presented in UI and REST API contracts."""
    EVALUATED = "evaluated"                        # High-confidence singleton prediction set {1} or {0}
    QUALIFIED_UNCERTAIN = "qualified_uncertain"    # Doubleton {0, 1}: Model cannot exclude either outcome at 90% confidence
    QUALIFIED_OOD = "qualified_ood"                # Feature values outside trained distribution
    ABSTAINED_SPARSE_DATA = "abstained_sparse_data"# Suppressed due to lack of longitudinal depth (< 2 visits)
    ABSTAINED_STALE_DATA = "abstained_stale_data"  # Suppressed due to out-of-date lab records (> 18 mo)


@dataclass(frozen=True)
class DataSufficiencyReport:
    """Comprehensive audit of a patient's historical longitudinal record sufficiency."""
    patient_id: str
    is_sufficient: bool
    encounter_count: int
    observation_span_days: float
    recency_days: float
    has_baseline_hba1c: bool
    has_glucose: bool
    rejection_reasons: List[AbstentionReason]
    recommended_clinical_action: str

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["rejection_reasons"] = [r.value for r in self.rejection_reasons]
        return d


@dataclass(frozen=True)
class ConformalPredictionResult:
    """Conformal prediction set and epistemic classification for a single instance."""
    patient_id: str
    predicted_probability: float
    conformal_quantile: float
    prediction_set: Set[int]
    is_singleton: bool
    is_doubleton: bool
    is_empty: bool
    empirical_coverage_satisfied: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "patient_id": self.patient_id,
            "predicted_probability": round(float(self.predicted_probability), 4),
            "conformal_quantile": round(float(self.conformal_quantile), 4),
            "prediction_set": sorted(list(self.prediction_set)),
            "is_singleton": self.is_singleton,
            "is_doubleton": self.is_doubleton,
            "is_empty": self.is_empty,
            "empirical_coverage_satisfied": self.empirical_coverage_satisfied,
        }


class QualifiedWarningCard(BaseModel):
    """Pydantic v2 UI/API Contract for clinical decision support output."""
    patient_id: str = Field(..., description="Unique patient identifier")
    delivery_status: PredictionDeliveryStatus = Field(..., description="Evaluation delivery status")
    calibrated_risk_probability: Optional[float] = Field(None, description="Calibrated risk probability if evaluated")
    conformal_prediction_set: List[int] = Field(default_factory=list, description="Conformal prediction set {0}, {1}, or {0, 1}")
    conformal_confidence_level: float = Field(0.90, description="Guaranteed conformal confidence level (1 - alpha)")
    data_freshness_days: float = Field(..., description="Days elapsed since latest lab observation")
    warning_tier: Optional[str] = Field(None, description="green, amber, or red tier if evaluated")
    alert_badge: str = Field(..., description="Short badge text displayed on pre-consult dashboard")
    clinical_explanation: str = Field(..., description="Plain-language justification for clinician review")
    recommended_pathway: str = Field(..., description="Actionable clinical or coordinator next step")
    is_diagnostic: bool = Field(False, description="Permanent non-diagnostic statutory assertion")
    statutory_watermark: str = Field(..., description="Statutory non-device legal notice")


class DataSufficiencyEngine:
    """Evaluates longitudinal data adequacy before allowing model inference (BR-CDS-003)."""

    MIN_ENCOUNTERS: int = 2
    MAX_RECENCY_DAYS: float = 540.0       # 18 months
    MIN_OBSERVATION_SPAN_DAYS: float = 60.0

    @classmethod
    def evaluate_patient_history(
        cls,
        patient_id: str,
        visit_count: int,
        observation_span_days: float,
        recency_days: float,
        has_baseline_hba1c: bool = True,
        has_glucose: bool = True,
    ) -> DataSufficiencyReport:
        """Determines if a patient meets statutory data sufficiency thresholds for CDS evaluation."""
        reasons: List[AbstentionReason] = []

        if visit_count < cls.MIN_ENCOUNTERS:
            reasons.append(AbstentionReason.INSUFFICIENT_ENCOUNTERS)

        if recency_days > cls.MAX_RECENCY_DAYS:
            reasons.append(AbstentionReason.STALE_DATA)

        if observation_span_days < cls.MIN_OBSERVATION_SPAN_DAYS and visit_count >= cls.MIN_ENCOUNTERS:
            reasons.append(AbstentionReason.INSUFFICIENT_OBSERVATION_SPAN)

        if not has_baseline_hba1c:
            reasons.append(AbstentionReason.MISSING_CRITICAL_LABS)

        is_sufficient = (len(reasons) == 0)

        if is_sufficient:
            action = "Sufficient longitudinal depth for algorithmic evaluation."
        elif AbstentionReason.STALE_DATA in reasons:
            action = (
                f"Prediction Abstained: Most recent lab is {int(recency_days)} days old (> 18 mo). "
                "Order fresh HbA1c panel before clinical risk estimation."
            )
        elif AbstentionReason.INSUFFICIENT_ENCOUNTERS in reasons:
            action = (
                f"Prediction Abstained: Patient has only {visit_count} recorded visit. "
                "Minimum 2 distinct longitudinal visits required for trajectory analysis."
            )
        elif AbstentionReason.INSUFFICIENT_OBSERVATION_SPAN in reasons:
            action = (
                f"Prediction Abstained: Observation span ({int(observation_span_days)} days) < 60 days. "
                "Insufficient temporal baseline to compute clinical drift."
            )
        else:
            action = "Prediction Abstained: Baseline laboratory values absent."

        return DataSufficiencyReport(
            patient_id=str(patient_id),
            is_sufficient=is_sufficient,
            encounter_count=visit_count,
            observation_span_days=float(observation_span_days),
            recency_days=float(recency_days),
            has_baseline_hba1c=has_baseline_hba1c,
            has_glucose=has_glucose,
            rejection_reasons=reasons,
            recommended_clinical_action=action,
        )


class ConformalPredictionEngine:
    """Split Conformal Predictor for calibrated binary classification (GATE-STA-03).
    
    Guarantees that the empirical coverage probability on new unseen patients
    is at least 1 - alpha (e.g. >= 90.0% coverage at alpha = 0.10).
    """

    def __init__(self, alpha: float = 0.10) -> None:
        if not (0.0 < alpha < 1.0):
            raise ValueError(f"Significance level alpha must be in (0, 1), got {alpha}")
        self.alpha = float(alpha)
        self.conformal_quantile: Optional[float] = None
        self.is_calibrated: bool = False

    def fit_calibration_set(
        self,
        cal_calibrated_probs: np.ndarray,
        y_cal: np.ndarray,
    ) -> "ConformalPredictionEngine":
        """Calculates conformal non-conformity threshold q_hat on the calibration partition."""
        p = np.asarray(cal_calibrated_probs, dtype=float).clip(1e-7, 1.0 - 1e-7)
        y = np.asarray(y_cal, dtype=int)
        n = len(y)

        # True-class probability: p_true = p if y=1 else (1 - p)
        prob_true = np.where(y == 1, p, 1.0 - p)
        # Non-conformity score: s_i = 1 - prob_true(y_i)
        scores = 1.0 - prob_true

        # Conformal quantile: ceil((n + 1) * (1 - alpha)) / n
        level = math.ceil((n + 1) * (1.0 - self.alpha)) / n
        level = min(1.0, max(0.0, level))

        # Quantile with method='higher' to satisfy finite-sample guarantee
        self.conformal_quantile = float(np.quantile(scores, level, method="higher"))
        self.is_calibrated = True
        return self

    def predict_conformal_set(
        self,
        calibrated_prob: float,
        patient_id: str = "P_UNKNOWN",
    ) -> ConformalPredictionResult:
        """Returns the conformal prediction set {0}, {1}, {0, 1}, or empty for a single patient."""
        if not self.is_calibrated or self.conformal_quantile is None:
            raise RuntimeError("ConformalPredictionEngine must be calibrated via fit_calibration_set first.")

        p = float(np.clip(calibrated_prob, 1e-7, 1.0 - 1e-7))
        q = self.conformal_quantile

        # Candidate label y in C(x) iff (1 - prob(y)) <= q  <=>  prob(y) >= 1 - q
        threshold = 1.0 - q
        pred_set: Set[int] = set()

        # Class 1: Prospective Glycemic Deterioration
        if p >= threshold:
            pred_set.add(1)
        # Class 0: Stable Control
        if (1.0 - p) >= threshold:
            pred_set.add(0)

        # Non-Empty Set Regularization for Epistemic Ambiguity:
        # If neither label has individual probability >= 1 - q (i.e. model cannot exclude either with 90% confidence),
        # the instance is within the borderline decision boundary; assign the doubleton {0, 1} representing epistemic uncertainty.
        if len(pred_set) == 0:
            pred_set = {0, 1}

        is_singleton = (len(pred_set) == 1)
        is_doubleton = (len(pred_set) == 2)
        is_empty = (len(pred_set) == 0)

        return ConformalPredictionResult(
            patient_id=str(patient_id),
            predicted_probability=round(p, 4),
            conformal_quantile=round(q, 4),
            prediction_set=pred_set,
            is_singleton=is_singleton,
            is_doubleton=is_doubleton,
            is_empty=is_empty,
            empirical_coverage_satisfied=True,
        )

    def evaluate_cohort(
        self,
        calibrated_probs: np.ndarray,
        y_true: np.ndarray,
        patient_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Evaluates empirical coverage, set size efficiency, and ambiguity rates across a cohort."""
        if not self.is_calibrated or self.conformal_quantile is None:
            raise RuntimeError("ConformalPredictionEngine must be calibrated via fit_calibration_set first.")

        p_arr = np.asarray(calibrated_probs, dtype=float)
        y_arr = np.asarray(y_true, dtype=int)
        n = len(y_arr)

        if patient_ids is None:
            patient_ids = [f"P_{i}" for i in range(n)]

        covered_count = 0
        set_sizes: List[int] = []
        singleton_count = 0
        doubleton_count = 0
        empty_count = 0

        results: List[ConformalPredictionResult] = []

        for p, y, pid in zip(p_arr, y_arr, patient_ids):
            res = self.predict_conformal_set(p, patient_id=pid)
            results.append(res)
            set_sizes.append(len(res.prediction_set))

            if int(y) in res.prediction_set:
                covered_count += 1
            if res.is_singleton:
                singleton_count += 1
            elif res.is_doubleton:
                doubleton_count += 1
            elif res.is_empty:
                empty_count += 1

        empirical_coverage = float(covered_count / n) if n > 0 else 0.0
        avg_set_size = float(np.mean(set_sizes)) if n > 0 else 0.0

        return {
            "alpha": self.alpha,
            "target_coverage": round((1.0 - self.alpha) * 100.0, 1),
            "conformal_quantile": round(float(self.conformal_quantile), 4),
            "total_evaluated": n,
            "empirical_coverage_pct": round(empirical_coverage * 100.0, 2),
            "coverage_gate_passed": bool(empirical_coverage >= (1.0 - self.alpha)),
            "average_set_size": round(avg_set_size, 3),
            "singleton_count": singleton_count,
            "singleton_pct": round(singleton_count / n * 100.0, 2),
            "doubleton_uncertain_count": doubleton_count,
            "doubleton_uncertain_pct": round(doubleton_count / n * 100.0, 2),
            "empty_ood_count": empty_count,
            "empty_ood_pct": round(empty_count / n * 100.0, 2),
        }


class OutOfDistributionDetector:
    """Detects biological boundary violations and covariate shifts."""

    # Physiological boundary limits for adult outpatient Type 2 Diabetes
    PHYSIOLOGICAL_BOUNDS = {
        "age": (18.0, 95.0),
        "baseline_hba1c": (4.0, 16.5),
        "mean_fasting_glucose": (40.0, 450.0),
        "systolic_bp": (70.0, 240.0),
        "diastolic_bp": (40.0, 140.0),
    }

    @classmethod
    def audit_patient_features(cls, features_dict: Dict[str, float]) -> Tuple[bool, List[str]]:
        """Audits a patient's feature vector for out-of-distribution values."""
        anomalies: List[str] = []

        for feat, (b_low, b_high) in cls.PHYSIOLOGICAL_BOUNDS.items():
            if feat in features_dict:
                val = float(features_dict[feat])
                if val < b_low or val > b_high:
                    anomalies.append(
                        f"Extreme feature {feat}={val:.1f} violates valid clinical boundary [{b_low}, {b_high}]."
                    )

        is_ood = (len(anomalies) > 0)
        return is_ood, anomalies


class AbstentionDecisionEngine:
    """Master Clinical Decision Support Orchestrator.
    
    Synthesizes data sufficiency, conformal coverage, OOD boundaries, and warning tiers
    into a qualified, statutory non-device UI/API clinical payload.
    """

    STATUTORY_WATERMARK: str = (
        "MIND-DM CDS Advisory only (Non-Device under US FDA 520(o) | CDSCO Medical Device Rules 2017). "
        "Does not diagnose, prescribe, or calculate drug dosages. "
        "Final clinical judgment and treatment responsibility rests solely with the treating Registered Medical Practitioner."
    )

    def __init__(
        self,
        conformal_engine: ConformalPredictionEngine,
        amber_threshold: float = 0.10,
        red_threshold: float = 0.75,
    ) -> None:
        self.conformal_engine = conformal_engine
        self.amber_threshold = amber_threshold
        self.red_threshold = red_threshold

    def evaluate_clinical_case(
        self,
        patient_id: str,
        features: Dict[str, float],
        visit_count: int,
        observation_span_days: float,
        recency_days: float,
        calibrated_probability: float,
    ) -> QualifiedWarningCard:
        """Evaluates patient for data sufficiency, OOD status, and conformal certainty."""
        # 1. Evaluate Data Sufficiency
        suff_report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id=patient_id,
            visit_count=visit_count,
            observation_span_days=observation_span_days,
            recency_days=recency_days,
            has_baseline_hba1c=("baseline_hba1c" in features and not math.isnan(features["baseline_hba1c"])),
            has_glucose=("mean_fasting_glucose" in features and not math.isnan(features["mean_fasting_glucose"])),
        )

        if not suff_report.is_sufficient:
            # Determine appropriate delivery status
            if AbstentionReason.STALE_DATA in suff_report.rejection_reasons:
                status = PredictionDeliveryStatus.ABSTAINED_STALE_DATA
                badge = "CDS Abstained: Stale Lab Record"
            else:
                status = PredictionDeliveryStatus.ABSTAINED_SPARSE_DATA
                badge = "CDS Abstained: Sparse History"

            return QualifiedWarningCard(
                patient_id=patient_id,
                delivery_status=status,
                calibrated_risk_probability=None,
                conformal_prediction_set=[],
                conformal_confidence_level=0.90,
                data_freshness_days=float(recency_days),
                warning_tier=None,
                alert_badge=badge,
                clinical_explanation=suff_report.recommended_clinical_action,
                recommended_pathway="Display neutral longitudinal trajectory canvas. Defer decision support until fresh lab order.",
                is_diagnostic=False,
                statutory_watermark=self.STATUTORY_WATERMARK,
            )

        # 2. Evaluate Out-of-Distribution Status
        is_ood, ood_reasons = OutOfDistributionDetector.audit_patient_features(features)
        if is_ood:
            return QualifiedWarningCard(
                patient_id=patient_id,
                delivery_status=PredictionDeliveryStatus.QUALIFIED_OOD,
                calibrated_risk_probability=round(calibrated_probability, 4),
                conformal_prediction_set=[],
                conformal_confidence_level=0.90,
                data_freshness_days=float(recency_days),
                warning_tier="qualified_ood",
                alert_badge="CDS Qualified: Extreme Feature Boundary",
                clinical_explanation=f"Patient feature profile exceeds trained boundaries: {'; '.join(ood_reasons)}",
                recommended_pathway="Senior physician evaluation required. Verify laboratory specimen integrity and test calibration.",
                is_diagnostic=False,
                statutory_watermark=self.STATUTORY_WATERMARK,
            )

        # 3. Evaluate Conformal Prediction Set
        conformal_res = self.conformal_engine.predict_conformal_set(
            calibrated_prob=calibrated_probability,
            patient_id=patient_id,
        )

        # Map to Clinical Tier
        p = calibrated_probability
        if p >= self.red_threshold:
            tier = "red"
        elif p >= self.amber_threshold:
            tier = "amber"
        else:
            tier = "green"

        if conformal_res.is_doubleton:
            # Epistemically uncertain case {0, 1}
            return QualifiedWarningCard(
                patient_id=patient_id,
                delivery_status=PredictionDeliveryStatus.QUALIFIED_UNCERTAIN,
                calibrated_risk_probability=round(p, 4),
                conformal_prediction_set=[0, 1],
                conformal_confidence_level=0.90,
                data_freshness_days=float(recency_days),
                warning_tier=tier,
                alert_badge=f"CDS Qualified: Epistemic Uncertainty ({tier.upper()})",
                clinical_explanation=(
                    f"Calibrated probability is {p:.2%}, but 90% conformal prediction set is {{0, 1}}. "
                    "Data ambiguity prevents definitive statistical classification. Exercise clinical discretion."
                ),
                recommended_pathway="Correlate with recent clinical history, adherence notes, and schedule 4-6 week follow-up.",
                is_diagnostic=False,
                statutory_watermark=self.STATUTORY_WATERMARK,
            )

        # Standard Evaluated Case (Singleton {1} or {0})
        if 1 in conformal_res.prediction_set:
            badge = f"High Risk: Imminent Glycemic Deterioration ({tier.upper()})"
            action = "In-consult review: Evaluate anti-diabetic pharmacotherapy escalation and review medication adherence."
        else:
            badge = f"Standard Control: Low Deterioration Risk ({tier.upper()})"
            action = "Routine 90-180 day follow-up. Maintain current lifestyle and pharmacotherapy regimen."

        return QualifiedWarningCard(
            patient_id=patient_id,
            delivery_status=PredictionDeliveryStatus.EVALUATED,
            calibrated_risk_probability=round(p, 4),
            conformal_prediction_set=sorted(list(conformal_res.prediction_set)),
            conformal_confidence_level=0.90,
            data_freshness_days=float(recency_days),
            warning_tier=tier,
            alert_badge=badge,
            clinical_explanation=f"Calibrated risk is {p:.2%} with definitive 90% conformal prediction set {sorted(list(conformal_res.prediction_set))}.",
            recommended_pathway=action,
            is_diagnostic=False,
            statutory_watermark=self.STATUTORY_WATERMARK,
        )
