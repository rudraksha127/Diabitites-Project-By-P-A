"""MIND-DM: Multi-Stage Comparative Benchmark Engine (P16 vs P17 vs P18).
Prompt 18/54: Compares Statistical Baselines, Default Boosting, and Optimized Boosting Models.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import pandas as pd


class OptimizationStageComparator:
    """Consolidates benchmark evaluations across P16, P17, and P18."""

    def __init__(
        self,
        p16_path: Path = Path("artifacts/baselines/baseline_benchmark_results.json"),
        p17_path: Path = Path("artifacts/experiments/p17/boosting_benchmark_results.json"),
    ):
        self.p16_data = self._load_json(p16_path)
        self.p17_data = self._load_json(p17_path)

    @staticmethod
    def _load_json(p: Path) -> Dict[str, Any]:
        if p.exists():
            with open(p, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def compare_track_a_regression(
        self, p18_test_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        p16_reg = self.p16_data.get("track_a_regression_results", [])
        p17_reg = self.p17_data.get("track_a_regression_results", [])

        df16 = pd.DataFrame(p16_reg)
        df17 = pd.DataFrame(p17_reg)
        df18 = pd.DataFrame(p18_test_results)

        comparisons = []
        for _, r18 in df18.iterrows():
            ds = r18["dataset"]
            H = r18["horizon_minutes"]
            mf = r18["model_family"]

            # Match P17
            m17_row = df17[(df17["dataset"] == ds) & (df17["horizon_minutes"] == H) & (df17["model_family"] == mf)]
            p17_mae = m17_row.iloc[0]["mae"] if not m17_row.empty else None

            # Match Best P16
            m16_rows = df16[(df16["dataset"] == ds) & (df16["horizon_minutes"] == H)]
            best_p16_mae = m16_rows["mae"].min() if not m16_rows.empty else None
            pers_row = m16_rows[m16_rows["model_name"] == "Last-Value Persistence"] if not m16_rows.empty else None
            pers_mae = pers_row.iloc[0]["mae"] if pers_row is not None and not pers_row.empty else best_p16_mae

            p18_mae = r18["mae"]
            delta_vs_p17 = (p17_mae - p18_mae) if p17_mae else None
            gain_vs_p17 = ((p17_mae - p18_mae) / p17_mae * 100.0) if p17_mae else None

            delta_vs_pers = (pers_mae - p18_mae) if pers_mae else None
            gain_vs_pers = ((pers_mae - p18_mae) / pers_mae * 100.0) if pers_mae else None

            comparisons.append({
                "dataset": ds,
                "horizon_minutes": H,
                "model_family": mf,
                "persistence_p16_mae": pers_mae,
                "p17_default_mae": p17_mae,
                "p18_optimized_mae": p18_mae,
                "p18_rmse": r18["rmse"],
                "p18_clarke_zone_a": r18["clarke_zone_a_pct"],
                "p18_clarke_zone_b": r18["clarke_zone_b_pct"],
                "delta_mae_vs_p17": round(delta_vs_p17, 3) if delta_vs_p17 is not None else None,
                "relative_gain_vs_p17_pct": round(gain_vs_p17, 2) if gain_vs_p17 is not None else None,
                "delta_mae_vs_persistence": round(delta_vs_pers, 3) if delta_vs_pers is not None else None,
                "relative_gain_vs_pers_pct": round(gain_vs_pers, 2) if gain_vs_pers is not None else None,
            })
        return pd.DataFrame(comparisons)

    def compare_track_b_readmission(
        self, p18_test_results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        p16_cls = self.p16_data.get("track_b_classification_results", [])
        p17_cls = self.p17_data.get("track_b_classification_results", [])

        df16 = pd.DataFrame([r for r in p16_cls if r.get("task_id") == "TASK_B4"])
        df17 = pd.DataFrame([r for r in p17_cls if r.get("task_id") == "TASK_B4"])
        df18 = pd.DataFrame([r for r in p18_test_results if r.get("task_id") == "TASK_B4"])

        comparisons = []
        for _, r18 in df18.iterrows():
            mf = r18["model_family"]
            var = r18["model_variant"]

            m17_row = df17[(df17["model_family"] == mf) & (df17["model_variant"] == var)]
            p17_auroc = m17_row.iloc[0]["auroc"] if not m17_row.empty else None

            m16_row = df16[df16["model_variant"] == var]
            best_p16_auroc = m16_row["auroc"].max() if not m16_row.empty else None

            p18_auroc = r18["auroc"]
            delta_p17 = (p18_auroc - p17_auroc) if p17_auroc else None

            comparisons.append({
                "model_family": mf,
                "model_variant": var,
                "best_p16_auroc": best_p16_auroc,
                "p17_default_auroc": p17_auroc,
                "p18_optimized_auroc": p18_auroc,
                "p18_optimized_auprc": r18["auprc"],
                "p18_brier_score": r18["brier_score"],
                "delta_auroc_vs_p17": round(delta_p17, 4) if delta_p17 is not None else None,
            })
        return pd.DataFrame(comparisons)
