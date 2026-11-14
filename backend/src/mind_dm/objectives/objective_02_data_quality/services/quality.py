"""Objective 02 (Data Quality) service.

Purpose
-------
Give the rest of the system one call that answers: *how much usable signal is in
this observation series, and where are the holes?*

Delegation
----------
* Missing-value detection and the missingness typology come from
  :class:`mind_dm.data_engineering.missingness.masks.MissingnessMaskGenerator`.
* Gap detection and wear-time aggregation come from
  :class:`mind_dm.data_engineering.missingness.gap_detection.GapDetector`.

This module adds no new statistics of its own beyond combining those results into
one assessment, so Objective 02 cannot disagree with the shared engines.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional, Sequence, Union

import numpy as np
import pandas as pd

from mind_dm.data_engineering.missingness.gap_detection import GapDetector
from mind_dm.data_engineering.missingness.masks import MissingnessMaskGenerator
from mind_dm.objectives.objective_02_data_quality.schemas.quality import (
    DataQualityAssessment,
)

#: Below this many usable observations, point estimates are not reported.
MIN_VALID_OBSERVATIONS: int = 12

#: Missing share above which the series is flagged as substantially incomplete.
HIGH_MISSING_RATE: float = 0.20

#: Gap length treated as a major sensor outage rather than a transmission blip.
MAJOR_OUTAGE_MINUTES: float = 120.0


class DataQualityService:
    """Assesses missingness, gaps and adequacy of a longitudinal observation series."""

    @staticmethod
    def assess_series(
        timestamps: Sequence[Union[datetime, str]],
        values: Sequence[Optional[float]],
        patient_id: str = "unidentified",
        expected_interval_minutes: float = 15.0,
        min_valid_observations: int = MIN_VALID_OBSERVATIONS,
        allow_zero: bool = False,
    ) -> DataQualityAssessment:
        """Assess one patient's series for missing values, gaps and adequacy.

        Args:
            timestamps: Observation timestamps, oldest or newest first.
            values: Observation values aligned positionally with ``timestamps``.
                ``None``/``NaN`` mark an absent reading; zero is treated as a
                sensor failure unless ``allow_zero`` is set.
            patient_id: Pseudonymous patient key used for reporting only.
            expected_interval_minutes: Nominal sampling cadence (15 minutes for CGM).
            min_valid_observations: Minimum usable readings before analysis.
            allow_zero: Pass through to the shared mask generator.

        Returns:
            A :class:`DataQualityAssessment` with missingness, gap statistics and
            plain-language quality notes.

        Raises:
            ValueError: If ``timestamps`` and ``values`` differ in length, or if no
                timestamps are supplied.
        """
        if len(timestamps) != len(values):
            raise ValueError(
                "timestamps and values must be positionally aligned: "
                f"got {len(timestamps)} timestamps and {len(values)} values."
            )
        if len(timestamps) == 0:
            raise ValueError("At least one timestamp is required to assess data quality.")

        mask, _states = MissingnessMaskGenerator.generate_cgm_mask(
            list(values), allow_zero=allow_zero
        )
        n_observations = int(len(mask))
        n_valid = int(np.asarray(mask).sum())
        missing_rate = round(1.0 - (n_valid / n_observations), 4) if n_observations else 0.0

        parsed_timestamps = pd.to_datetime(pd.Series(list(timestamps))).sort_values()
        observation_hours = 0.0
        if len(parsed_timestamps) > 1:
            observation_hours = (
                (parsed_timestamps.iloc[-1] - parsed_timestamps.iloc[0]).total_seconds()
                / 3600.0
            )

        gaps: List[dict[str, Any]] = GapDetector.detect_cgm_gaps(
            list(timestamps),
            expected_interval_minutes=expected_interval_minutes,
            gap_threshold_minutes=expected_interval_minutes * 1.25,
        )
        gap_summary = GapDetector.summarize_gaps(gaps, total_observation_hours=observation_hours)

        longest_gap = float(gap_summary["max_gap_duration_minutes"])
        is_sufficient = n_valid >= min_valid_observations

        notes = DataQualityService._quality_notes(
            n_valid=n_valid,
            n_observations=n_observations,
            missing_rate=missing_rate,
            longest_gap_minutes=longest_gap,
            gap_count=int(gap_summary["total_gaps"]),
            min_valid_observations=min_valid_observations,
        )

        return DataQualityAssessment(
            patient_id=patient_id,
            n_observations=n_observations,
            n_valid=n_valid,
            missing_rate=missing_rate,
            expected_interval_minutes=expected_interval_minutes,
            gap_count=int(gap_summary["total_gaps"]),
            total_gap_minutes=float(gap_summary["total_gap_duration_minutes"]),
            longest_gap_minutes=longest_gap,
            wear_completeness_ratio=round(
                float(gap_summary.get("sensor_wear_completeness_ratio", 1.0)), 4
            ),
            is_sufficient_for_analysis=is_sufficient,
            quality_notes=notes,
        )

    @staticmethod
    def _quality_notes(
        n_valid: int,
        n_observations: int,
        missing_rate: float,
        longest_gap_minutes: float,
        gap_count: int,
        min_valid_observations: int,
    ) -> List[str]:
        """Describe the issues in clinician-readable language."""
        notes: List[str] = []

        if n_valid < min_valid_observations:
            notes.append(
                f"Only {n_valid} of {n_observations} observations are usable, below the "
                f"{min_valid_observations}-reading minimum. Trend estimates are withheld."
            )

        if missing_rate >= HIGH_MISSING_RATE:
            notes.append(
                f"Missing values affect {missing_rate * 100:.1f}% of this series; "
                "completeness should be reviewed before modelling."
            )

        if longest_gap_minutes >= MAJOR_OUTAGE_MINUTES:
            notes.append(
                f"Longest unobserved interval is {longest_gap_minutes:.0f} minutes "
                f"(>= {MAJOR_OUTAGE_MINUTES:.0f}), consistent with a sensor outage."
            )
        elif gap_count:
            notes.append(
                f"{gap_count} sampling gap(s) detected; the largest is "
                f"{longest_gap_minutes:.0f} minutes."
            )

        return notes


#: Shared instance mirroring the module-level singleton convention in the backend.
data_quality_service = DataQualityService()


__all__ = [
    "HIGH_MISSING_RATE",
    "MAJOR_OUTAGE_MINUTES",
    "MIN_VALID_OBSERVATIONS",
    "DataQualityService",
    "data_quality_service",
]
