"""MIND-DM: Track A Glucose Forecasting Optimization Runner.
Prompt 18/54: Optimizes XGBoost, CatBoost, and LightGBM on training/validation partitions,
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


class TrackAOptimizationRegressionRunner:
    """Executes hyperparameter optimization studies for Track A prospective glucose forecasting."""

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
        horizons: Optional[List[int]] = None,
        model_families: Optional[List[str]] = None,
        n_trials: int = 15,
        save_artifacts_dir: Optional[Path] = None,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Executes studies across combinations of dataset, horizon, and algorithm.
        Returns:
            (study_summaries, final_test_evaluations)
        """
        target_datasets = datasets or ["shanghai_t2dm", "shanghai_t1dm"]
        target_horizons = horizons or [15, 30, 60]
        target_models = model_families or ["xgboost", "catboost", "lightgbm"]

        study_summaries: List[Dict[str, Any]] = []
        test_evaluations: List[Dict[str, Any]] = []

        for ds in target_datasets:
            df_train_feat, df_train_labels = self.load_split(ds, "train")
            df_val_feat, df_val_labels = self.load_split(ds, "validation")
            df_test_feat, df_test_labels = self.load_split(ds, "test")

            for H in target_horizons:
                target_col = f"target_glucose_{H}m"
                valid_col = f"is_valid_{H}m"

                # Filter valid instances
                tr_mask = df_train_labels[valid_col] == True
                val_mask = df_val_labels[valid_col] == True
                te_mask = df_test_labels[valid_col] == True

                X_train = df_train_feat[tr_mask].reset_index(drop=True)
                y_train = df_train_labels.loc[tr_mask, target_col].to_numpy(dtype=float)

                X_val = df_val_feat[val_mask].reset_index(drop=True)
                y_val = df_val_labels.loc[val_mask, target_col].to_numpy(dtype=float)

                X_test = df_test_feat[te_mask].reset_index(drop=True)
                y_test = df_test_labels.loc[te_mask, target_col].to_numpy(dtype=float)
                patients_test = df_test_labels.loc[te_mask, "patient_key"].to_numpy()

                for mf in target_models:
                    study_name = f"p18_opt_{ds}_{H}m_{mf}"
                    print(f"[*] Running Optuna study: {study_name} ({n_trials} trials)...")

                    # Objective operates strictly on train/val
                    obj_fn = BoostingObjectiveFactory.create_regression_objective(
                        model_family=mf,
                        X_train=X_train,
                        y_train=y_train,
                        X_val=X_val,
                        y_val=y_val,
                        metric_name="mae",
                        random_state=42,
                    )

                    summary = self.study_manager.run_study(
                        study_name=study_name,
                        objective_fn=obj_fn,
                        direction="minimize",
                        n_trials=n_trials,
                        trial_timeout_seconds=45.0,
                        study_timeout_seconds=180.0,
                        seed=42,
                    )
                    study_summaries.append(summary)

                    # Model Selection: select best configuration using validation data only
                    study = self.study_manager.get_study(study_name)
                    selected_info = self.selector.select_best_configuration(study, task_type="regression")

                    # Final Test Evaluation: train selected candidate and evaluate on untouched test set
                    best_params = selected_info["selected_params"]
                    final_model = BoostingModelFactory.create_model(
                        model_family=mf,
                        task_type="regression",
                        hyperparams=best_params,
                        random_state=42,
                    )
                    final_model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=20)
                    test_preds = final_model.predict(X_test)
                    metrics = BaselineEvaluator.evaluate_regression(y_test, test_preds, units="mg/dL")

                    test_rec = {
                        "dataset": ds,
                        "track": "track_a",
                        "task_id": "TASK_A1",
                        "horizon_minutes": H,
                        "model_family": mf,
                        "model_name": f"Optimized {final_model.model_name}",
                        "study_name": study_name,
                        "configuration_hash": selected_info["configuration_hash"],
                        "best_validation_mae": selected_info["selected_validation_value"],
                        "n_test_samples": metrics["n_samples"],
                        "mae": metrics["mae"],
                        "rmse": metrics["rmse"],
                        "mse": metrics["mse"],
                        "r2": metrics["r2"],
                        "median_ae": metrics["median_ae"],
                        "clarke_zone_a_pct": metrics["clarke_ega_zone_a_pct"],
                        "clarke_zone_b_pct": metrics["clarke_ega_zone_b_pct"],
                        "optimized_hyperparameters": best_params,
                    }
                    test_evaluations.append(test_rec)

                    if save_artifacts_dir:
                        save_artifacts_dir.mkdir(parents=True, exist_ok=True)
                        model_path = save_artifacts_dir / f"{ds}_{mf}_{H}m_optimized.joblib"
                        final_model.save(model_path)

        return study_summaries, test_evaluations
