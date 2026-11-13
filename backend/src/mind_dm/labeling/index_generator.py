"""MIND-DM: Prediction Index Time Anchor Generator.

Generates strictly causal prediction index timestamps (t0) for continuous telemetry
and episodic clinical encounters, enforcing historical lookback sufficiency.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


class PredictionIndexGenerator:
    """Generates valid prediction indices adhering to lookback sufficiency."""

    @staticmethod
    def generate_cgm_indices(
        df_telemetry: pd.DataFrame,
        lookback_steps: int = 96,
        stride_steps: int = 4,
        min_future_steps: int = 4,
        time_col: str = "event_time",
        patient_col: str = "patient_key",
    ) -> List[Dict[str, Any]]:
        """Identify candidate prediction indices t0 for continuous CGM streams.
        
        Args:
            df_telemetry: Patient telemetry sorted by timestamp.
            lookback_steps: Minimum number of historical observations required (e.g. 96 steps = 24h).
            stride_steps: Step increment between successive prediction indices.
            min_future_steps: Minimum subsequent future steps required for outcome assessment.
            time_col: Name of datetime column.
            patient_col: Name of patient identifier column.
            
        Returns:
            List of index dictionaries with patient_key, index_time, lookback_start, and future_end.
        """
        indices: List[Dict[str, Any]] = []

        for pat_key, df_pat in df_telemetry.groupby(patient_col, observed=True):
            df_sorted = df_pat.sort_values(time_col).reset_index(drop=True)
            n_rows = len(df_sorted)

            if n_rows < (lookback_steps + min_future_steps):
                continue

            for i in range(lookback_steps - 1, n_rows - min_future_steps, stride_steps):
                t0 = df_sorted.loc[i, time_col]
                lookback_start = df_sorted.loc[i - lookback_steps + 1, time_col]
                future_end = df_sorted.loc[min(i + min_future_steps, n_rows - 1), time_col]

                indices.append({
                    "patient_key": pat_key,
                    "index_step": i,
                    "prediction_index_time": pd.to_datetime(t0),
                    "lookback_start_time": pd.to_datetime(lookback_start),
                    "lookback_end_time": pd.to_datetime(t0),
                    "max_future_time": pd.to_datetime(future_end),
                })

        return indices

    @staticmethod
    def generate_inpatient_indices(
        df_encounters: pd.DataFrame,
        index_type: str = "DISCHARGE",
        admit_col: str = "admit_time",
        discharge_col: str = "discharge_time",
        patient_col: str = "patient_key",
        encounter_col: str = "encounter_id",
    ) -> List[Dict[str, Any]]:
        """Generate prediction indices for acute inpatient hospital encounters."""
        indices: List[Dict[str, Any]] = []

        for idx, row in df_encounters.iterrows():
            t0 = row[discharge_col] if index_type.upper() == "DISCHARGE" else row[admit_col]
            indices.append({
                "patient_key": row[patient_col],
                "encounter_id": row[encounter_col],
                "prediction_index_time": pd.to_datetime(t0),
                "admit_time": pd.to_datetime(row[admit_col]),
                "discharge_time": pd.to_datetime(row[discharge_col]),
                "index_type": index_type.upper(),
            })

        return indices
