"""MIND-DM: Temporal Anti-Leakage & Boundary Audit Engine.

Validates that no future information leaks into historical predictors, that all target
horizons satisfy t > t0, and that patient splits remain strictly isolated.
"""

from typing import Any, Dict, List, Optional, Set, Tuple
import pandas as pd


class LabelLeakageAuditor:
    """Verifies absence of future information leakage and partition integrity."""

    @staticmethod
    def audit_temporal_boundary(
        lookback_timestamps: pd.Series,
        index_time: pd.Timestamp,
        target_timestamps: Optional[pd.Series] = None,
    ) -> Tuple[bool, List[str]]:
        """Verify that lookback timestamps are <= index_time and target timestamps are > index_time."""
        errors: List[str] = []

        # Check lookback
        future_in_lookback = lookback_timestamps[lookback_timestamps > index_time]
        if len(future_in_lookback) > 0:
            errors.append(
                f"LEAKAGE DETECTED: {len(future_in_lookback)} lookback timestamps occur after index_time {index_time}."
            )

        # Check targets
        if target_timestamps is not None:
            valid_targets = target_timestamps.dropna()
            past_in_targets = valid_targets[valid_targets <= index_time]
            if len(past_in_targets) > 0:
                errors.append(
                    f"TARGET BOUNDARY ERROR: {len(past_in_targets)} target timestamps occur at or before index_time {index_time}."
                )

        return (len(errors) == 0), errors

    @staticmethod
    def audit_patient_split_isolation(
        train_patient_keys: Set[str],
        val_patient_keys: Set[str],
        test_patient_keys: Set[str],
    ) -> Tuple[bool, List[str]]:
        """Verify disjointness of labeled patient cohorts."""
        errors: List[str] = []

        tv = train_patient_keys.intersection(val_patient_keys)
        tt = train_patient_keys.intersection(test_patient_keys)
        vt = val_patient_keys.intersection(test_patient_keys)

        if tv:
            errors.append(f"Patient overlap between train and validation: {tv}")
        if tt:
            errors.append(f"Patient overlap between train and test: {tt}")
        if vt:
            errors.append(f"Patient overlap between validation and test: {vt}")

        return (len(errors) == 0), errors
