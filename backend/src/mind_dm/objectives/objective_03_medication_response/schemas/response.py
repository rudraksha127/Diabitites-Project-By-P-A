"""Objective 03 (Medication Response) output schemas.

Every payload here describes an *observed association* around a recorded
medication change. Nothing in this module claims that the medication caused the
observed difference; the shared non-causal language gate is applied to the
interpretation string before it is returned.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ObservationWindow(BaseModel):
    """Summary of the readings inside one side of the comparison window."""

    model_config = ConfigDict(frozen=True)

    label: str = Field(..., description="Either 'before' or 'after' the recorded change")
    start: datetime
    end: datetime
    n_observations: int = Field(..., ge=0)
    mean_value: Optional[float] = Field(
        None, description="Mean metric value, or None when the window holds no readings"
    )


class MedicationResponseComparison(BaseModel):
    """Observed before/after difference around a medication change date."""

    model_config = ConfigDict(frozen=True)

    patient_id: str
    medication_name: str
    metric_name: str = Field(..., description="Metric compared, e.g. 'glucose' or 'hba1c'")
    change_time: datetime = Field(..., description="Recorded effective time of the change")
    window_days: float = Field(..., gt=0.0, description="Half-width of each window in days")
    before: ObservationWindow
    after: ObservationWindow
    absolute_change: Optional[float] = Field(
        None, description="after.mean - before.mean, None when either side is empty"
    )
    relative_change_pct: Optional[float] = Field(
        None, description="Absolute change as a percentage of the before mean"
    )
    is_interpretable: bool = Field(
        ..., description="False when either window lacks enough readings to compare"
    )
    interpretation: str = Field(..., description="Non-causal, clinician-readable summary")
    caveats: List[str] = Field(default_factory=list)
    is_diagnostic: bool = Field(default=False)


__all__ = ["MedicationResponseComparison", "ObservationWindow"]
