"""Objective 05 (Digital Decision Support) output schemas.

A decision support card is a *presentation* contract. It carries the estimate, the
evidence behind it and the data sufficiency caveat, and it always states that the
treating clinician retains authority.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

from mind_dm.evaluation.calibration import WarningTier


class DecisionSupportCard(BaseModel):
    """Clinician-facing summary of one risk estimate and its evidence."""

    model_config = ConfigDict(frozen=True)

    patient_id: str
    warning_tier: WarningTier
    calibrated_risk_probability: float = Field(..., ge=0.0, le=1.0)
    headline: str = Field(..., description="One-line, non-causal tier summary")
    contributing_evidence: List[str] = Field(
        default_factory=list, description="Observational evidence items, no causal claims"
    )
    data_sufficiency_note: str
    clinician_actions: List[str] = Field(default_factory=list)
    clinician_authority_statement: str = Field(
        default=(
            "The treating Registered Medical Practitioner retains full clinical authority. "
            "This card informs review; it does not change treatment on its own."
        )
    )
    is_diagnostic: bool = Field(default=False)
    statutory_disclaimer: str


__all__ = ["DecisionSupportCard"]
