"""MIND-DM: Track A Continuous Glucose Forecasting Experiment Runner.

Executes baseline models for prospective glucose forecasting at 15m, 30m, and 60m horizons
across Shanghai T1DM and Shanghai T2DM cohorts.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.models.baselines import (
    LastValuePersistence,
    MovingAverageBaseline,
    WeightedMovingAverageBaseline,
    LinearTrendExtrapolation,
    AutoregressiveBaseline,
    LinearRegressionBaseline,
    RidgeRegressionBaseline,
    LassoRegressionBaseline,
    ElasticNetBaseline,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackARegressionExperimentRunner:
    """Orchestrates Track A glucose forecasting baseline benchmarks."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def load_dataset(self, dataset_slug: str, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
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
            print(f"[*] Running Track A Regression Baselines for {ds}...")
            df_train_feat, df_train_labels = self.load_dataset(ds, "train")
            df_test_feat, df_test_labels = self.load_dataset(ds, "test")

            for H in target_horizons:
                target_col = f"target_glucose_{H}m"
                valid_col = f"is_valid_{H}m"

                # Filter valid test targets
                test_mask = df_test_labels[valid_col] == True
                df_test_eval_feat = df_test_feat[test_mask].reset_index(drop=True)
                df_test_eval_labels = df_test_labels[test_mask].reset_index(drop=True)
                y_test = df_test_eval_labels[target_col].to_numpy(dtype=float)
                patients_test = df_test_eval_labels["patient_key"].to_numpy()

                train_mask = df_train_labels[valid_col] == True
                df_train_eval_feat = df_train_feat[train_mask].reset_index(drop=True)
                y_train = df_train_labels[train_mask][target_col].to_numpy(dtype=float)

                models = [
                    LastValuePersistence(),
                    MovingAverageBaseline(feature_col="mean_glucose"),
                    WeightedMovingAverageBaseline(),
                    LinearTrendExtrapolation(horizon_minutes=float(H)),
                    LinearRegressionBaseline(),
                    RidgeRegressionBaseline(alpha=1.0),
                    LassoRegressionBaseline(alpha=0.1),
                    ElasticNetBaseline(alpha=0.1, l1_ratio=0.5),
                    AutoregressiveBaseline(order_p=4),
                ]

                for model in models:
                    # Fit on train
                    model.fit(df_train_eval_feat, y_train)

                    # Predict on test
                    preds = model.predict(df_test_eval_feat)

                    # Evaluate metrics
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
                        "model_id": model.model_id,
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
                    }
                    all_results.append(rec)

                    # Serialize model artifact if requested
                    if save_artifacts_dir:
                        artifact_path = save_artifacts_dir / f"{ds}_{model.model_id}_{H}m.joblib"
                        model.save(artifact_path)

        return all_results
