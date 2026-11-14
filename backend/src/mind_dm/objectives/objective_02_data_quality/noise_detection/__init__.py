"""Noise and artifact detection subpackage for Objective 02."""

from typing import List


def detect_rate_of_change_artifacts(values: List[float], max_roc_per_minute: float = 5.0, interval_min: float = 15.0) -> List[int]:
    """Flag physiological impossibilities in sensor rate of change."""
    flagged: List[int] = []
    max_step = max_roc_per_minute * interval_min
    for i in range(1, len(values)):
        if values[i] is not None and values[i - 1] is not None:
            if abs(values[i] - values[i - 1]) > max_step:
                flagged.append(i)
    return flagged
