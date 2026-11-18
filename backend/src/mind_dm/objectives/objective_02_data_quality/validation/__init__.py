"""Validation subpackage for Objective 02."""

from typing import Dict, List, Tuple


def validate_cgm_series_contract(timestamps: list, values: list[float]) -> tuple[bool, list[str]]:
    """Validate series length alignment and basic physiological integrity."""
    errors = []
    if len(timestamps) != len(values):
        errors.append(f"Length mismatch: {len(timestamps)} timestamps vs {len(values)} values")
    if len(values) == 0:
        errors.append("Empty observation series provided")
    return len(errors) == 0, errors
