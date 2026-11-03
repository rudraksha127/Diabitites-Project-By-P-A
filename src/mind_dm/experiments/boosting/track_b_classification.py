"""MIND-DM: Track B Inpatient Glycemia & Readmission Risk with Gradient Boosting.

Executes XGBoost, CatBoost, and LightGBM on UCI 130 Inpatient dataset for:
1. TASK_B3: Severe poor glycemic control during hospitalization.
2. TASK_B4: Medication-aware 30-day readmission risk comparing Model A (clinical baseline)
   vs Model B (medication-enriched).
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.models.boosting import (
    XGBoostClassifierWrapper,
    CatBoostClassifierWrapper,
    LightGBMClassifierWrapper,
)
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class TrackBBoostingClassificationRunner:
    """Orchestrates Track B classification benchmarks using gradient boosting."""

    def __init__(self, data_root: Path = Path("data/model_ready")):
        self.data_root = data_root

    def load_split(self, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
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

        df_train_feat, df_train_labels = self.load_split("train")
        df_val_feat, df_val_labels = self.load_split("validation")
        df_test_feat, df_test_labels = self.load_split("test")

        # Clinical vs Medication feature subsets
        med_keywords = ["med", "insulin", "metformin", "glipizide", "glyburide", "change", "glimepiride"]
        med_cols = [c for c in df_train_feat.columns if any(m in c.lower() for m in med_keywords)]
        clinical_cols = [c for c in df_train_feat.columns if c not in med_cols]

        # ----------------------------------------------------------------------
        # 1. TASK B3: Inpatient Severe Poor Glycemic Control
        # ----------------------------------------------------------------------
        print("[*] Running Track B Boosting Classifiers for TASK_B3 (Inpatient Severe Glycemic Control)...")
        target_b3 = "severe_glycemic_control_event"
        tr_valid_b3 = ~df_train_labels[target_b3].isna()
        val_valid_b3 = ~df_val_labels[target_b3].isna()
        te_valid_b3 = ~df_test_labels[target_b3].isna()

        X_train_b3 = df_train_feat[tr_valid_b3].reset_index(drop=True)
        y_train_b3 = df_train_labels.loc[tr_valid_b3, target_b3].to_numpy(dtype=int)

        X_val_b3 = df_val_feat[val_valid_b3].reset_index(drop=True)
        y_val_b3 = df_val_labels.loc[val_valid_b3, target_b3].to_numpy(dtype=int)

        X_test_b3 = df_test_feat[te_valid_b3].reset_index(drop=True)
        y_test_b3 = df_test_labels.loc[te_valid_b3, target_b3].to_numpy(dtype=int)
        patients_test_b3 = df_test_labels.loc[te_valid_b3, "patient_key"].to_numpy()

        eval_set_b3 = [(X_val_b3, y_val_b3)]

        models_b3 = [
            XGBoostClassifierWrapper(),
            CatBoostClassifierWrapper(),
            LightGBMClassifierWrapper(),
        ]

        for model in models_b3:
            model.fit(X_train_b3, y_train_b3, eval_set=eval_set_b3, early_stopping_rounds=20)
            preds = model.predict(X_test_b3)
            probs = model.predict_proba(X_test_b3)[:, 1]
            metrics = BaselineEvaluator.evaluate_classification(y_test_b3, preds, y_prob=probs)

            rec = {
                "dataset": "uci_130",
                "track": "track_b",
                "task_id": "TASK_B3",
                "model_variant": "ALL_FEATURES",
                "event_type": "severe_glycemic_control",
                "model_family": model.model_family,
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
                "feature_importances": model.get_feature_importance_dict(),
            }
            all_results.append(rec)
            if save_artifacts_dir:
                model.save(save_artifacts_dir / f"uci_130_TASK_B3_{model.model_family}.joblib")

        # ----------------------------------------------------------------------
        # 2. TASK B4: Medication-Aware 30-Day Readmission Risk (Model A vs Model B)
        # ----------------------------------------------------------------------
        print("[*] Running Track B Boosting Classifiers for TASK_B4 (30-Day Readmission: Model A vs Model B)...")
        target_b4 = "readmission_30d_target"

        tr_elig = (df_train_labels["is_eligible"] == True) & (~df_train_labels[target_b4].isna())
        val_elig = (df_val_labels["is_eligible"] == True) & (~df_val_labels[target_b4].isna())
        te_elig = (df_test_labels["is_eligible"] == True) & (~df_test_labels[target_b4].isna())

        y_train_b4 = df_train_labels.loc[tr_elig, target_b4].to_numpy(dtype=int)
        y_val_b4 = df_val_labels.loc[val_elig, target_b4].to_numpy(dtype=int)
        y_test_b4 = df_test_labels.loc[te_elig, target_b4].to_numpy(dtype=int)
        patients_test_b4 = df_test_labels.loc[te_elig, "patient_key"].to_numpy()

        for variant, feature_subset in [("MODEL_A_CLINICAL", clinical_cols), ("MODEL_B_MED_ENRICHED", df_train_feat.columns)]:
            X_tr = df_train_feat.loc[tr_elig, feature_subset].reset_index(drop=True)
            X_va = df_val_feat.loc[val_elig, feature_subset].reset_index(drop=True)
            X_te = df_test_feat.loc[te_elig, feature_subset].reset_index(drop=True)

            eval_set_b4 = [(X_va, y_val_b4)]

            models_b4 = [
                XGBoostClassifierWrapper(),
                CatBoostClassifierWrapper(),
                LightGBMClassifierWrapper(),
            ]

            for model in models_b4:
                model.fit(X_tr, y_train_b4, eval_set=eval_set_b4, early_stopping_rounds=20)
                preds = model.predict(X_te)
                probs = model.predict_proba(X_te)[:, 1]
                metrics = BaselineEvaluator.evaluate_classification(y_test_b4, preds, y_prob=probs)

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
                    "model_family": model.model_family,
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
                    "feature_importances": model.get_feature_importance_dict(),
                }
                all_results.append(rec)
                if save_artifacts_dir:
                    model.save(save_artifacts_dir / f"uci_130_TASK_B4_{variant}_{model.model_family}.joblib")

        return all_results
