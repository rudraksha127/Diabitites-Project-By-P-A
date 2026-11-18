"""Preprocessing facade for Objective 02 Data Quality."""

from typing import List, Tuple

import numpy as np


def clean_signal_series(values: list[float], min_val: float = 20.0, max_val: float = 600.0) -> list[float]:
    """Clamp extreme sensor outliers and sanitize invalid readings."""
    return [v if (v is not None and min_val <= v <= max_val) else np.nan for v in values]
