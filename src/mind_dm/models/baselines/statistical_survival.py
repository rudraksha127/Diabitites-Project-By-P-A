"""MIND-DM: Statistical Survival Baseline Models.

Provides:
1. KaplanMeierBaseline: Non-parametric survival curve estimator.
2. CoxProportionalHazardsBaseline: Proportional hazards model for time-to-event
   endpoints (MACE, DKD, Retinopathy).
"""

from typing import Any, Dict, Optional, Tuple, Union
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from mind_dm.models.baselines.base import BaseBaselineModel


class KaplanMeierBaseline(BaseBaselineModel):
    """Non-parametric Kaplan-Meier survival estimator."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            model_id="BASELINE_KAPLAN_MEIER",
            model_name="Kaplan-Meier Survival Estimator",
            config=config,
        )
        self.timeline: Optional[np.ndarray] = None
        self.survival_probabilities: Optional[np.ndarray] = None

    def fit(
        self,
        durations: Union[np.ndarray, pd.Series],
        events: Union[np.ndarray, pd.Series],
    ) -> "KaplanMeierBaseline":
        t = np.asarray(durations, dtype=float)
        e = np.asarray(events, dtype=int)

        order = np.argsort(t)
        t_sorted = t[order]
        e_sorted = e[order]

        unique_times = np.unique(t_sorted)
        surv_prob = 1.0
        timeline_list = [0.0]
        prob_list = [1.0]

        n_at_risk = len(t_sorted)
        for ut in unique_times:
            n_events = np.sum((t_sorted == ut) & (e_sorted == 1))
            n_censored = np.sum((t_sorted == ut) & (e_sorted == 0))
            if n_at_risk > 0:
                surv_prob *= (1.0 - n_events / n_at_risk)
            timeline_list.append(ut)
            prob_list.append(surv_prob)
            n_at_risk -= (n_events + n_censored)

        self.timeline = np.array(timeline_list)
        self.survival_probabilities = np.array(prob_list)
        self.is_fitted = True
        return self

    def predict_survival_at(self, t_query: float) -> float:
        if not self.is_fitted or self.timeline is None:
            raise RuntimeError("KaplanMeier must be fitted before predict.")
        idx = np.searchsorted(self.timeline, t_query, side="right") - 1
        idx = max(0, min(idx, len(self.survival_probabilities) - 1))
        return float(self.survival_probabilities[idx])

    def predict(self, durations: Union[np.ndarray, pd.Series]) -> np.ndarray:
        t_arr = np.asarray(durations, dtype=float)
        return np.array([self.predict_survival_at(t) for t in t_arr])


class CoxProportionalHazardsBaseline(BaseBaselineModel):
    """Cox Proportional Hazards model using partial likelihood maximization."""

    def __init__(self, alpha: float = 0.01, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            model_id="BASELINE_COX_PH",
            model_name="Cox Proportional Hazards Model",
            config=config,
        )
        self.alpha = float(alpha)
        self.coefficients: Optional[np.ndarray] = None
        self.feature_names: Optional[list] = None

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        durations: Union[np.ndarray, pd.Series],
        events: Union[np.ndarray, pd.Series],
    ) -> "CoxProportionalHazardsBaseline":
        if isinstance(X, pd.DataFrame):
            self.feature_names = list(X.columns)
            X_arr = X.to_numpy(dtype=float)
        else:
            X_arr = np.asarray(X, dtype=float)

        t_arr = np.asarray(durations, dtype=float)
        e_arr = np.asarray(events, dtype=int)

        # Sort descending by duration for efficient Breslow partial likelihood
        order = np.argsort(-t_arr)
        X_sort = X_arr[order]
        e_sort = e_arr[order]

        n_samples, n_features = X_sort.shape

        def neg_log_partial_likelihood(beta: np.ndarray) -> float:
            risk_scores = np.dot(X_sort, beta)
            # Clip to prevent numerical overflow
            risk_scores = np.clip(risk_scores, -30.0, 30.0)
            exp_risk = np.exp(risk_scores)
            cum_exp_risk = np.cumsum(exp_risk)

            log_lik = 0.0
            for i in range(n_samples):
                if e_sort[i] == 1:
                    log_lik += risk_scores[i] - np.log(cum_exp_risk[i] + 1e-12)

            l2_reg = 0.5 * self.alpha * np.sum(beta**2)
            return -(log_lik - l2_reg)

        beta_init = np.zeros(n_features)
        res = minimize(neg_log_partial_likelihood, beta_init, method="BFGS")
        self.coefficients = res.x
        self.is_fitted = True
        return self

    def predict_risk_score(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted or self.coefficients is None:
            raise RuntimeError("Model must be fitted before predict.")
        X_arr = X.to_numpy(dtype=float) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=float)
        clean_X = np.nan_to_num(X_arr, nan=0.0)
        return np.dot(clean_X, self.coefficients)

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        return self.predict_risk_score(X)

    @staticmethod
    def calculate_c_index(risk_scores: np.ndarray, durations: np.ndarray, events: np.ndarray) -> float:
        """Calculate Harrell's Concordance Index (C-index)."""
        n = len(durations)
        concordant = 0.0
        permissible = 0.0

        for i in range(n):
            for j in range(i + 1, n):
                if durations[i] < durations[j] and events[i] == 1:
                    permissible += 1.0
                    if risk_scores[i] > risk_scores[j]:
                        concordant += 1.0
                    elif risk_scores[i] == risk_scores[j]:
                        concordant += 0.5
                elif durations[j] < durations[i] and events[j] == 1:
                    permissible += 1.0
                    if risk_scores[j] > risk_scores[i]:
                        concordant += 1.0
                    elif risk_scores[j] == risk_scores[i]:
                        concordant += 0.5

        return (concordant / permissible) if permissible > 0 else 0.5
