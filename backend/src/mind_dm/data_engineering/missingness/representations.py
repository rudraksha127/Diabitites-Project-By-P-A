"""MIND-DM: Missingness-Aware Feature Representation Module.

Constructs unified (X, M, Delta, Q, S) multidimensional representations
supporting both regularized dense tensor architectures and irregular event stream frameworks.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.canonical_schemas import MissingnessTypology


class MissingnessRepresentationEngine:
    """Builds model-compatible mathematical representations incorporating temporal gaps and masks."""

    @staticmethod
    def build_dense_tensor_representation(
        patient_series: pd.DataFrame,
        value_col: str,
        time_col: str,
        expected_interval_minutes: float = 15.0,
    ) -> Dict[str, np.ndarray]:
        """Construct regularized (X, M, Delta, S) vectors for a patient time series.
        
        Args:
            patient_series: DataFrame sorted chronologically for a single patient.
            value_col: Column containing continuous measurements.
            time_col: Column containing timestamp.
            expected_interval_minutes: Nominal grid resolution.
            
        Returns:
            Dictionary containing aligned numpy arrays:
                - X: Observed values (NaN for missing, NOT zero)
                - M: Binary observation mask (1=observed, 0=missing)
                - Delta: Elapsed time in minutes since last valid observation
                - S: Integer state code from MissingnessTypology
        """
        df = patient_series.sort_values(time_col).reset_index(drop=True)
        n = len(df)

        raw_vals = df[value_col].to_numpy(dtype=np.float64)
        timestamps = pd.to_datetime(df[time_col])

        x = raw_vals.copy()
        m = np.zeros(n, dtype=np.int32)
        delta = np.zeros(n, dtype=np.float64)
        s = np.full(n, 8, dtype=np.int32)  # 8 = SENSOR_GAP default

        last_valid_time: Optional[pd.Timestamp] = None

        for i in range(n):
            val = x[i]
            t = timestamps.iloc[i]

            if not np.isnan(val) and val > 0.0:
                m[i] = 1
                s[i] = 1  # 1 = PRESENT
                if last_valid_time is None:
                    delta[i] = 0.0
                else:
                    diff_min = (t - last_valid_time).total_seconds() / 60.0
                    delta[i] = max(0.0, diff_min)
                last_valid_time = t
            else:
                m[i] = 0
                s[i] = 8 if np.isnan(val) else 9  # 8 = SENSOR_GAP, 9 = SOURCE_FAILURE
                if last_valid_time is None:
                    delta[i] = 0.0
                else:
                    diff_min = (t - last_valid_time).total_seconds() / 60.0
                    delta[i] = max(0.0, diff_min)

        return {
            "X": x,
            "M": m,
            "Delta": delta,
            "S": s,
            "n_timesteps": n,
        }

    @staticmethod
    def build_irregular_event_representation(
        encounters_df: pd.DataFrame,
        patient_col: str,
        encounter_id_col: str,
        feature_cols: List[str],
    ) -> List[Dict[str, Any]]:
        """Construct sparse irregular event tuples for episodic encounters (Track B).
        
        Returns:
            List of structured encounter dictionaries with per-variable masks and state tags.
        """
        events: List[Dict[str, Any]] = []

        for _, row in encounters_df.iterrows():
            pat_id = row[patient_col]
            enc_id = row[encounter_id_col]

            var_payload: Dict[str, Any] = {}
            for col in feature_cols:
                raw_val = row.get(col)
                if raw_val is None or pd.isna(raw_val) or str(raw_val).strip() in ["?", "None", ""]:
                    obs_mask = 0
                    if str(raw_val).strip() == "None":
                        state = MissingnessTypology.NOT_MEASURED.value
                    elif str(raw_val).strip() == "?":
                        state = MissingnessTypology.UNKNOWN.value
                    else:
                        state = MissingnessTypology.NOT_RECORDED.value
                    val = None
                else:
                    obs_mask = 1
                    state = MissingnessTypology.PRESENT.value
                    val = raw_val

                var_payload[col] = {
                    "value": val,
                    "mask": obs_mask,
                    "state": state,
                }

            events.append({
                "patient_key": pat_id,
                "encounter_id": enc_id,
                "features": var_payload,
            })

        return events
