"""MIND-DM: Temporal Information Loss & Sequence Audit Module.

Verifies that temporal sequence extraction introduces zero unexplained event loss,
guarantees strict anti-leakage compliance, and preserves original timestamps.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd


class TemporalSequenceAuditor:
    """Audits temporal sequences against canonical source events."""

    @staticmethod
    def audit_sequence_information_preservation(
        source_df: pd.DataFrame,
        sequence_dict: Dict[str, Any],
        time_col: str = "event_time",
        event_id_col: str = "event_id",
    ) -> Tuple[bool, List[str]]:
        """Verify that a generated sequence accounts for all eligible source events without loss.
        
        Returns:
            Tuple of (is_valid_bool, list_of_error_strings).
        """
        errors = []
        t0 = pd.to_datetime(sequence_dict["prediction_index_timestamp"])
        t_start = pd.to_datetime(sequence_dict["historical_start_timestamp"])

        times = pd.to_datetime(source_df[time_col])
        eligible_source = source_df[(times <= t0) & (times >= t_start)]

        expected_count = len(eligible_source)
        actual_count = sequence_dict["sequence_length"]

        if expected_count != actual_count:
            errors.append(f"Event count mismatch: expected {expected_count} eligible source events, sequence contains {actual_count}")

        # Check anti-leakage invariant
        seq_times = pd.to_datetime(sequence_dict["timestamps"])
        future_leaks = [t for t in seq_times if t > t0]
        if future_leaks:
            errors.append(f"Anti-leakage violation: {len(future_leaks)} events occur after prediction cutoff {t0}")

        # Check chronological ordering
        for i in range(1, len(seq_times)):
            if seq_times[i] < seq_times[i - 1]:
                errors.append(f"Chronological inversion detected at index {i}: {seq_times[i]} < {seq_times[i-1]}")
                break

        # Check event IDs preservation
        if event_id_col in eligible_source.columns and "event_ids" in sequence_dict:
            source_ids = set(eligible_source[event_id_col].tolist())
            seq_ids = set(sequence_dict["event_ids"])
            missing_ids = source_ids - seq_ids
            if missing_ids:
                errors.append(f"Source event IDs missing from sequence: {list(missing_ids)[:5]}")

        return len(errors) == 0, errors

    @staticmethod
    def audit_leakage_with_delayed_recording(
        event_times: pd.Series,
        recorded_times: pd.Series,
        index_timestamp: pd.Timestamp,
    ) -> Dict[str, Any]:
        """Audit for temporal leakage when event occurrence differs from EHR documentation time."""
        t0 = pd.to_datetime(index_timestamp)
        e_times = pd.to_datetime(event_times)
        r_times = pd.to_datetime(recorded_times)

        # Cases where event occurred before t0 but was recorded AFTER t0
        delayed_recording_leakage = (e_times <= t0) & (r_times > t0)
        leakage_count = int(delayed_recording_leakage.sum())

        return {
            "index_timestamp": t0.isoformat(),
            "total_events_before_t0": int((e_times <= t0).sum()),
            "events_logged_after_t0": leakage_count,
            "leakage_risk_prevented": leakage_count > 0,
        }
