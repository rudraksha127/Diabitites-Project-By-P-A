"""MIND-DM: Track A Continuous Glucose Forecasting with Gradient Boosting.

Executes XGBoost, CatBoost, and LightGBM for prospective glucose forecasting at 15m, 30m, and 60m horizons
across Shanghai T1DM and Shanghai T2DM cohorts.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.models.boosting import (
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackABoostingRegressionRunner:
    """Orchestrates Track A glucose forecasting benchmarks using gradient boosting."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def load_split(self, dataset_slug: str, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        feat_path = self.data_root / "track_a" / dataset_slug / split / "tabular_features.parquet"
        label_path = self.data_root / "labels" / dataset_slug / split / "prediction_labels.parquet"

        if not feat_path.exists() or not label_path.exists():
            raise FileNotFoundError(f"Missing data files: {feat_path} or {label_path}")

        df_feat = pd.read_parquet(feat_path)
        df_labels = pd.read_parquet(label_path)
        return df_feat, df_labels

    def run_experiments(
        self,
        datasets: Optional[List[str]] = None,
        horizons: Optional[List[int]] = None,
        save_artifacts_dir: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        target_datasets = datasets or ["shanghai_t1dm", "shanghai_t2dm"]
        target_horizons = horizons or [15, 30, 60]

        all_results: List[Dict[str, Any]] = []

        for ds in target_datasets:
            print(f"[*] Running Track A Boosting Regressors for {ds}...")
            df_train_feat, df_train_labels = self.load_split(ds, "train")
            df_val_feat, df_val_labels = self.load_split(ds, "validation")
            df_test_feat, df_test_labels = self.load_split(ds, "test")

            for H in target_horizons:
                target_col = f"target_glucose_{H}m"
                valid_col = f"is_valid_{H}m"

                # Filter valid targets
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

                eval_set = [(X_val, y_val)]

                models = [
                    XGBoostRegressorWrapper(),
                    CatBoostRegressorWrapper(),
                    LightGBMRegressorWrapper(),
                ]

                for model in models:
                    model.fit(X_train, y_train, eval_set=eval_set, early_stopping_rounds=20)
                    preds = model.predict(X_test)
                    metrics = BaselineEvaluator.evaluate_regression(y_test, preds, units="mg/dL")

                    # Patient-level clustered CI
                    eval_df = pd.DataFrame({
                        "patient_key": patients_test,
                        "y_true": y_test,
                        "y_pred": preds,
                    })

                    def metric_fn(sub_df: pd.DataFrame) -> Dict[str, float]:
                        m = BaselineEvaluator.evaluate_regression(
                            sub_df["y_true"].to_numpy(),
                            sub_df["y_pred"].to_numpy(),
                        )
                        return {"mae": m["mae"], "rmse": m["rmse"]}

                    cis = BaselineEvaluator.compute_patient_clustered_ci(
                        eval_df, patient_col="patient_key", metric_fn=metric_fn, n_bootstrap=200
                    )

                    rec = {
                        "dataset": ds,
                        "track": "track_a",
                        "task_id": "TASK_A1",
                        "horizon_minutes": H,
                        "model_family": model.model_family,
                        "model_name": model.model_name,
                        "n_samples": metrics["n_samples"],
                        "mae": metrics["mae"],
                        "rmse": metrics["rmse"],
                        "mse": metrics["mse"],
                        "r2": metrics["r2"],
                        "median_ae": metrics["median_ae"],
                        "clarke_zone_a_pct": metrics["clarke_ega_zone_a_pct"],
                        "clarke_zone_b_pct": metrics["clarke_ega_zone_b_pct"],
                        "ci_95_mae": cis.get("mae"),
                        "ci_95_rmse": cis.get("rmse"),
                        "feature_importances": model.get_feature_importance_dict(),
                    }
                    all_results.append(rec)

                    if save_artifacts_dir:
                        artifact_path = save_artifacts_dir / f"{ds}_{model.model_family}_{H}m.joblib"
                        model.save(artifact_path)

        return all_results
