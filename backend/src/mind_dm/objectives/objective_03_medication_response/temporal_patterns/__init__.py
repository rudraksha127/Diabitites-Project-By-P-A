"""Temporal patterns subpackage for Objective 03."""

from typing import Dict, List

import numpy as np


def extract_diurnal_tir(values: list[float], nocturnal_mask: list[bool]) -> dict[str, float]:
    """Compute daytime vs nocturnal Time-in-Range (70-180 mg/dL)."""
    day_vals = [v for v, is_noc in zip(values, nocturnal_mask) if not is_noc and v is not None and not np.isnan(v)]
    noc_vals = [v for v, is_noc in zip(values, nocturnal_mask) if is_noc and v is not None and not np.isnan(v)]

    def calc_tir(arr):
        if not arr:
            return 0.0
        in_range = sum(1 for x in arr if 70.0 <= x <= 180.0)
        return round(in_range / float(len(arr)), 3)

    return {
        "daytime_tir": calc_tir(day_vals),
        "nocturnal_tir": calc_tir(noc_vals)
    }
