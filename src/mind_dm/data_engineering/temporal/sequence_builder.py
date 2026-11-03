"""MIND-DM: Historical Sequence Construction & Anti-Leakage Builder.

Extracts patient-level temporal observation sequences bounded strictly by lookback horizons
and enforces the fundamental As-Of-Time anti-leakage invariant.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class HistoricalSequenceBuilder:
    """Constructs leakage-free historical input sequences anchored at index time t0."""

    @staticmethod
    def extract_track_a_lookback_sequence(
        df_patient: pd.DataFrame,
        index_timestamp: pd.Timestamp,
        lookback_hours: float = 24.0,
        time_col: str = "event_time",
        recorded_time_col: Optional[str] = "recorded_time",
        value_col: str = "glucose_canonical_value",
        event_id_col: str = "event_id",
        patient_col: str = "patient_key",
        dataset_id: str = "SHANGHAI_T1DM",
    ) -> Optional[Dict[str, Any]]:
        """Extract a single historical sequence preceding index timestamp t0 for Track A.
        
        Anti-Leakage Rule:
            1. event_time <= index_timestamp
            2. If recorded_time exists, recorded_time <= index_timestamp
            3. event_time >= index_timestamp - lookback_hours
            
        Returns:
            Dictionary containing sequence array, timestamps, and auditable metadata.
        """
        t0 = pd.to_datetime(index_timestamp)
        t_start = t0 - pd.Timedelta(hours=lookback_hours)

        times = pd.to_datetime(df_patient[time_col])

        # As-of-time filtering
        mask = (times <= t0) & (times >= t_start)

        if recorded_time_col and recorded_time_col in df_patient.columns:
            rec_times = pd.to_datetime(df_patient[recorded_time_col])
            # Only include if record was logged before or at t0
            mask = mask & (rec_times <= t0)

        sub_df = df_patient[mask].sort_values(time_col).reset_index(drop=True)

        if len(sub_df) == 0:
            return None

        pat_key = sub_df[patient_col].iloc[0] if patient_col in sub_df.columns else "UNKNOWN"
        event_ids = sub_df[event_id_col].tolist() if event_id_col in sub_df.columns else []
        values = sub_df[value_col].to_numpy(dtype=np.float64)
        seq_times = pd.to_datetime(sub_df[time_col])

        actual_duration_hrs = (seq_times.iloc[-1] - seq_times.iloc[0]).total_seconds() / 3600.0 if len(seq_times) > 1 else 0.0
        expected_steps = int(round(lookback_hours * 4.0))  # 4 steps per hour on 15-min grid
        completeness = len(sub_df) / max(expected_steps, 1)

        return {
            "patient_key": pat_key,
            "track_id": "track_a",
            "dataset_id": dataset_id,
            "prediction_index_timestamp": t0.isoformat(),
            "historical_start_timestamp": t_start.isoformat(),
            "historical_end_timestamp": t0.isoformat(),
            "sequence_length": len(sub_df),
            "expected_steps": expected_steps,
            "completeness_ratio": round(completeness, 4),
            "actual_coverage_hours": round(actual_duration_hrs, 2),
            "event_ids": event_ids,
            "timestamps": seq_times.tolist(),
            "values": values,
        }

    @staticmethod
    def extract_sliding_windows_for_patient(
        df_patient: pd.DataFrame,
        lookback_hours: float = 24.0,
        stride_steps: int = 4,  # Stride 1 hour (4 x 15-min steps)
        min_steps_required: int = 16,
        time_col: str = "event_time",
    ) -> List[Dict[str, Any]]:
        """Generate sliding historical lookback windows across a continuous patient telemetry stream."""
        df_sorted = df_patient.sort_values(time_col).reset_index(drop=True)
        n = len(df_sorted)
        windows: List[Dict[str, Any]] = []

        if n < min_steps_required:
            return windows

        # Iterate possible index timestamps
        for i in range(min_steps_required, n, stride_steps):
            t0 = pd.to_datetime(df_sorted.loc[i, time_col])
            win = HistoricalSequenceBuilder.extract_track_a_lookback_sequence(
                df_patient=df_sorted,
                index_timestamp=t0,
                lookback_hours=lookback_hours,
                time_col=time_col,
            )
            if win and win["sequence_length"] >= min_steps_required:
                windows.append(win)

        return windows
