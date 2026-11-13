"""MIND-DM: Track A Acute Glycemic Event Classification Experiment Runner.

Executes baseline models for hypoglycemia and hyperglycemia event classification at 30m and 60m horizons.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.models.baselines import (
    RuleBasedEventClassifier,
    LogisticRegressionBaseline,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackAClassificationExperimentRunner:
    """Orchestrates Track A glycemic event classification baseline benchmarks."""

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
        save_artifacts_dir: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        target_datasets = datasets or ["shanghai_t1dm", "shanghai_t2dm"]
        tasks_config = [
            ("TASK_A3", "hypoglycemia", "hypo_any_event_30m", 30),
            ("TASK_A3", "hypoglycemia", "hypo_any_event_60m", 60),
            ("TASK_A4", "hyperglycemia", "hyper_l1_event_30m", 30),
            ("TASK_A4", "hyperglycemia", "hyper_l1_event_60m", 60),
        ]

        all_results: List[Dict[str, Any]] = []

        for ds in target_datasets:
            print(f"[*] Running Track A Classification Baselines for {ds}...")
            df_train_feat, df_train_labels = self.load_dataset(ds, "train")
            df_test_feat, df_test_labels = self.load_dataset(ds, "test")

            for task_id, event_type, target_col, H in tasks_config:
                if target_col not in df_test_labels.columns:
                    continue

                # Filter valid labels
                train_valid = ~df_train_labels[target_col].isna()
                test_valid = ~df_test_labels[target_col].isna()

                X_train = df_train_feat[train_valid].reset_index(drop=True)
                y_train = df_train_labels[train_valid][target_col].to_numpy(dtype=int)

                X_test = df_test_feat[test_valid].reset_index(drop=True)
                y_test = df_test_labels[test_valid][target_col].to_numpy(dtype=int)
                patients_test = df_test_labels[test_valid]["patient_key"].to_numpy()

                thresh = 80.0 if event_type == "hypoglycemia" else 170.0

                models = [
                    RuleBasedEventClassifier(event_type=event_type, threshold=thresh),
                    LogisticRegressionBaseline(penalty="l2", C=1.0),
                    LogisticRegressionBaseline(penalty="l1", C=0.5),
                    LogisticRegressionBaseline(penalty="l2", C=1.0, class_weight="balanced"),
                ]

                for model in models:
                    model.fit(X_train, y_train)
                    preds = model.predict(X_test)
                    probs = model.predict_proba(X_test)[:, 1]

                    metrics = BaselineEvaluator.evaluate_classification(y_test, preds, y_prob=probs)

                    # Bootstrap CIs for AUROC and AUPRC
                    eval_df = pd.DataFrame({
                        "patient_key": patients_test,
                        "y_true": y_test,
                        "y_pred": preds,
                        "y_prob": probs,
                    })

                    def metric_fn(sub_df: pd.DataFrame) -> Dict[str, float]:
                        m = BaselineEvaluator.evaluate_classification(
                            sub_df["y_true"].to_numpy(),
                            sub_df["y_pred"].to_numpy(),
                            y_prob=sub_df["y_prob"].to_numpy(),
                        )
                        return {
                            "auroc": m["auroc"] if m["auroc"] is not None else np.nan,
                            "auprc": m["auprc"] if m["auprc"] is not None else np.nan,
                            "brier": m["brier_score"] if m["brier_score"] is not None else np.nan,
                        }

                    cis = BaselineEvaluator.compute_patient_clustered_ci(
                        eval_df, patient_col="patient_key", metric_fn=metric_fn, n_bootstrap=200
                    )

                    rec = {
                        "dataset": ds,
                        "track": "track_a",
                        "task_id": task_id,
                        "event_type": event_type,
                        "target_variable": target_col,
                        "horizon_minutes": H,
                        "model_id": model.model_id,
                        "model_name": model.model_name,
                        "n_samples": metrics["n_samples"],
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
                        "log_loss": metrics["log_loss"],
                        "expected_calibration_error": metrics["expected_calibration_error"],
                        "ci_95_auroc": cis.get("auroc"),
                        "ci_95_auprc": cis.get("auprc"),
                    }
                    all_results.append(rec)

                    if save_artifacts_dir:
                        artifact_path = save_artifacts_dir / f"{ds}_{model.model_id}_{target_col}.joblib"
                        model.save(artifact_path)

        return all_results
