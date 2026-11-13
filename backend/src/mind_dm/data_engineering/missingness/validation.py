"""MIND-DM: Missingness Representation Validator Module.

Validates mathematical consistency of (X, M, Delta) triples, checks privacy constraints,
and enforces non-imputation invariants.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd


class MissingnessValidator:
    """Verifies internal consistency of missingness representations and privacy constraints."""

    @staticmethod
    def validate_x_m_delta_consistency(
        x: np.ndarray,
        m: np.ndarray,
        delta: np.ndarray,
    ) -> Tuple[bool, List[str]]:
        """Validate mathematical alignment between values X, mask M, and elapsed time Delta.
        
        Rules:
            1. Lengths of X, M, Delta must match identically.
            2. If M[i] == 1, X[i] must not be NaN.
            3. Delta[i] must be >= 0.0 (or NaN if timestamp unresolved).
            4. M[i] in {0, 1}.
        """
        errors = []
        n = len(x)
        if len(m) != n or len(delta) != n:
            return False, [f"Length mismatch: len(X)={n}, len(M)={len(m)}, len(Delta)={len(delta)}"]

        # Check mask values
        invalid_m = np.where(~np.isin(m, [0, 1]))[0]
        if len(invalid_m) > 0:
            errors.append(f"Mask M contains non-binary entries at indices: {invalid_m[:5].tolist()}")

        # Check M=1 -> X not NaN
        m1_indices = np.where(m == 1)[0]
        nan_under_m1 = [i for i in m1_indices if pd.isna(x[i])]
        if nan_under_m1:
            errors.append(f"X is NaN where mask M=1 at indices: {nan_under_m1[:5]}")

        # Check Delta >= 0
        valid_deltas = delta[~np.isnan(delta)]
        if len(valid_deltas) > 0 and np.any(valid_deltas < 0.0):
            errors.append("Negative elapsed time Delta detected")

        return len(errors) == 0, errors

    @staticmethod
    def verify_zero_not_treated_as_missing(
        values: np.ndarray,
        mask: np.ndarray,
        variable_name: str,
    ) -> Tuple[bool, Optional[str]]:
        """Confirm that valid zero measurements were not erroneously coded as missing."""
        zero_indices = np.where(values == 0.0)[0]
        if len(zero_indices) == 0:
            return True, None

        # If zero is valid, mask should be 1
        masked_zeros = np.where(mask[zero_indices] == 0)[0]
        if len(masked_zeros) > 0:
            return False, f"Variable '{variable_name}' has {len(masked_zeros)} zero values coded as missing (M=0)"

        return True, None

    @staticmethod
    def verify_non_imputation_invariant(
        original_df: pd.DataFrame,
        processed_df: pd.DataFrame,
        eval_cols: List[str],
    ) -> Tuple[bool, List[str]]:
        """Verify that missing values in original_df were not filled or interpolated in processed_df."""
        violations = []
        for col in eval_cols:
            if col not in original_df.columns or col not in processed_df.columns:
                continue
            orig_missing = original_df[col].isna().sum()
            proc_missing = processed_df[col].isna().sum()

            if proc_missing < orig_missing:
                violations.append(
                    f"Imputation detected in column '{col}': original missing={orig_missing}, processed missing={proc_missing}"
                )

        return len(violations) == 0, violations
