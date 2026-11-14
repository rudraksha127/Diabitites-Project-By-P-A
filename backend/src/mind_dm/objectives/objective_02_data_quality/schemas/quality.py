"""Objective 02 (Data Quality) output schemas.

A single assessment object answers the question the rest of the pipeline needs:
*can this observation series support analysis, and what is wrong with it?*
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class DataQualityAssessment(BaseModel):
    """Quality summary for one patient's observation series."""

    model_config = ConfigDict(frozen=True)

    patient_id: str
    n_observations: int = Field(..., ge=0, description="Total slots inspected")
    n_valid: int = Field(..., ge=0, description="Observations with a usable value")
    missing_rate: float = Field(
        ..., ge=0.0, le=1.0, description="Share of slots without a usable value"
    )
    expected_interval_minutes: float = Field(
        ..., gt=0.0, description="Nominal sampling interval used for gap statistics"
    )
    gap_count: int = Field(..., ge=0, description="Intervals exceeding the gap threshold")
    total_gap_minutes: float = Field(..., ge=0.0)
    longest_gap_minutes: float = Field(..., ge=0.0)
    wear_completeness_ratio: float = Field(
        ..., ge=0.0, le=1.0, description="Observed time covered relative to expected cadence"
    )
    is_sufficient_for_analysis: bool = Field(
        ..., description="False when the series is too sparse or too short to interpret"
    )
    quality_notes: List[str] = Field(
        default_factory=list, description="Plain-language issues a clinician should read"
    )
    is_diagnostic: bool = Field(default=False)


__all__ = ["DataQualityAssessment"]
