"""MIND-DM: Observation-Process Analysis Module.

Analyzes monitoring intensity, sampling frequency changes, and informative
observation dynamics across clinical trajectories.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class ObservationProcessAnalyzer:
    """Characterizes observational intensity and clinical sampling dynamics."""

    @staticmethod
    def analyze_post_event_monitoring_intensity(
        timestamps: Union[List[pd.Timestamp], pd.Series],
        glucose_values: Union[List[float], pd.Series],
        hypo_threshold: float = 70.0,
        hyper_threshold: float = 180.0,
        window_minutes: float = 120.0,
    ) -> Dict[str, Any]:
        """Analyze whether acute glycemic excursions alter subsequent monitoring frequency.
        
        Evaluates sampling density in the post-event window following hypoglycemia or hyperglycemia.
        """
        df = pd.DataFrame({
            "timestamp": pd.to_datetime(timestamps),
            "glucose": pd.to_numeric(glucose_values, errors="coerce"),
        }).sort_values("timestamp").reset_index(drop=True)

        n = len(df)
        if n < 10:
            return {"status": "INSUFFICIENT_DATA"}

        hypo_indices = df[df["glucose"] < hypo_threshold].index.tolist()
        hyper_indices = df[df["glucose"] > hyper_threshold].index.tolist()
        euglycemic_indices = df[(df["glucose"] >= hypo_threshold) & (df["glucose"] <= hyper_threshold)].index.tolist()

        def compute_post_window_counts(indices: List[int]) -> List[int]:
            counts = []
            for idx in indices:
                t0 = df.loc[idx, "timestamp"]
                t_end = t0 + pd.Timedelta(minutes=window_minutes)
                sub = df[(df["timestamp"] > t0) & (df["timestamp"] <= t_end)]
                counts.append(len(sub))
            return counts

        hypo_counts = compute_post_window_counts(hypo_indices)
        hyper_counts = compute_post_window_counts(hyper_indices)
        euglycemic_counts = compute_post_window_counts(euglycemic_indices[:min(len(euglycemic_indices), 500)])

        return {
            "window_minutes": window_minutes,
            "hypoglycemia_episodes": len(hypo_indices),
            "hyperglycemia_episodes": len(hyper_indices),
            "mean_readings_post_hypo": round(float(np.mean(hypo_counts)), 2) if hypo_counts else 0.0,
            "mean_readings_post_hyper": round(float(np.mean(hyper_counts)), 2) if hyper_counts else 0.0,
            "mean_readings_post_euglycemia": round(float(np.mean(euglycemic_counts)), 2) if euglycemic_counts else 0.0,
            "sampling_frequency_ratio_hypo_vs_baseline": round(float(np.mean(hypo_counts) / max(np.mean(euglycemic_counts), 1e-4)), 3) if hypo_counts and euglycemic_counts else 1.0,
        }

    @staticmethod
    def analyze_inpatient_testing_intensity(
        encounters_df: pd.DataFrame,
        admission_type_col: str = "admission_type_id",
        los_col: str = "length_of_stay_days",
        a1c_col: str = "a1c_result",
        num_labs_col: str = "num_lab_procedures",
    ) -> Dict[str, Any]:
        """Examine how inpatient laboratory testing intensity varies across care settings."""
        df = encounters_df.copy()
        total_encounters = len(df)

        is_tested = df[a1c_col].notna() & ~df[a1c_col].astype(str).str.lower().isin(["none", "nan", ""])
        a1c_tested = df[is_tested]
        a1c_test_rate = len(a1c_tested) / max(total_encounters, 1)

        # Testing rate by admission urgency
        subgroup_rates: Dict[str, Any] = {}
        if admission_type_col in df.columns:
            for adm_type, grp in df.groupby(admission_type_col):
                grp_tested = grp[grp[a1c_col].notna() & ~grp[a1c_col].astype(str).str.lower().isin(["none", "nan", ""])]
                subgroup_rates[str(adm_type)] = {
                    "encounter_count": len(grp),
                    "a1c_tested_count": len(grp_tested),
                    "testing_rate": round(len(grp_tested) / max(len(grp), 1), 4),
                    "mean_lab_procedures": round(float(grp[num_labs_col].astype(float).mean()), 2) if num_labs_col in grp else None,
                }

        return {
            "total_encounters": total_encounters,
            "overall_a1c_testing_rate": round(a1c_test_rate, 4),
            "testing_by_admission_type": subgroup_rates,
            "mean_total_lab_procedures": round(float(df[num_labs_col].astype(float).mean()), 2) if num_labs_col in df else None,
        }
