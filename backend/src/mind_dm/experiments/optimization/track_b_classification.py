"""MIND-DM: Track B Inpatient Outcome Optimization Runner.
Prompt 18/54: Optimizes XGBoost, CatBoost, and LightGBM for Severe Inpatient Glycemia (TASK_B3)
and 30-Day Readmission Risk (TASK_B4: Model A vs Model B) on UCI 130 inpatient cohort.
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


class TrackBOptimizationClassificationRunner:
    """Executes hyperparameter optimization for Track B inpatient clinical outcomes."""

    def __init__(
        self,
        data_root: Path = Path("data/model_ready"),
        storage_dir: Path = Path("artifacts/optimization/p18/study_summaries"),
    ):
        self.data_root = data_root
        self.study_manager = OptimizationStudyManager(storage_dir=storage_dir)
        self.selector = BoostingModelSelector()

    def load_split(self, split: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        feat_path = self.data_root / "track_b" / "uci_130" / split / "tabular_encounters.parquet"
        label_path = self.data_root / "labels" / "uci_130" / split / "prediction_labels.parquet"
        if not feat_path.exists() or not label_path.exists():
            raise FileNotFoundError(f"Missing data files: {feat_path} or {label_path}")
        return pd.read_parquet(feat_path), pd.read_parquet(label_path)

    def optimize_and_evaluate(
        self,
        model_families: Optional[List[str]] = None,
        n_trials: int = 15,
        save_artifacts_dir: Optional[Path] = None,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        target_models = model_families or ["catboost", "xgboost", "lightgbm"]

        df_train_feat, df_train_labels = self.load_split("train")
        df_val_feat, df_val_labels = self.load_split("validation")
        df_test_feat, df_test_labels = self.load_split("test")

        med_keywords = ["med", "insulin", "metformin", "glipizide", "glyburide", "change", "glimepiride"]
        med_cols = [c for c in df_train_feat.columns if any(m in c.lower() for m in med_keywords)]
        clinical_cols = [c for c in df_train_feat.columns if c not in med_cols]

        study_summaries: List[Dict[str, Any]] = []
        test_evaluations: List[Dict[str, Any]] = []
        med_deltas: List[Dict[str, Any]] = []

        # ----------------------------------------------------------------------
        # 1. TASK B3: Inpatient Severe Poor Glycemic Control
        # ----------------------------------------------------------------------
        print("\n[*] Optimizing Track B Models for TASK_B3 (Inpatient Severe Glycemic Control)...")
        target_b3 = "severe_glycemic_control_event"
        tr_valid_b3 = ~df_train_labels[target_b3].isna()
        val_valid_b3 = ~df_val_labels[target_b3].isna()
        te_valid_b3 = ~df_test_labels[target_b3].isna()

        X_tr_b3 = df_train_feat[tr_valid_b3].reset_index(drop=True)
        y_tr_b3 = df_train_labels.loc[tr_valid_b3, target_b3].to_numpy(dtype=int)

        X_va_b3 = df_val_feat[val_valid_b3].reset_index(drop=True)
        y_va_b3 = df_val_labels.loc[val_valid_b3, target_b3].to_numpy(dtype=int)

        X_te_b3 = df_test_feat[te_valid_b3].reset_index(drop=True)
        y_te_b3 = df_test_labels.loc[te_valid_b3, target_b3].to_numpy(dtype=int)

        for mf in target_models:
            study_name = f"p18_opt_uci130_TASK_B3_{mf}"
            print(f"  [+] Running study: {study_name} ({n_trials} trials)...")

            obj_fn = BoostingObjectiveFactory.create_classification_objective(
                model_family=mf,
                X_train=X_tr_b3,
                y_train=y_tr_b3,
                X_val=X_va_b3,
                y_val=y_va_b3,
                metric_name="auroc",
                random_state=42,
            )

            summary = self.study_manager.run_study(
                study_name=study_name,
                objective_fn=obj_fn,
                direction="maximize",
                n_trials=n_trials,
                trial_timeout_seconds=60.0,
                study_timeout_seconds=240.0,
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
            final_model.fit(X_tr_b3, y_tr_b3, eval_set=[(X_va_b3, y_va_b3)], early_stopping_rounds=20)
            preds = final_model.predict(X_te_b3)
            probs = final_model.predict_proba(X_te_b3)[:, 1]

            metrics = BaselineEvaluator.evaluate_classification(y_te_b3, preds, y_prob=probs)

            test_rec = {
                "dataset": "uci_130",
                "track": "track_b",
                "task_id": "TASK_B3",
                "model_variant": "ALL_FEATURES",
                "event_type": "severe_glycemic_control",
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
                final_model.save(save_artifacts_dir / f"uci130_TASK_B3_{mf}_optimized.joblib")

        # ----------------------------------------------------------------------
        # 2. TASK B4: 30-Day Readmission Risk (Model A vs Model B)
        # ----------------------------------------------------------------------
        print("\n[*] Optimizing Track B Models for TASK_B4 (Readmission: Model A vs Model B)...")
        target_b4 = "readmission_30d_target"
        tr_elig = (df_train_labels["is_eligible"] == True) & (~df_train_labels[target_b4].isna())
        val_elig = (df_val_labels["is_eligible"] == True) & (~df_val_labels[target_b4].isna())
        te_elig = (df_test_labels["is_eligible"] == True) & (~df_test_labels[target_b4].isna())

        y_tr_b4 = df_train_labels.loc[tr_elig, target_b4].to_numpy(dtype=int)
        y_va_b4 = df_val_labels.loc[val_elig, target_b4].to_numpy(dtype=int)
        y_te_b4 = df_test_labels.loc[te_elig, target_b4].to_numpy(dtype=int)

        b4_results_by_family: Dict[str, Dict[str, Dict[str, Any]]] = {}

        for variant, feature_subset in [("MODEL_A_CLINICAL", clinical_cols), ("MODEL_B_MED_ENRICHED", df_train_feat.columns)]:
            X_tr = df_train_feat.loc[tr_elig, feature_subset].reset_index(drop=True)
            X_va = df_val_feat.loc[val_elig, feature_subset].reset_index(drop=True)
            X_te = df_test_feat.loc[te_elig, feature_subset].reset_index(drop=True)

            for mf in target_models:
                study_name = f"p18_opt_uci130_TASK_B4_{variant}_{mf}"
                print(f"  [+] Running study: {study_name} ({n_trials} trials)...")

                obj_fn = BoostingObjectiveFactory.create_classification_objective(
                    model_family=mf,
                    X_train=X_tr,
                    y_train=y_tr_b4,
                    X_val=X_va,
                    y_val=y_va_b4,
                    metric_name="auroc",
                    random_state=42,
                )

                summary = self.study_manager.run_study(
                    study_name=study_name,
                    objective_fn=obj_fn,
                    direction="maximize",
                    n_trials=n_trials,
                    trial_timeout_seconds=60.0,
                    study_timeout_seconds=240.0,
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
                final_model.fit(X_tr, y_tr_b4, eval_set=[(X_va, y_va_b4)], early_stopping_rounds=20)
                preds = final_model.predict(X_te)
                probs = final_model.predict_proba(X_te)[:, 1]

                metrics = BaselineEvaluator.evaluate_classification(y_te_b4, preds, y_prob=probs)

                test_rec = {
                    "dataset": "uci_130",
                    "track": "track_b",
                    "task_id": "TASK_B4",
                    "model_variant": variant,
                    "event_type": "readmission_30d",
                    "model_family": mf,
                    "model_name": f"Optimized {final_model.model_name}",
                    "n_features": len(feature_subset),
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

                b4_results_by_family.setdefault(mf, {})[variant] = test_rec

                if save_artifacts_dir:
                    save_artifacts_dir.mkdir(parents=True, exist_ok=True)
                    final_model.save(save_artifacts_dir / f"uci130_TASK_B4_{variant}_{mf}_optimized.joblib")

        # Compute optimized medication delta
        for mf, vars_dict in b4_results_by_family.items():
            if "MODEL_A_CLINICAL" in vars_dict and "MODEL_B_MED_ENRICHED" in vars_dict:
                mA = vars_dict["MODEL_A_CLINICAL"]
                mB = vars_dict["MODEL_B_MED_ENRICHED"]
                delta_auroc = mB["auroc"] - mA["auroc"]
                delta_auprc = mB["auprc"] - mA["auprc"]
                pct_imp_auroc = (delta_auroc / (mA["auroc"] + 1e-6)) * 100.0

                med_deltas.append({
                    "model_family": mf,
                    "model_name": mB["model_name"],
                    "model_a_auroc": mA["auroc"],
                    "model_b_auroc": mB["auroc"],
                    "delta_auroc": round(delta_auroc, 4),
                    "relative_auroc_gain_pct": round(pct_imp_auroc, 2),
                    "model_a_auprc": mA["auprc"],
                    "model_b_auprc": mB["auprc"],
                    "delta_auprc": round(delta_auprc, 4),
                    "clinical_benefit_confirmed": bool(delta_auroc > 0),
                })

        return study_summaries, test_evaluations, med_deltas
