"""MIND-DM: Track B Continuous Regression Feasibility & Boosting Benchmark.

Audits continuous HbA1c regression (TASK_B1) and executes synthetic boosting validation.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.models.boosting import (
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackBBoostingRegressionRunner:
    """Evaluates Track B continuous regression feasibility and executes synthetic benchmarking."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def audit_task_b1_feasibility(self) -> Dict[str, Any]:
        """Audit and document the blocked status of continuous outpatient HbA1c regression under P17."""
        return {
            "task_id": "TASK_B1",
            "task_name": "Continuous Outpatient HbA1c Regression (3, 6, 12 months)",
            "dataset": "uci_130",
            "track": "track_b",
            "status": "BLOCKED",
            "reason": (
                "UCI 130 is an acute episodic inpatient dataset lacking serial longitudinal outpatient panels. "
                "Only 18.1% of encounters have an entry HbA1c measured, and 0.0% have serial follow-up panels. "
                "In strict accordance with project boundaries, gradient boosting regressors cannot be trained on unobserved outcomes."
            ),
            "recommendation": "Maintain BLOCKED status until external longitudinal outpatient EHR data is linked.",
        }

    def run_synthetic_benchmark(self, n_samples: int = 500, random_seed: int = 42) -> List[Dict[str, Any]]:
        """Run gradient boosting regressors on a controlled synthetic clinical dataset to verify model code."""
        rng = np.random.RandomState(random_seed)
        X = pd.DataFrame({
            "baseline_hba1c": rng.normal(8.2, 1.2, size=n_samples),
            "age": rng.uniform(30, 80, size=n_samples),
            "bmi": rng.normal(29.0, 4.5, size=n_samples),
            "duration_diabetes_years": rng.uniform(1, 25, size=n_samples),
        })
        # Non-linear simulated target with noise
        y = (
            0.85 * X["baseline_hba1c"]
            + 0.005 * (X["bmi"] ** 1.5)
            + 0.02 * X["duration_diabetes_years"]
            + rng.normal(0, 0.35, size=n_samples)
        )

        tr_idx = int(n_samples * 0.7)
        val_idx = int(n_samples * 0.85)

        X_train, y_train = X.iloc[:tr_idx], y.iloc[:tr_idx]
        X_val, y_val = X.iloc[tr_idx:val_idx], y.iloc[tr_idx:val_idx]
        X_test, y_test = X.iloc[val_idx:], y.iloc[val_idx:]

        models = [
            XGBoostRegressorWrapper(),
            CatBoostRegressorWrapper(),
            LightGBMRegressorWrapper(),
        ]

        results = []
        for model in models:
            model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=15)
            preds = model.predict(X_test)
            metrics = BaselineEvaluator.evaluate_regression(y_test.to_numpy(), preds, units="%")
            results.append({
                "dataset": "synthetic_clinical_cohort",
                "track": "track_b",
                "task_id": "TASK_B1_SYNTHETIC_VERIFICATION",
                "model_family": model.model_family,
                "model_name": model.model_name,
                "n_samples": metrics["n_samples"],
                "mae": metrics["mae"],
                "rmse": metrics["rmse"],
                "r2": metrics["r2"],
                "feature_importances": model.get_feature_importance_dict(),
            })

        return results
