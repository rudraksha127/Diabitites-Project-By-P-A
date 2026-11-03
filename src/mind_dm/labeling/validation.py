"""MIND-DM: Label Validation & Quality Verification Suite.

Cross-validates generated label tables against task contracts, physiological boundaries,
and biostatistical integrity standards.
"""

from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class LabelValidator:
    """Automated validator for generated prediction labels."""

    @staticmethod
    def validate_regression_labels(
        df_labels: pd.DataFrame,
        target_col: str,
        min_physio_mg_dl: float = 20.0,
        max_physio_mg_dl: float = 600.0,
    ) -> Tuple[bool, List[str]]:
        """Validate continuous glucose regression target properties."""
        errors: List[str] = []
        valid_vals = df_labels[target_col].dropna()

        if len(valid_vals) == 0:
            errors.append(f"Target column '{target_col}' contains zero valid values.")
            return False, errors

        min_val = valid_vals.min()
        max_val = valid_vals.max()

        if min_val < min_physio_mg_dl:
            errors.append(f"Biophysically implausible glucose value: min {min_val} < {min_physio_mg_dl} mg/dL.")
        if max_val > max_physio_mg_dl:
            errors.append(f"Biophysically implausible glucose value: max {max_val} > {max_physio_mg_dl} mg/dL.")

        return (len(errors) == 0), errors

    @staticmethod
    def validate_binary_labels(
        df_labels: pd.DataFrame,
        target_col: str,
    ) -> Tuple[bool, List[str]]:
        """Validate binary event classification labels."""
        errors: List[str] = []
        valid_vals = df_labels[target_col].dropna().unique()

        invalid_vals = [v for v in valid_vals if v not in [0, 1, 0.0, 1.0]]
        if len(invalid_vals) > 0:
            errors.append(f"Binary target '{target_col}' contains non-binary values: {invalid_vals}.")

        return (len(errors) == 0), errors
