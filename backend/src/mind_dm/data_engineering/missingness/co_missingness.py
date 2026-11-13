"""MIND-DM: Multivariate Co-Missingness Analysis Module.

Measures pairwise and multi-variable missingness dependencies, correlation matrices,
and structural co-absence patterns across clinical variables.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class CoMissingnessAnalyzer:
    """Analyzes multivariate co-occurrence of missing observations."""

    @staticmethod
    def compute_pairwise_comissingness(
        mask_a: np.ndarray,
        mask_b: np.ndarray,
    ) -> Dict[str, float]:
        """Compute contingency metrics and correlation between two observation masks.
        
        Note:
            mask = 1 (observed), mask = 0 (missing).
            We evaluate the missingness indicator R = (mask == 0).
        """
        r_a = (mask_a == 0).astype(int)
        r_b = (mask_b == 0).astype(int)

        n = len(r_a)
        if n == 0 or len(r_b) != n:
            raise ValueError("Mask arrays must be non-empty and of identical length")

        n11 = int(np.sum((r_a == 1) & (r_b == 1)))  # Both missing
        n10 = int(np.sum((r_a == 1) & (r_b == 0)))  # A missing, B observed
        n01 = int(np.sum((r_a == 0) & (r_b == 1)))  # A observed, B missing
        n00 = int(np.sum((r_a == 0) & (r_b == 0)))  # Both observed

        total_missing_union = n11 + n10 + n01
        jaccard = (n11 / total_missing_union) if total_missing_union > 0 else 0.0

        # Phi correlation
        denom = np.sqrt(float((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00)))
        if denom == 0:
            phi = 0.0
        else:
            phi = float((n11 * n00 - n10 * n01) / denom)

        return {
            "n_total": n,
            "both_missing_n11": n11,
            "a_missing_b_observed_n10": n10,
            "a_observed_b_missing_n01": n01,
            "both_observed_n00": n00,
            "jaccard_similarity": round(jaccard, 4),
            "phi_correlation": round(phi, 4),
        }

    @classmethod
    def compute_comissingness_matrix(
        cls,
        masks: Dict[str, np.ndarray],
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Generate pairwise Phi correlation and Jaccard similarity matrices.
        
        Returns:
            Tuple of (phi_dataframe, jaccard_dataframe)
        """
        vars_list = list(masks.keys())
        k = len(vars_list)
        phi_mat = np.zeros((k, k), dtype=np.float64)
        jaccard_mat = np.zeros((k, k), dtype=np.float64)

        for i in range(k):
            phi_mat[i, i] = 1.0
            jaccard_mat[i, i] = 1.0
            var_i = vars_list[i]
            for j in range(i + 1, k):
                var_j = vars_list[j]
                res = cls.compute_pairwise_comissingness(masks[var_i], masks[var_j])
                phi_mat[i, j] = res["phi_correlation"]
                phi_mat[j, i] = res["phi_correlation"]
                jaccard_mat[i, j] = res["jaccard_similarity"]
                jaccard_mat[j, i] = res["jaccard_similarity"]

        df_phi = pd.DataFrame(phi_mat, index=vars_list, columns=vars_list)
        df_jaccard = pd.DataFrame(jaccard_mat, index=vars_list, columns=vars_list)
        return df_phi, df_jaccard
