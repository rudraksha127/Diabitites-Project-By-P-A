"""MIND-DM: Imputation Audit & Lineage Tracking.

Records exact parameters, counts, and fingerprints for all experimental imputation runs.
"""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ImputationAuditRecord:
    """Audit log recording imputation lineage."""

    strategy: str
    target_variable: str
    total_observations: int
    imputed_count: int
    imputation_ratio: float
    max_gap_allowed: float
    unit: str
    training_parameter: float | None = None
    zero_raw_values_overwritten: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
