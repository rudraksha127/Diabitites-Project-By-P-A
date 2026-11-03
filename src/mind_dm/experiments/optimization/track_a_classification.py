"""MIND-DM: Track A Acute Event Classification Optimization Runner.
Prompt 18/54: Optimizes XGBoost, CatBoost, and LightGBM for Hypoglycemia and Hyperglycemia events,
applies model selection policy, freezes best parameters, and evaluates on untouched test sets.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.optimization.study_manager import OptimizationStudyManager
from mind_dm.optimization.objective_factory import BoostingObjectiveFactory
from mind_dm.optimization.model_selection import BoostingModelSelector
from mind_dm.models.boosting.model_factory import BoostingModelFactory
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackAOptimizationClassificationRunner:
    """Executes hyperparameter optimization studies for Track A acute glycemic event detection."""

    def __init__(
        self,
        data_root: Path = Path("data/model_ready"),
        storage_dir: Path = Path("artifacts/optimization/p18/study_summaries"),
    ):
        self.data_root = data_root
        self.study_manager = OptimizationStudyManager(storage_dir=storage_dir)
        self.selector = BoostingModelSelector()

    def load_split(self, dataset_slug: str, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        feat_path = self.data_root / "track_a" / dataset_slug / split / "tabular_features.parquet"
        label_path = self.data_root / "labels" / dataset_slug / split / "prediction_labels.parquet"
        if not feat_path.exists() or not label_path.exists():
            raise FileNotFoundError(f"Missing data files: {feat_path} or {label_path}")
        return pd.read_parquet(feat_path), pd.read_parquet(label_path)

    def optimize_and_evaluate(
        self,
        datasets: Optional[List[str]] = None,
        model_families: Optional[List[str]] = None,
        n_trials: int = 15,
        save_artifacts_dir: Optional[Path] = None,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        target_datasets = datasets or ["shanghai_t2dm"]
        target_models = model_families or ["xgboost", "catboost", "lightgbm"]

        # Focused optimization on 30m key events
        tasks_config = [
            ("TASK_A3", "hypo_any_event", "hypo_any_event_30m", 30),
            ("TASK_A4", "hyper_l1_event", "hyper_l1_event_30m", 30),
        ]

        study_summaries: List[Dict[str, Any]] = []
        test_evaluations: List[Dict[str, Any]] = []

        for ds in target_datasets:
            df_train_feat, df_train_labels = self.load_split(ds, "train")
            df_val_feat, df_val_labels = self.load_split(ds, "validation")
            df_test_feat, df_test_labels = self.load_split(ds, "test")

            for task_id, event_type, target_col, H in tasks_config:
                if target_col not in df_test_labels.columns:
                    continue

                train_valid = ~df_train_labels[target_col].isna()
                val_valid = ~df_val_labels[target_col].isna()
                test_valid = ~df_test_labels[target_col].isna()

                X_train = df_train_feat[train_valid].reset_index(drop=True)
                y_train = df_train_labels.loc[train_valid, target_col].to_numpy(dtype=int)

                X_val = df_val_feat[val_valid].reset_index(drop=True)
                y_val = df_val_labels.loc[val_valid, target_col].to_numpy(dtype=int)

                X_test = df_test_feat[test_valid].reset_index(drop=True)
                y_test = df_test_labels.loc[test_valid, target_col].to_numpy(dtype=int)

                for mf in target_models:
                    study_name = f"p18_opt_{ds}_{task_id}_{H}m_{mf}"
                    print(f"[*] Running Optuna classification study: {study_name} ({n_trials} trials)...")

                    obj_fn = BoostingObjectiveFactory.create_classification_objective(
                        model_family=mf,
                        X_train=X_train,
                        y_train=y_train,
                        X_val=X_val,
                        y_val=y_val,
                        metric_name="auroc",
                        random_state=42,
                    )

                    summary = self.study_manager.run_study(
                        study_name=study_name,
                        objective_fn=obj_fn,
                        direction="maximize",
                        n_trials=n_trials,
                        trial_timeout_seconds=45.0,
                        study_timeout_seconds=180.0,
                        seed=42,
                    )
                    study_summaries.append(summary)

                    study = self.study_manager.get_study(study_name)
                    selected_info = self.selector.select_best_configuration(study, task_type="classification")

                    best_params = selected_info["selected_params"]
                    final_model = BoostingModelFactory.create_model(
                        model_family=mf,
                        task_type="classification",
                        hyperparams=best_params,
                        random_state=42,
                    )
                    final_model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=20)
                    test_preds = final_model.predict(X_test)
                    test_probs = final_model.predict_proba(X_test)[:, 1]

                    metrics = BaselineEvaluator.evaluate_classification(y_test, test_preds, y_prob=test_probs)

                    test_rec = {
                        "dataset": ds,
                        "track": "track_a",
                        "task_id": task_id,
                        "event_type": event_type,
                        "horizon_minutes": H,
                        "model_family": mf,
                        "model_name": f"Optimized {final_model.model_name}",
                        "study_name": study_name,
                        "configuration_hash": selected_info["configuration_hash"],
                        "best_validation_auroc": selected_info["selected_validation_value"],
                        "n_test_samples": metrics["n_samples"],
                        "n_pos": metrics["n_pos"],
                        "n_neg": metrics["n_neg"],
                        "prevalence_pct": metrics["prevalence_pct"],
                        "accuracy": metrics["accuracy"],
                        "precision": metrics["precision"],
                        "recall": metrics["recall"],
                        "specificity": metrics["specificity"],
                        "f1_score": metrics["f1_score"],
                        "auroc": metrics["auroc"],
                        "auprc": metrics["auprc"],
                        "brier_score": metrics["brier_score"],
                        "expected_calibration_error": metrics["expected_calibration_error"],
                        "optimized_hyperparameters": best_params,
                    }
                    test_evaluations.append(test_rec)

                    if save_artifacts_dir:
                        save_artifacts_dir.mkdir(parents=True, exist_ok=True)
                        model_path = save_artifacts_dir / f"{ds}_{task_id}_{H}m_{mf}_optimized.joblib"
                        final_model.save(model_path)

        return study_summaries, test_evaluations
