"""MIND-DM: Missingness Mechanism Analysis Module.

Evaluates empirical evidence for MCAR, MAR, and MNAR hypotheses across
longitudinal observations while explicitly documenting epistemic boundaries.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from scipy import stats


class MissingnessMechanismAnalyzer:
    """Investigates empirical associations with observation availability."""

    @staticmethod
    def test_cgm_missingness_dependence_on_prior_state(
        timestamps: Union[List[pd.Timestamp], pd.Series],
        glucose_values: Union[List[float], pd.Series],
    ) -> Dict[str, Any]:
        """Test whether continuous sensor missingness depends on prior observed glucose (MAR evidence).
        
        Evaluates whether glucose level at time t-1 predicts whether time t is observed.
        """
        df = pd.DataFrame({
            "timestamp": pd.to_datetime(timestamps),
            "glucose": pd.to_numeric(glucose_values, errors="coerce"),
        }).sort_values("timestamp").reset_index(drop=True)

        df["is_missing"] = df["glucose"].isna().astype(int)
        df["prior_glucose"] = df["glucose"].shift(1)

        # Drop first row and rows where prior is also missing
        valid_pairs = df.dropna(subset=["prior_glucose"])

        if len(valid_pairs) < 30:
            return {
                "status": "INSUFFICIENT_PAIRS",
                "sample_size": len(valid_pairs),
                "epistemic_warning": "MCAR/MAR/MNAR cannot be identified from observed data alone.",
            }

        missing_cohort = valid_pairs[valid_pairs["is_missing"] == 1]["prior_glucose"]
        observed_cohort = valid_pairs[valid_pairs["is_missing"] == 0]["prior_glucose"]

        # Two-sample t-test / Mann-Whitney U test
        t_stat, p_val = stats.ttest_ind(
            missing_cohort, observed_cohort, equal_var=False, nan_policy="omit"
        )

        return {
            "sample_size": len(valid_pairs),
            "n_prior_to_missing": len(missing_cohort),
            "n_prior_to_observed": len(observed_cohort),
            "mean_glucose_prior_to_missing": round(float(missing_cohort.mean()), 2) if len(missing_cohort) else None,
            "mean_glucose_prior_to_observed": round(float(observed_cohort.mean()), 2) if len(observed_cohort) else None,
            "t_statistic": round(float(t_stat), 4) if not np.isnan(t_stat) else None,
            "p_value": float(p_val) if not np.isnan(p_val) else None,
            "hypothesis_interpretation": (
                "Plausible MAR dependence on prior glycemic state" if (p_val is not None and p_val < 0.05)
                else "No significant bivariate association between prior glucose and missingness (consistent with MCAR under evaluated model)"
            ),
            "epistemic_limitation": "Statistically rejecting independence does NOT rule out unobserved MNAR drivers (e.g. severe nocturnal drops causing sensor compression).",
        }

    @staticmethod
    def test_categorical_missingness_association(
        df: pd.DataFrame,
        covariate_col: str,
        missing_target_col: str,
    ) -> Dict[str, Any]:
        """Test association between a clinical covariate and missingness indicator using Chi-Square."""
        if covariate_col not in df.columns or missing_target_col not in df.columns:
            return {"status": "COLUMN_NOT_FOUND"}

        is_missing = df[missing_target_col].isna() | (df[missing_target_col].astype(str).str.lower().isin(["none", "?", "nan", ""]))
        contingency = pd.crosstab(df[covariate_col].astype(str), is_missing)

        chi2, p_val, dof, _ = stats.chi2_contingency(contingency)

        return {
            "covariate": covariate_col,
            "target": missing_target_col,
            "contingency_table": contingency.to_dict(),
            "chi2_statistic": round(float(chi2), 4),
            "degrees_of_freedom": int(dof),
            "p_value": float(p_val),
            "is_statistically_significant": bool(p_val < 0.05),
            "mechanism_commentary": (
                f"Missingness of {missing_target_col} varies significantly across {covariate_col} categories (MAR candidate)."
                if p_val < 0.05 else f"Missingness of {missing_target_col} appears independent of {covariate_col}."
            ),
        }
