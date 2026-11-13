"""MIND-DM: Direct Model Comparison between P16 Baselines and P17 Gradient Boosting.

Computes absolute differences, relative percentage improvements, and margin validations
across identical cohorts, tasks, and prediction horizons.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import pandas as pd


class BoostingP16Comparator:
    """Directly compares P16 statistical baselines against P17 gradient boosting models."""

    def __init__(self, p16_results_path: Path = Path("artifacts/baselines/baseline_benchmark_results.json")):
        self.p16_results_path = p16_results_path
        self.p16_data: Dict[str, Any] = {}
        if self.p16_results_path.exists():
            with open(self.p16_results_path, "r", encoding="utf-8") as f:
                self.p16_data = json.load(f)

    def compare_track_a_regression(
        self, p17_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Compare Track A continuous forecasting MAE and RMSE."""
        p16_reg = self.p16_data.get("track_a_regression_results", [])
        if not p16_reg:
            return pd.DataFrame()

        df_p16 = pd.DataFrame(p16_reg)
        df_p17 = pd.DataFrame(p17_results)

        comparisons = []
        for (ds, H), g17 in df_p17.groupby(["dataset", "horizon_minutes"]):
            g16 = df_p16[(df_p16["dataset"] == ds) & (df_p16["horizon_minutes"] == H)]
            if g16.empty:
                continue

            # Identify best P16 baseline by MAE
            best_p16 = g16.sort_values(by="mae").iloc[0]
            persistence_p16 = g16[g16["model_name"] == "Last-Value Persistence"].iloc[0] if (g16["model_name"] == "Last-Value Persistence").any() else best_p16

            for _, r17 in g17.iterrows():
                delta_mae_best = best_p16["mae"] - r17["mae"]
                pct_imp_best = (delta_mae_best / best_p16["mae"]) * 100.0

                delta_mae_pers = persistence_p16["mae"] - r17["mae"]
                pct_imp_pers = (delta_mae_pers / persistence_p16["mae"]) * 100.0

                comparisons.append({
                    "dataset": ds,
                    "horizon_minutes": H,
                    "boosting_model": r17["model_name"],
                    "p17_mae": r17["mae"],
                    "p17_rmse": r17["rmse"],
                    "p17_clarke_zone_a": r17["clarke_zone_a_pct"],
                    "best_p16_model": best_p16["model_name"],
                    "best_p16_mae": best_p16["mae"],
                    "delta_mae_vs_best_p16": round(delta_mae_best, 3),
                    "relative_improvement_best_pct": round(pct_imp_best, 2),
                    "delta_mae_vs_persistence": round(delta_mae_pers, 3),
                    "relative_improvement_pers_pct": round(pct_imp_pers, 2),
                })

        return pd.DataFrame(comparisons)

    def compare_track_b_readmission(
        self, p17_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Compare Track B 30-day readmission AUROC and AUPRC (Model A vs Model B)."""
        p16_cls = self.p16_data.get("track_b_classification_results", [])
        if not p16_cls:
            return pd.DataFrame()

        df_p16 = pd.DataFrame([r for r in p16_cls if r.get("task_id") == "TASK_B4"])
        df_p17 = pd.DataFrame([r for r in p17_results if r.get("task_id") == "TASK_B4"])

        comparisons = []
        for var, g17 in df_p17.groupby("model_variant"):
            g16 = df_p16[df_p16["model_variant"] == var]
            if g16.empty:
                continue

            best_p16 = g16.sort_values(by="auroc", ascending=False).iloc[0]

            for _, r17 in g17.iterrows():
                delta_auroc = (r17["auroc"] - best_p16["auroc"]) if r17["auroc"] and best_p16["auroc"] else None
                delta_auprc = (r17["auprc"] - best_p16["auprc"]) if r17["auprc"] and best_p16["auprc"] else None

                comparisons.append({
                    "model_variant": var,
                    "boosting_model": r17["model_name"],
                    "p17_auroc": r17["auroc"],
                    "p17_auprc": r17["auprc"],
                    "p17_brier": r17["brier_score"],
                    "best_p16_model": best_p16["model_name"],
                    "best_p16_auroc": best_p16["auroc"],
                    "best_p16_auprc": best_p16["auprc"],
                    "delta_auroc": round(delta_auroc, 4) if delta_auroc is not None else None,
                    "delta_auprc": round(delta_auprc, 4) if delta_auprc is not None else None,
                })

        return pd.DataFrame(comparisons)

    def compute_medication_feature_delta(
        self, p17_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        Quantifies the incremental value of medication features in Track B Readmission (Task B4).
        Compares Model A (Clinical) against Model B (Medication-Enriched) for each boosting model.
        """
        readm_results = [r for r in p17_results if r.get("task_id") == "TASK_B4"]
        deltas = []

        models = set(r["model_family"] for r in readm_results)
        for m in models:
            mA = next((r for r in readm_results if r["model_family"] == m and r["model_variant"] == "MODEL_A_CLINICAL"), None)
            mB = next((r for r in readm_results if r["model_family"] == m and r["model_variant"] == "MODEL_B_MED_ENRICHED"), None)

            if mA and mB:
                delta_auroc = mB["auroc"] - mA["auroc"]
                delta_auprc = mB["auprc"] - mA["auprc"]
                pct_imp_auroc = (delta_auroc / (mA["auroc"] + 1e-6)) * 100.0
                pct_imp_auprc = (delta_auprc / (mA["auprc"] + 1e-6)) * 100.0

                deltas.append({
                    "model_family": m,
                    "model_name": mB["model_name"],
                    "model_a_features": mA.get("n_features", 62),
                    "model_b_features": mB.get("n_features", 70),
                    "model_a_auroc": mA["auroc"],
                    "model_b_auroc": mB["auroc"],
                    "delta_auroc": round(delta_auroc, 4),
                    "relative_auroc_gain_pct": round(pct_imp_auroc, 2),
                    "model_a_auprc": mA["auprc"],
                    "model_b_auprc": mB["auprc"],
                    "delta_auprc": round(delta_auprc, 4),
                    "relative_auprc_gain_pct": round(pct_imp_auprc, 2),
                    "clinical_benefit_confirmed": bool(delta_auroc > 0),
                })

        return pd.DataFrame(deltas)

