"""MIND-DM: Track B Continuous Regression Feasibility & Baseline Runner.

Audits continuous HbA1c regression (TASK_B1) and executes synthetic baseline validation.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.models.baselines import (
    LinearRegressionBaseline,
    RidgeRegressionBaseline,
    LassoRegressionBaseline,
    ElasticNetBaseline,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackBRegressionExperimentRunner:
    """Evaluates Track B continuous regression tasks and logs feasibility status."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def audit_task_b1_feasibility(self) -> Dict[str, Any]:
        """Audit and document the blocked status of continuous outpatient HbA1c regression."""
        return {
            "task_id": "TASK_B1",
            "task_name": "Continuous Outpatient HbA1c Regression (3, 6, 12 months)",
            "dataset": "uci_130",
            "track": "track_b",
            "status": "BLOCKED",
            "reason": (
                "UCI 130 is an acute episodic inpatient dataset lacking serial longitudinal outpatient panels. "
                "Only 18.1% of encounters have an entry HbA1c measured, and 0.0% have prospective follow-up panels. "
                "Predicting continuous prospective HbA1c without longitudinal linkage would require fabricating outcomes, "
                "violating scientific validity and project invariants."
            ),
            "recommendation": "Maintain BLOCKED status until an outpatient longitudinal cohort (e.g. CPRD or UK Biobank) is integrated.",
        }

    def run_synthetic_benchmark(self, n_samples: int = 500, random_seed: int = 42) -> List[Dict[str, Any]]:
        """Run statistical regression baselines on a controlled synthetic clinical dataset to verify model code."""
        rng = np.random.RandomState(random_seed)
        X = pd.DataFrame({
            "baseline_hba1c": rng.normal(8.2, 1.2, size=n_samples),
            "age": rng.uniform(30, 80, size=n_samples),
            "bmi": rng.normal(29.0, 4.5, size=n_samples),
            "duration_diabetes_years": rng.uniform(1, 25, size=n_samples),
        })
        # True simulated relationship with noise
        y = 0.85 * X["baseline_hba1c"] + 0.02 * X["duration_diabetes_years"] + rng.normal(0, 0.4, size=n_samples)

        train_size = int(n_samples * 0.7)
        X_train, y_train = X.iloc[:train_size], y.iloc[:train_size]
        X_test, y_test = X.iloc[train_size:], y.iloc[train_size:]

        models = [
            LinearRegressionBaseline(),
            RidgeRegressionBaseline(alpha=1.0),
            LassoRegressionBaseline(alpha=0.1),
            ElasticNetBaseline(alpha=0.1, l1_ratio=0.5),
        ]

        results = []
        for model in models:
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            metrics = BaselineEvaluator.evaluate_regression(y_test.to_numpy(), preds, units="%")
            results.append({
                "dataset": "synthetic_clinical_cohort",
                "track": "track_b",
                "task_id": "TASK_B1_SYNTHETIC_VERIFICATION",
                "model_id": model.model_id,
                "model_name": model.model_name,
                "n_samples": metrics["n_samples"],
                "mae": metrics["mae"],
                "rmse": metrics["rmse"],
                "r2": metrics["r2"],
            })

        return results
