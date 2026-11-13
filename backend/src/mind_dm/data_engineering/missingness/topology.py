"""MIND-DM: Missingness Topology Analysis Module.

Characterizes missingness structures: isolated, consecutive, block, intermittent,
time-dependent, and patient-specific topologies across clinical observation streams.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class MissingnessTopologyAnalyzer:
    """Extracts run-length topologies and spatial-temporal missingness structures."""

    @staticmethod
    def extract_missing_runs(mask: np.ndarray) -> List[Dict[str, int]]:
        """Identify runs of consecutive unobserved points (M == 0).
        
        Returns:
            List of dicts with 'start_idx', 'end_idx', and 'run_length'.
        """
        runs: List[Dict[str, int]] = []
        n = len(mask)
        in_run = False
        start_idx = 0

        for i in range(n):
            if mask[i] == 0:
                if not in_run:
                    in_run = True
                    start_idx = i
            else:
                if in_run:
                    in_run = False
                    runs.append({
                        "start_idx": start_idx,
                        "end_idx": i - 1,
                        "run_length": i - start_idx,
                    })

        if in_run:
            runs.append({
                "start_idx": start_idx,
                "end_idx": n - 1,
                "run_length": n - start_idx,
            })

        return runs

    @classmethod
    def classify_topology(
        cls,
        mask: np.ndarray,
        block_threshold: int = 8,
    ) -> Dict[str, Any]:
        """Classify missingness runs into Isolated, Consecutive, and Block categories.
        
        Args:
            mask: Binary indicator array (1=observed, 0=missing).
            block_threshold: Minimum run length defining a block outage (default 8 readings = 2 hrs).
            
        Returns:
            Dictionary of topology statistics.
        """
        runs = cls.extract_missing_runs(mask)
        total_missing = int(np.sum(mask == 0))
        total_obs = len(mask)

        isolated_runs = [r for r in runs if r["run_length"] == 1]
        consecutive_runs = [r for r in runs if 1 < r["run_length"] < block_threshold]
        block_runs = [r for r in runs if r["run_length"] >= block_threshold]

        isolated_count = len(isolated_runs)
        consecutive_count = len(consecutive_runs)
        block_count = len(block_runs)

        isolated_points = isolated_count
        consecutive_points = sum(r["run_length"] for r in consecutive_runs)
        block_points = sum(r["run_length"] for r in block_runs)

        return {
            "total_observations": total_obs,
            "total_missing_points": total_missing,
            "overall_missing_rate": round(total_missing / max(total_obs, 1), 4),
            "total_missing_episodes": len(runs),
            "isolated": {
                "episode_count": isolated_count,
                "total_points": isolated_points,
                "percentage_of_missing": round(isolated_points / max(total_missing, 1) * 100, 2),
            },
            "consecutive": {
                "episode_count": consecutive_count,
                "total_points": consecutive_points,
                "percentage_of_missing": round(consecutive_points / max(total_missing, 1) * 100, 2),
                "mean_run_length": round(float(np.mean([r["run_length"] for r in consecutive_runs])) if consecutive_runs else 0.0, 2),
            },
            "block": {
                "episode_count": block_count,
                "total_points": block_points,
                "percentage_of_missing": round(block_points / max(total_missing, 1) * 100, 2),
                "max_run_length": max([r["run_length"] for r in block_runs], default=0),
            },
            "run_lengths": [r["run_length"] for r in runs],
        }

    @classmethod
    def analyze_patient_cohort_topology(
        cls,
        df: pd.DataFrame,
        patient_col: str,
        variable_col: str,
        mask: Optional[np.ndarray] = None,
        block_threshold: int = 8,
    ) -> Dict[str, Any]:
        """Aggregate topology metrics across a clinical patient cohort."""
        if mask is None:
            m = np.where(df[variable_col].isna(), 0, 1)
        else:
            m = mask

        patient_keys = df[patient_col].unique()
        patient_summaries: List[Dict[str, Any]] = []

        for pat in patient_keys:
            idx = df[df[patient_col] == pat].index.to_numpy()
            pat_mask = m[idx]
            topo = cls.classify_topology(pat_mask, block_threshold=block_threshold)
            topo["patient_key"] = pat
            patient_summaries.append(topo)

        tot_patients = len(patient_keys)
        pats_with_isolated = sum(1 for p in patient_summaries if p["isolated"]["episode_count"] > 0)
        pats_with_consecutive = sum(1 for p in patient_summaries if p["consecutive"]["episode_count"] > 0)
        pats_with_block = sum(1 for p in patient_summaries if p["block"]["episode_count"] > 0)

        all_runs = [r for p in patient_summaries for r in p["run_lengths"]]

        return {
            "total_patients": tot_patients,
            "cohort_total_observations": len(df),
            "cohort_total_missing": int(np.sum(m == 0)),
            "patients_affected_isolated": pats_with_isolated,
            "patients_affected_consecutive": pats_with_consecutive,
            "patients_affected_block": pats_with_block,
            "cohort_run_length_distribution": {
                "p25": float(np.percentile(all_runs, 25)) if all_runs else 0.0,
                "median": float(np.median(all_runs)) if all_runs else 0.0,
                "p75": float(np.percentile(all_runs, 75)) if all_runs else 0.0,
                "max": int(np.max(all_runs)) if all_runs else 0,
            },
            "patient_metrics": patient_summaries,
        }
