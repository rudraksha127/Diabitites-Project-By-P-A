"""Normalization subpackage for Objective 02."""

from typing import List

import numpy as np


def robust_median_iqr_scale(values: list[float]) -> list[float]:
    """Perform outlier-robust normalization using median and interquartile range."""
    valid = [v for v in values if v is not None and not np.isnan(v)]
    if not valid:
        return values
    med = float(np.median(valid))
    q75, q25 = np.percentile(valid, [75, 25])
    iqr = float(q75 - q25) if (q75 - q25) > 1e-6 else 1.0
    return [(v - med) / iqr if (v is not None and not np.isnan(v)) else np.nan for v in values]
