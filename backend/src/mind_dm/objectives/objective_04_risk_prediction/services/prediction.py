"""Objective 04 (Risk Prediction) service.

Purpose
-------
Expose one scoring entry point that:

1. audits longitudinal record sufficiency with the shared
   :class:`mind_dm.evaluation.abstention.DataSufficiencyEngine` (BR-CDS-003),
2. abstains explicitly when the record is too thin or too stale, and
3. otherwise maps the calibrated probability to a warning tier with the shared
   :class:`mind_dm.evaluation.calibration.ClinicalWarningEngine`.

No thresholds, tiers or disclaimers are redefined here. Changing clinical policy
means changing ``mind_dm.evaluation.calibration`` once, not five places.
"""

from __future__ import annotations

from typing import Optional

from mind_dm.evaluation.abstention import (
    AbstentionReason,
    DataSufficiencyEngine,
    DataSufficiencyReport,
    PredictionDeliveryStatus,
)
from mind_dm.evaluation.calibration import (
    ClinicalWarningEngine,
    ClinicalWarningThresholds,
)
from mind_dm.objectives.objective_04_risk_prediction.schemas.prediction import (
    DataSufficiencySummary,
    RiskPredictionResult,
)

#: Proof-of-concept operating points; validation-owned values live in the model card.
DEFAULT_AMBER_THRESHOLD: float = 0.10
DEFAULT_RED_THRESHOLD: float = 0.75


def default_clinical_thresholds() -> ClinicalWarningThresholds:
    """Build the default non-device CDS operating points with explicit rationale."""
    return ClinicalWarningThresholds(
        amber_threshold=DEFAULT_AMBER_THRESHOLD,
        red_threshold=DEFAULT_RED_THRESHOLD,
        green_rationale=(
            "Low calibrated risk: routine outpatient follow-up cadence is appropriate."
        ),
        amber_rationale=(
            "Elevated calibrated risk: nurse-led adherence review and earlier follow-up "
            "add value without exceeding the false-alert burden budget."
        ),
        red_rationale=(
            "High calibrated near-term risk: in-consult clinician review is warranted, "
            "within the <= 5 per 100 consults false-alert budget for the Red tier."
        ),
    )


class RiskPredictionService:
    """Scores a patient only when the longitudinal record supports it."""

    def __init__(self, thresholds: Optional[ClinicalWarningThresholds] = None) -> None:
        self.thresholds = thresholds or default_clinical_thresholds()
        self.warning_engine = ClinicalWarningEngine(self.thresholds)

    def score_patient(
        self,
        patient_id: str,
        calibrated_risk_probability: float,
        visit_count: int,
        observation_span_days: float,
        recency_days: float,
        has_baseline_hba1c: bool = True,
        has_glucose: bool = True,
    ) -> RiskPredictionResult:
        """Score one patient, abstaining when the record is insufficient.

        Args:
            patient_id: Pseudonymous patient key.
            calibrated_risk_probability: Calibrated prospective risk in ``[0, 1]``.
            visit_count: Number of distinct longitudinal visits on record.
            observation_span_days: Days between first and last observation.
            recency_days: Days since the most recent relevant record.
            has_baseline_hba1c: Whether a baseline HbA1c is available.
            has_glucose: Whether glucose observations are available.

        Returns:
            A :class:`RiskPredictionResult` carrying either a warning tier or an
            explicit abstention with the reason.

        Raises:
            ValueError: If the probability is outside ``[0, 1]``.
        """
        probability = float(calibrated_risk_probability)
        if not 0.0 <= probability <= 1.0:
            raise ValueError(
                f"calibrated_risk_probability must be within [0, 1]; got {probability}."
            )

        sufficiency = DataSufficiencyEngine.evaluate_patient_history(
            patient_id=patient_id,
            visit_count=visit_count,
            observation_span_days=observation_span_days,
            recency_days=recency_days,
            has_baseline_hba1c=has_baseline_hba1c,
            has_glucose=has_glucose,
        )

        if not sufficiency.is_sufficient:
            return RiskPredictionResult(
                patient_id=patient_id,
                calibrated_risk_probability=round(probability, 4),
                delivery_status=self._abstention_status(sufficiency),
                warning_tier=None,
                alert_action=sufficiency.recommended_clinical_action,
                recommended_followup_days=None,
                clinical_rationale=(
                    "Scoring withheld: the longitudinal record does not meet the minimum "
                    "sufficiency gates for risk estimation."
                ),
                data_sufficiency=DataSufficiencySummary.from_report(sufficiency),
                statutory_watermark=ClinicalWarningEngine.STATUTORY_WATERMARK,
            )

        decision = self.warning_engine.evaluate_patient(
            patient_id=patient_id,
            calibrated_risk_prob=probability,
        )

        return RiskPredictionResult(
            patient_id=patient_id,
            calibrated_risk_probability=decision.calibrated_risk_probability,
            delivery_status=PredictionDeliveryStatus.EVALUATED,
            warning_tier=decision.warning_tier,
            alert_action=decision.alert_action,
            recommended_followup_days=decision.recommended_followup_days,
            clinical_rationale=decision.clinical_rationale,
            data_sufficiency=DataSufficiencySummary.from_report(sufficiency),
            is_diagnostic=decision.is_diagnostic,
            statutory_watermark=decision.statutory_watermark,
        )

    @staticmethod
    def _abstention_status(sufficiency: DataSufficiencyReport) -> PredictionDeliveryStatus:
        """Map the primary rejection reason to the shared delivery status taxonomy."""
        if AbstentionReason.STALE_DATA in sufficiency.rejection_reasons:
            return PredictionDeliveryStatus.ABSTAINED_STALE_DATA
        return PredictionDeliveryStatus.ABSTAINED_SPARSE_DATA


#: Shared instance using the default operating points.
risk_prediction_service = RiskPredictionService()


__all__ = [
    "DEFAULT_AMBER_THRESHOLD",
    "DEFAULT_RED_THRESHOLD",
    "RiskPredictionService",
    "default_clinical_thresholds",
    "risk_prediction_service",
]
