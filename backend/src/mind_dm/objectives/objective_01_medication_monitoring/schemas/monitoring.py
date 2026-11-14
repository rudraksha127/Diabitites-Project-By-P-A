"""Objective 01 (Medication Monitoring) output schemas.

These schemas describe a *descriptive* summary of a patient's medication ledger.
They never infer ingestion, prescribe, or diagnose. Evidence tiers are reused from
the shared :mod:`mind_dm.medications.models` module so the objective layer cannot
drift from the canonical 5-tier semantic hierarchy (ADR-005, ADR-023).
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from mind_dm.medications.models import MedicationEvidenceTier


class EvidenceTierCoverage(BaseModel):
    """How many recorded medication events support a single evidence tier."""

    model_config = ConfigDict(frozen=True)

    tier: MedicationEvidenceTier = Field(..., description="Canonical 5-tier evidence tier")
    event_count: int = Field(..., ge=0, description="Events recorded at this evidence tier")
    proportion: float = Field(
        ..., ge=0.0, le=1.0, description="Share of all events at this tier (0.0 - 1.0)"
    )


class MedicationMonitoringSnapshot(BaseModel):
    """Longitudinal medication monitoring summary for one patient.

    This is an evidence-coverage view, not an adherence or response verdict. It is
    intended to tell a clinician *what evidence exists* before any downstream
    response analysis or risk estimation is attempted.
    """

    model_config = ConfigDict(frozen=True)

    patient_id: str
    tenant_id: str
    total_events: int = Field(..., ge=0)
    active_regimens_count: int = Field(..., ge=0)
    observation_start: Optional[datetime] = Field(
        None, description="Earliest effective event time, if any events exist"
    )
    observation_end: Optional[datetime] = Field(
        None, description="Most recent effective event time, if any events exist"
    )
    observation_span_days: float = Field(
        ..., ge=0.0, description="Days between first and last effective event time"
    )
    evidence_tier_coverage: List[EvidenceTierCoverage] = Field(default_factory=list)
    observed_medications: List[str] = Field(
        default_factory=list, description="Distinct generic medication names, sorted"
    )
    has_direct_prescription_evidence: bool = Field(
        ..., description="True when at least one Tier 1 (prescription) event exists"
    )
    has_verified_ingestion_evidence: bool = Field(
        ..., description="True when at least one Tier 5 (verified ingestion) event exists"
    )
    monitoring_notes: List[str] = Field(
        default_factory=list,
        description="Plain-language caveats a clinician should read with this snapshot",
    )
    is_diagnostic: bool = Field(
        default=False, description="Always false: non-device clinical decision support"
    )
    statutory_disclaimer: str = Field(
        default=(
            "Non-Device Clinical Decision Support. This medication monitoring summary is "
            "descriptive and does not verify ingestion, prescribe, or diagnose. Intended "
            "solely for Registered Medical Practitioners under US FDA 520(o) and CDSCO "
            "Medical Device Rules 2017."
        )
    )


__all__ = ["EvidenceTierCoverage", "MedicationMonitoringSnapshot"]
