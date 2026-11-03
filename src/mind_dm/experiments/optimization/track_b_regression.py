"""MIND-DM: Track B Longitudinal HbA1c Regression Optimization Audit & Synthetic Runner.
Prompt 18/54: Audits Task B1 feasibility under optimization, preserving clinical validity invariants.
"""

from typing import Dict, Any, List
import numpy as np

from mind_dm.optimization.study_manager import OptimizationStudyManager
from mind_dm.optimization.objective_factory import BoostingObjectiveFactory
from mind_dm.optimization.model_selection import BoostingModelSelector


class TrackBOptimizationRegressionRunner:
    """Audits Task B1 optimization eligibility and executes synthetic verification."""

    @staticmethod
    def audit_task_b1_feasibility() -> Dict[str, Any]:
        return {
            "task_id": "TASK_B1",
            "task_name": "Longitudinal Outpatient HbA1c Trajectory Forecasting",
            "status": "BLOCKED",
            "reason": (
                "UCI 130 is an acute episodic inpatient dataset lacking serial outpatient laboratory panels. "
                "Synthesizing outpatient visits from episodic admissions violates clinical validity. "
                "Hyperparameter optimization is strictly BLOCKED on unlinked inpatient records."
            ),
            "optimization_eligible": False,
        }

    @staticmethod
    def run_synthetic_optimization_benchmark(n_trials: int = 5) -> Dict[str, Any]:
        """Validates optimization machinery on synthetic longitudinal HbA1c schema."""
        np.random.seed(42)
        X_tr = np.random.randn(80, 5)
        y_tr = 7.5 + 0.4 * X_tr[:, 0] + np.random.randn(80) * 0.2
        X_va = np.random.randn(20, 5)
        y_va = 7.5 + 0.4 * X_va[:, 0] + np.random.randn(20) * 0.2

        manager = OptimizationStudyManager(storage_url="sqlite:///:memory:")
        selector = BoostingModelSelector()

        obj_fn = BoostingObjectiveFactory.create_regression_objective(
            model_family="lightgbm",
            X_train=X_tr,
            y_train=y_tr,
            X_val=X_va,
            y_val=y_va,
            metric_name="mae",
        )

        study_summary = manager.run_study(
            study_name="synthetic_hba1c_opt",
            objective_fn=obj_fn,
            n_trials=n_trials,
            study_timeout_seconds=30.0,
        )

        study = manager.get_study("synthetic_hba1c_opt")
        selected = selector.select_best_configuration(study, task_type="regression")

        return {
            "synthetic_study_summary": study_summary,
            "selected_configuration": selected,
            "verification_status": "SYNTHETIC_PIPELINE_VERIFIED",
        }
