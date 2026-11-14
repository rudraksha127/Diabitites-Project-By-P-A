"""Objective 04 (Risk Prediction) output schemas.

The result separates two questions that must never be merged:

1. *Is the record sufficient to score at all?* (data sufficiency, BR-CDS-003)
2. *If so, which calibrated warning tier does the estimate fall into?*

A model estimate is never returned as a diagnosis; ``is_diagnostic`` is fixed to
``False`` and the statutory watermark accompanies every payload.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from mind_dm.evaluation.abstention import DataSufficiencyReport, PredictionDeliveryStatus
from mind_dm.evaluation.calibration import WarningTier


class DataSufficiencySummary(BaseModel):
    """Serialisable view of the shared data sufficiency audit."""

    model_config = ConfigDict(frozen=True)

    is_sufficient: bool
    encounter_count: int = Field(..., ge=0)
    observation_span_days: float = Field(..., ge=0.0)
    recency_days: float = Field(..., ge=0.0)
    has_baseline_hba1c: bool
    has_glucose: bool
    rejection_reasons: List[str] = Field(default_factory=list)
    recommended_clinical_action: str

    @classmethod
    def from_report(cls, report: DataSufficiencyReport) -> "DataSufficiencySummary":
        """Convert the shared dataclass report into an API-friendly model."""
        return cls(
            is_sufficient=report.is_sufficient,
            encounter_count=report.encounter_count,
            observation_span_days=report.observation_span_days,
            recency_days=report.recency_days,
            has_baseline_hba1c=report.has_baseline_hba1c,
            has_glucose=report.has_glucose,
            rejection_reasons=[reason.value for reason in report.rejection_reasons],
            recommended_clinical_action=report.recommended_clinical_action,
        )


class RiskPredictionResult(BaseModel):
    """Calibrated risk estimate, or an explicit abstention, for one patient."""

    model_config = ConfigDict(frozen=True)

    patient_id: str
    calibrated_risk_probability: float = Field(..., ge=0.0, le=1.0)
    delivery_status: PredictionDeliveryStatus
    warning_tier: Optional[WarningTier] = Field(
        None, description="None when the record is insufficient and scoring is withheld"
    )
    alert_action: Optional[str] = None
    recommended_followup_days: Optional[int] = Field(None, ge=0)
    clinical_rationale: Optional[str] = None
    data_sufficiency: DataSufficiencySummary
    is_diagnostic: bool = Field(default=False)
    statutory_watermark: str


__all__ = ["DataSufficiencySummary", "RiskPredictionResult"]
