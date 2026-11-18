"""Feature engineering subpackage for Objective 03 Medication Response."""

from typing import Dict, List

import numpy as np


def compute_glycemic_variability_features(values: list[float]) -> dict[str, float]:
    """Compute standard glycemic variability metrics: mean, SD, and CV."""
    valid = [v for v in values if v is not None and not np.isnan(v)]
    if not valid:
        return {"mean": 0.0, "std": 0.0, "cv": 0.0}
    mean = float(np.mean(valid))
    std = float(np.std(valid))
    cv = (std / mean * 100.0) if mean > 0 else 0.0
    return {"mean": round(mean, 2), "std": round(std, 2), "cv": round(cv, 2)}
