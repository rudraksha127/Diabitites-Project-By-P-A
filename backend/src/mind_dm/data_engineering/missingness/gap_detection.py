"""MIND-DM: Sensor & Observation Gap Detection Module.

Identifies, measures, and classifies temporal gaps across continuous and episodic observation streams.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class GapDetector:
    """Detects and characterizes unobserved intervals across clinical time series."""

    @staticmethod
    def detect_cgm_gaps(
        timestamps: Union[List[datetime], pd.Series, np.ndarray],
        expected_interval_minutes: float = 15.0,
        gap_threshold_minutes: float = 20.0,
    ) -> List[Dict[str, Any]]:
        """Detect gaps between consecutive observations exceeding threshold.
        
        Returns:
            List of detected gap records with start, end, duration, and classification.
        """
        dt_series = pd.Series(pd.to_datetime(timestamps)).sort_values().reset_index(drop=True)
        gaps: List[Dict[str, Any]] = []

        if len(dt_series) < 2:
            return gaps

        for i in range(1, len(dt_series)):
            t_prev = dt_series.iloc[i - 1]
            t_curr = dt_series.iloc[i]
            diff_min = (t_curr - t_prev).total_seconds() / 60.0

            if diff_min >= gap_threshold_minutes:
                # Estimate missing readings based on nominal grid
                est_missing_readings = max(1, int(round(diff_min / expected_interval_minutes)) - 1)

                classification = "MINOR_TRANSMISSION_DROPOUT"
                if diff_min >= 1440.0:  # >= 24 hours
                    classification = "PROLONGED_SENSOR_DETACHMENT"
                elif diff_min >= 120.0:  # >= 2 hours
                    classification = "MAJOR_SENSOR_OUTAGE"
                elif diff_min >= 30.0:
                    classification = "MODERATE_SENSOR_GAP"

                gaps.append({
                    "gap_index": len(gaps),
                    "gap_start": t_prev,
                    "gap_end": t_curr,
                    "duration_minutes": round(diff_min, 2),
                    "duration_hours": round(diff_min / 60.0, 2),
                    "estimated_missing_samples": est_missing_readings,
                    "classification": classification,
                })

        return gaps

    @staticmethod
    def summarize_gaps(gaps: List[Dict[str, Any]], total_observation_hours: float) -> Dict[str, Any]:
        """Aggregate gap statistics and compute wear time availability."""
        if not gaps:
            return {
                "total_gaps": 0,
                "total_gap_duration_minutes": 0.0,
                "total_gap_duration_hours": 0.0,
                "mean_gap_duration_minutes": 0.0,
                "max_gap_duration_minutes": 0.0,
                "sensor_wear_completeness_ratio": 1.0,
                "gap_classifications": {},
            }

        durations = [g["duration_minutes"] for g in gaps]
        tot_gap_min = sum(durations)
        tot_gap_hrs = tot_gap_min / 60.0

        classes: Dict[str, int] = {}
        for g in gaps:
            c = g["classification"]
            classes[c] = classes.get(c, 0) + 1

        wear_ratio = max(0.0, min(1.0, (total_observation_hours - tot_gap_hrs) / max(total_observation_hours, 1e-6)))

        return {
            "total_gaps": len(gaps),
            "total_gap_duration_minutes": round(tot_gap_min, 2),
            "total_gap_duration_hours": round(tot_gap_hrs, 2),
            "mean_gap_duration_minutes": round(float(np.mean(durations)), 2),
            "max_gap_duration_minutes": round(float(np.max(durations)), 2),
            "sensor_wear_completeness_ratio": round(wear_ratio, 4),
            "gap_classifications": classes,
        }
