"""Drift detection and operational monitoring subpackage for Objective 05."""

from typing import Dict, List

import numpy as np


def detect_distributional_drift(baseline_distribution: list[float], current_distribution: list[float]) -> dict[str, float]:
    """Calculate Kolmogorov-Smirnov drift proxy between baseline and serving distributions."""
    if not baseline_distribution or not current_distribution:
        return {"drift_detected": 0.0, "p_value_proxy": 1.0}
    b_mean, c_mean = np.mean(baseline_distribution), np.mean(current_distribution)
    delta_rel = abs(c_mean - b_mean) / (abs(b_mean) + 1e-6)
    return {"relative_mean_shift": round(float(delta_rel), 4), "drift_detected": float(delta_rel > 0.15)}
