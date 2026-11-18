"""MIND-DM: Formal Prediction Task Contract Specification.

Defines immutable task definition schemas and clinical classification metadata
in compliance with ADA 2026 Standards of Care and biostatistical protocols.
"""

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class TaskStatus(str, Enum):
    """Feasibility and governance status of a prediction task."""

    ACTIVE = "ACTIVE"
    PROPOSED = "PROPOSED"
    BLOCKED = "BLOCKED"
    REQUIRES_CLINICAL_APPROVAL = "REQUIRES_CLINICAL_APPROVAL"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class LabelType(str, Enum):
    """Mathematical structure of the prediction target."""

    CONTINUOUS = "CONTINUOUS"
    BINARY = "BINARY"
    MULTI_CLASS = "MULTI_CLASS"
    MULTI_OUTPUT = "MULTI_OUTPUT"
    TIME_TO_EVENT = "TIME_TO_EVENT"


class ResearchTrack(str, Enum):
    """MIND-DM scientific research track."""

    TRACK_A = "TRACK_A"  # Ambulatory CGM Time-Series Intelligence
    TRACK_B = "TRACK_B"  # Longitudinal Type 2 Diabetes & Inpatient Intelligence


class LabelStatus(str, Enum):
    """Categorical outcome determination state."""

    VALID_POSITIVE = "VALID_POSITIVE"
    VALID_NEGATIVE = "VALID_NEGATIVE"
    CENSORED = "CENSORED"
    INSUFFICIENT_OBSERVATION = "INSUFFICIENT_OBSERVATION"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class PredictionTaskContract:
    """Immutable prediction task definition contract."""

    task_id: str
    task_name: str
    research_track: ResearchTrack
    dataset_id: str
    population: str
    prediction_type: str
    prediction_index_time: str
    historical_lookback: str
    forecast_horizon: str
    outcome_window: str
    target_variable: str
    target_unit: str
    target_definition: str
    label_type: LabelType
    positive_class: str | None
    negative_class: str | None
    exclusion_criteria: list[str]
    outcome_availability: str
    followup_requirements: str
    censoring_policy: str
    missing_outcome_policy: str
    validation_strategy: str
    evaluation_metrics: list[str]
    clinical_reference: str
    approval_status: TaskStatus
    known_limitations: str
    blocking_reason: str | None = None
    extra_metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert task contract to dictionary."""
        d = asdict(self)
        d["research_track"] = self.research_track.value
        d["label_type"] = self.label_type.value
        d["approval_status"] = self.approval_status.value
        return d
