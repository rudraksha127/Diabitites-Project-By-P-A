"""Timestamp and irregular cadence handling subpackage for Objective 02."""

from datetime import datetime, timedelta
from typing import List


def detect_sampling_irregularities(timestamps: List[datetime], expected_interval_min: float = 15.0) -> List[int]:
    """Identify indices where sampling delta departs significantly from nominal cadence."""
    irregular_indices: List[int] = []
    nominal_delta = timedelta(minutes=expected_interval_min)
    tolerance = timedelta(minutes=expected_interval_min * 0.5)

    for i in range(1, len(timestamps)):
        delta = timestamps[i] - timestamps[i - 1]
        if abs(delta - nominal_delta) > tolerance:
            irregular_indices.append(i)
    return irregular_indices
