"""MIND-DM: Track B Inpatient Glycemia & 30-Day Readmission Experiment Runner.

Executes baseline models on the UCI 130 Inpatient dataset for:
1. TASK_B3: Severe poor glycemic control during hospitalization.
2. TASK_B4: Medication-aware 30-day readmission risk comparing Model A (clinical baseline)
   vs Model B (medication-enriched).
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


class TrackBClassificationExperimentRunner:
    """Orchestrates Track B classification baseline benchmarks."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def load_dataset(self, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        feat_path = self.data_root / "track_b" / "uci_130" / split / "tabular_encounters.parquet"
        label_path = self.data_root / "labels" / "uci_130" / split / "prediction_labels.parquet"

        if not feat_path.exists() or not label_path.exists():
            raise FileNotFoundError(f"Missing data files: {feat_path} or {label_path}")

        df_feat = pd.read_parquet(feat_path)
        df_labels = pd.read_parquet(label_path)
        return df_feat, df_labels

    def run_experiments(
        self,
        save_artifacts_dir: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        all_results: List[Dict[str, Any]] = []

        df_train_feat, df_train_labels = self.load_dataset("train")
        df_test_feat, df_test_labels = self.load_dataset("test")

        # Identify Model A (clinical baseline) and Model B (all / medication enriched) columns
        med_keywords = ["med", "insulin", "metformin", "glipizide", "glyburide", "change", "glimepiride"]
        med_cols = [c for c in df_train_feat.columns if any(m in c.lower() for m in med_keywords)]
        clinical_cols = [c for c in df_train_feat.columns if c not in med_cols]

        print(f"[*] Track B Feature Sets: Model A (Clinical)={len(clinical_cols)} cols, Model B (Enriched)={len(df_train_feat.columns)} cols")

        # ----------------------------------------------------------------------
        # 1. TASK B3: Inpatient Severe Poor Glycemic Control
        # ----------------------------------------------------------------------
        print("[*] Running Track B Baselines for TASK_B3 (Inpatient Severe Glycemic Control)...")
        target_b3 = "severe_glycemic_control_event"
        train_valid_b3 = ~df_train_labels[target_b3].isna()
        test_valid_b3 = ~df_test_labels[target_b3].isna()

        X_train_b3 = df_train_feat[train_valid_b3].reset_index(drop=True)
        y_train_b3 = df_train_labels[train_valid_b3][target_b3].to_numpy(dtype=int)

        X_test_b3 = df_test_feat[test_valid_b3].reset_index(drop=True)
        y_test_b3 = df_test_labels[test_valid_b3][target_b3].to_numpy(dtype=int)
        patients_test_b3 = df_test_labels[test_valid_b3]["patient_key"].to_numpy()

        models_b3 = [
            RuleBasedEventClassifier(event_type="severe_glycemia"),
            LogisticRegressionBaseline(penalty="l2", C=1.0),
            LogisticRegressionBaseline(penalty="l1", C=0.5),
            LogisticRegressionBaseline(penalty="l2", C=1.0, class_weight="balanced"),
        ]

        for model in models_b3:
            model.fit(X_train_b3, y_train_b3)
            preds = model.predict(X_test_b3)
            probs = model.predict_proba(X_test_b3)[:, 1]
            metrics = BaselineEvaluator.evaluate_classification(y_test_b3, preds, y_prob=probs)

            rec = {
                "dataset": "uci_130",
                "track": "track_b",
                "task_id": "TASK_B3",
                "model_variant": "ALL_FEATURES",
                "event_type": "severe_glycemic_control",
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
                "expected_calibration_error": metrics["expected_calibration_error"],
            }
            all_results.append(rec)
            if save_artifacts_dir:
                model.save(save_artifacts_dir / f"uci_130_TASK_B3_{model.model_id}.joblib")

        # ----------------------------------------------------------------------
        # 2. TASK B4: Medication-Aware 30-Day Readmission Risk (Model A vs Model B)
        # ----------------------------------------------------------------------
        print("[*] Running Track B Baselines for TASK_B4 (30-Day Readmission: Model A vs Model B)...")
        target_b4 = "readmission_30d_target"

        # Filter eligible non-censored encounters
        train_eligible = (df_train_labels["is_eligible"] == True) & (~df_train_labels[target_b4].isna())
        test_eligible = (df_test_labels["is_eligible"] == True) & (~df_test_labels[target_b4].isna())

        y_train_b4 = df_train_labels[train_eligible][target_b4].to_numpy(dtype=int)
        y_test_b4 = df_test_labels[test_eligible][target_b4].to_numpy(dtype=int)
        patients_test_b4 = df_test_labels[test_eligible]["patient_key"].to_numpy()

        for variant, feature_subset in [("MODEL_A_CLINICAL", clinical_cols), ("MODEL_B_MED_ENRICHED", df_train_feat.columns)]:
            X_train_b4 = df_train_feat.loc[train_eligible, feature_subset].reset_index(drop=True)
            X_test_b4 = df_test_feat.loc[test_eligible, feature_subset].reset_index(drop=True)

            models_b4 = [
                RuleBasedEventClassifier(event_type="readmission"),
                LogisticRegressionBaseline(penalty="l2", C=1.0),
                LogisticRegressionBaseline(penalty="l1", C=0.5),
                LogisticRegressionBaseline(penalty="l2", C=1.0, class_weight="balanced"),
            ]

            for model in models_b4:
                model.fit(X_train_b4, y_train_b4)
                preds = model.predict(X_test_b4)
                probs = model.predict_proba(X_test_b4)[:, 1]
                metrics = BaselineEvaluator.evaluate_classification(y_test_b4, preds, y_prob=probs)

                # Clustered Bootstrap CI
                eval_df = pd.DataFrame({
                    "patient_key": patients_test_b4,
                    "y_true": y_test_b4,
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
                    }

                cis = BaselineEvaluator.compute_patient_clustered_ci(
                    eval_df, patient_col="patient_key", metric_fn=metric_fn, n_bootstrap=200
                )

                rec = {
                    "dataset": "uci_130",
                    "track": "track_b",
                    "task_id": "TASK_B4",
                    "model_variant": variant,
                    "event_type": "readmission_30d",
                    "model_id": model.model_id,
                    "model_name": model.model_name,
                    "n_features": len(feature_subset),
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
                    "expected_calibration_error": metrics["expected_calibration_error"],
                    "ci_95_auroc": cis.get("auroc"),
                    "ci_95_auprc": cis.get("auprc"),
                }
                all_results.append(rec)
                if save_artifacts_dir:
                    model.save(save_artifacts_dir / f"uci_130_TASK_B4_{variant}_{model.model_id}.joblib")

        return all_results
