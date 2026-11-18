"""Imputation subpackage for Objective 02."""

from typing import List

import numpy as np


def forward_fill_bounded(values: list[float], max_fill_steps: int = 4) -> list[float]:
    """Forward-fill missing slots up to a physiological horizon limit."""
    out = list(values)
    fill_count = 0
    last_valid = np.nan

    for i in range(len(out)):
        if out[i] is not None and not np.isnan(out[i]):
            last_valid = out[i]
            fill_count = 0
        elif not np.isnan(last_valid) and fill_count < max_fill_steps:
            out[i] = last_valid
            fill_count += 1
        else:
            out[i] = np.nan
    return out
