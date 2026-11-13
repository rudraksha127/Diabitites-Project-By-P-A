"""MIND-DM: Logistic Regression & Rule-Based Classification Baseline Models.

Provides:
1. RuleBasedEventClassifier: Clinical threshold rule baseline.
2. LogisticRegressionBaseline: Logistic Regression with unweighted,
   L1/L2 regularized, and inverse-prevalence class-weighted configurations.
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from mind_dm.models.baselines.base import BaseBaselineModel


class RuleBasedEventClassifier(BaseBaselineModel):
    """Clinical heuristic threshold classification baseline."""

    def __init__(
        self,
        event_type: str = "hypoglycemia",  # "hypoglycemia", "hyperglycemia", "readmission", "severe_glycemia"
        threshold: float = 80.0,
        feature_col: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id=f"BASELINE_RULE_BASED_{event_type.upper()}",
            model_name=f"Rule-Based {event_type.capitalize()} Classifier",
            config=config,
        )
        self.event_type = event_type
        self.threshold = threshold
        self.feature_col = feature_col

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "RuleBasedEventClassifier":
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        probs = self.predict_proba(X)[:, 1]
        return (probs >= 0.5).astype(int)

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        n_samples = len(X)
        probs_pos = np.zeros(n_samples, dtype=float)

        if isinstance(X, pd.DataFrame):
            if self.event_type == "hypoglycemia":
                col = self.feature_col or ("last_glucose" if "last_glucose" in X.columns else X.columns[0])
                vals = X[col].to_numpy(dtype=float)
                # If glucose < threshold, high probability of hypo event
                probs_pos = np.where(vals <= self.threshold, 0.85, 0.05)
            elif self.event_type == "hyperglycemia":
                col = self.feature_col or ("last_glucose" if "last_glucose" in X.columns else X.columns[0])
                vals = X[col].to_numpy(dtype=float)
                # If glucose >= threshold, high probability of hyper event
                probs_pos = np.where(vals >= self.threshold, 0.85, 0.05)
            elif self.event_type == "readmission":
                # High risk if prior emergency or inpatient visits > 0
                if "number_inpatient" in X.columns:
                    inp = X["number_inpatient"].to_numpy(dtype=float)
                    probs_pos = np.where(inp > 0, 0.70, 0.10)
                else:
                    probs_pos = np.full(n_samples, 0.11)
            elif self.event_type == "severe_glycemia":
                # High risk if num_lab_procedures > 50 or high medication count
                if "num_lab_procedures" in X.columns:
                    labs = X["num_lab_procedures"].to_numpy(dtype=float)
                    probs_pos = np.where(labs > 50, 0.65, 0.10)
                else:
                    probs_pos = np.full(n_samples, 0.10)
            else:
                probs_pos = np.full(n_samples, 0.10)
        elif isinstance(X, np.ndarray):
            vals = X[:, -1] if X.ndim >= 2 else X
            if self.event_type == "hypoglycemia":
                probs_pos = np.where(vals <= self.threshold, 0.85, 0.05)
            elif self.event_type == "hyperglycemia":
                probs_pos = np.where(vals >= self.threshold, 0.85, 0.05)
            else:
                probs_pos = np.full(n_samples, 0.10)

        probs_neg = 1.0 - probs_pos
        return np.column_stack([probs_neg, probs_pos])


class LogisticRegressionBaseline(BaseBaselineModel):
    """Logistic Regression baseline with configurable penalties and class weights."""

    def __init__(
        self,
        penalty: Optional[str] = "l2",
        C: float = 1.0,
        class_weight: Optional[Union[str, Dict]] = None,
        solver: str = "lbfgs",
        max_iter: int = 1000,
        random_state: int = 42,
        config: Optional[Dict[str, Any]] = None,
    ):
        model_name = "Logistic Regression"
        if penalty == "l1":
            model_name = "L1 Regularized Logistic Regression"
            solver = "saga" if solver == "lbfgs" else solver
        elif class_weight == "balanced":
            model_name = "Class-Weighted Logistic Regression"

        super().__init__(
            model_id=f"BASELINE_LOGISTIC_{penalty or 'none'}_{class_weight or 'unweighted'}",
            model_name=model_name,
            config=config,
        )
        self.penalty = penalty
        self.C = float(C)
        self.class_weight = class_weight
        self.solver = solver
        self.max_iter = max_iter
        self.random_state = random_state

        self.model = LogisticRegression(
            penalty=self.penalty,
            C=self.C,
            class_weight=self.class_weight,
            solver=self.solver,
            max_iter=self.max_iter,
            random_state=self.random_state,
        )
        self.feature_names: Optional[list] = None
        self.classes_: Optional[np.ndarray] = None

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Union[np.ndarray, pd.Series]) -> "LogisticRegressionBaseline":
        if isinstance(X, pd.DataFrame):
            self.feature_names = list(X.columns)
            X_arr = X.to_numpy(dtype=float)
        else:
            X_arr = np.asarray(X, dtype=float)

        y_arr = np.asarray(y, dtype=float)
        valid = (~np.isnan(y_arr)) & (~np.isnan(X_arr).any(axis=1))
        if np.sum(valid) == 0:
            raise ValueError("No valid training samples available after NaN filtering.")

        X_clean = X_arr[valid]
        y_clean = y_arr[valid].astype(int)

        unique_classes = np.unique(y_clean)
        if len(unique_classes) < 2:
            # Degenerate single-class edge case: fallback to constant predictor
            self.classes_ = np.array([0, 1])
            self.is_fitted = True
            self._single_class = int(unique_classes[0])
            return self

        self._single_class = None
        self.model.fit(X_clean, y_clean)
        self.classes_ = self.model.classes_
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict.")
        if getattr(self, "_single_class", None) is not None:
            n_samples = len(X)
            return np.full(n_samples, self._single_class, dtype=int)

        X_arr = X.to_numpy(dtype=float) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=float)
        clean_X = np.nan_to_num(X_arr, nan=0.0)
        return self.model.predict(clean_X)

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict_proba.")
        n_samples = len(X)
        if getattr(self, "_single_class", None) is not None:
            probs = np.zeros((n_samples, 2), dtype=float)
            probs[:, self._single_class] = 1.0
            return probs

        X_arr = X.to_numpy(dtype=float) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=float)
        clean_X = np.nan_to_num(X_arr, nan=0.0)
        return self.model.predict_proba(clean_X)
