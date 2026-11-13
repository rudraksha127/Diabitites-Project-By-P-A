"""MIND-DM: Signal Quality Evidence Records & Audit Dataclasses.

Provides immutable, auditable evidence records for every signal quality detection,
preventing silent data deletion and guaranteeing clinical transparency.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional
from mind_dm.data_engineering.signal_quality.taxonomy import (
    ArtefactCategory,
    SignalQualityStatus,
    ValidationStatus,
)


@dataclass(frozen=True)
class ArtefactEvidenceRecord:
    """Detailed evidence record for an individual artefact candidate."""

    record_id: str
    patient_key: str
    dataset_id: str
    track_id: str
    start_timestamp: str
    end_timestamp: str
    artefact_category: ArtefactCategory
    detection_method: str
    confidence_score: float  # [0.0, 1.0]
    severity_magnitude: float
    unit: str
    validation_status: ValidationStatus
    flag_reason: str
    supporting_evidence: Dict[str, Any]
    requires_clinical_review: bool
    is_true_extreme_protected: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert evidence record to JSON-serializable dictionary."""
        d = asdict(self)
        d["artefact_category"] = self.artefact_category.value
        d["validation_status"] = self.validation_status.value
        return d


@dataclass
class ObservationQualityRecord:
    """Per-observation multi-dimensional quality scores and assigned status."""

    observation_id: str
    patient_key: str
    timestamp: str
    glucose_value: float
    composite_quality_score: float
    assigned_status: SignalQualityStatus
    dimensional_scores: Dict[str, float]
    detected_artefacts: List[ArtefactCategory] = field(default_factory=list)
    is_hypo_extreme: bool = False
    is_hyper_extreme: bool = False
    alarm_suppression_prevented: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert observation quality record to JSON-serializable dictionary."""
        return {
            "observation_id": self.observation_id,
            "patient_key": self.patient_key,
            "timestamp": self.timestamp,
            "glucose_value": self.glucose_value,
            "composite_quality_score": round(self.composite_quality_score, 4),
            "assigned_status": self.assigned_status.value,
            "dimensional_scores": {k: round(v, 4) for k, v in self.dimensional_scores.items()},
            "detected_artefacts": [a.value for a in self.detected_artefacts],
            "is_hypo_extreme": self.is_hypo_extreme,
            "is_hyper_extreme": self.is_hyper_extreme,
            "alarm_suppression_prevented": self.alarm_suppression_prevented,
        }


@dataclass
class QualityAuditSummary:
    """Global execution summary of the signal quality pipeline."""

    total_observations_evaluated: int
    high_confidence_count: int
    acceptable_count: int
    review_recommended_count: int
    suspected_artefact_count: int
    unconfirmed_issue_count: int
    insufficient_evidence_count: int
    artefact_counts_by_category: Dict[str, int]
    true_hypoglycemia_protected_count: int
    true_hyperglycemia_protected_count: int
    total_evidence_records_generated: int
    zero_raw_values_mutated: bool = True
    zero_raw_values_deleted: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Serialize audit summary."""
        return asdict(self)
