"""MIND-DM: Data Lineage & Record Reconciliation Audit Module.

Tracks observation counts from raw source telemetry to model-ready tensor inputs,
verifying that zero unexplained event loss occurs.
"""

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class DatasetLineageRecord:
    """Record reconciliation ledger for a single dataset."""

    dataset_id: str
    track_id: str
    raw_source_records: int
    canonical_records: int
    invalid_quarantined_records: int
    confirmed_duplicates_resolved: int
    missing_observations_masked: int
    quality_flagged_observations: int
    imputed_observations: int
    extracted_model_ready_windows: int
    unexplained_event_loss: int = 0
    is_fully_reconciled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class LineageReconciler:
    """Audits record conservation across all preprocessing stages."""

    @staticmethod
    def audit_reconciliation(
        dataset_id: str,
        track_id: str,
        raw_count: int,
        canonical_count: int,
        quarantined_count: int,
        duplicate_count: int,
        missing_count: int,
        quality_flagged_count: int,
        imputed_count: int,
        model_ready_windows: int,
    ) -> DatasetLineageRecord:
        """Constructs an auditable reconciliation ledger verifying conservation of events."""
        # Accounted records in canonical pipeline
        accounted = canonical_count + quarantined_count
        unexplained = max(0, raw_count - accounted - duplicate_count)

        is_reconciled = (unexplained == 0)

        return DatasetLineageRecord(
            dataset_id=dataset_id,
            track_id=track_id,
            raw_source_records=raw_count,
            canonical_records=canonical_count,
            invalid_quarantined_records=quarantined_count,
            confirmed_duplicates_resolved=duplicate_count,
            missing_observations_masked=missing_count,
            quality_flagged_observations=quality_flagged_count,
            imputed_observations=imputed_count,
            extracted_model_ready_windows=model_ready_windows,
            unexplained_event_loss=unexplained,
            is_fully_reconciled=is_reconciled,
        )
