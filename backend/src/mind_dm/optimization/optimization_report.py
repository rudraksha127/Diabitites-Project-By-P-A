"""MIND-DM: Optimization Reporting & Comparative Summary Engine.
Prompt 18/54: Formats trial summaries, computes comparative gains, and prepares experiment reports.
"""

from pathlib import Path
from typing import Dict, Any, List
import pandas as pd


class OptimizationReportGenerator:
    """Generates structured comparison reports and study summaries."""

    @staticmethod
    def generate_study_summary_table(study_summaries: List[Dict[str, Any]]) -> pd.DataFrame:
        rows = []
        for s in study_summaries:
            rows.append({
                "Study Name": s["study_name"],
                "Direction": s["direction"],
                "Total Trials": s["total_trials"],
                "Completed": s["completed_trials"],
                "Pruned": s["pruned_trials"],
                "Failed": s["failed_trials"],
                "Best Value": s["best_value"],
                "Elapsed (s)": s["elapsed_study_seconds"],
            })
        return pd.DataFrame(rows)

    @staticmethod
    def compare_p17_vs_p18(
        p17_results: List[Dict[str, Any]],
        p18_results: List[Dict[str, Any]],
        task_type: str = "regression"
    ) -> pd.DataFrame:
        """Compares baseline P17 metrics against optimized P18 metrics on matched test sets."""
        df17 = pd.DataFrame(p17_results)
        df18 = pd.DataFrame(p18_results)

        comparisons = []
        for _, r18 in df18.iterrows():
            # Match on dataset, task_id, model_family, and horizon if present
            cond = (
                (df17["dataset"] == r18["dataset"]) &
                (df17["task_id"] == r18["task_id"]) &
                (df17["model_family"] == r18["model_family"])
            )
            if "horizon_minutes" in r18 and "horizon_minutes" in df17.columns:
                cond = cond & (df17["horizon_minutes"] == r18["horizon_minutes"])
            if "model_variant" in r18 and "model_variant" in df17.columns:
                cond = cond & (df17["model_variant"] == r18["model_variant"])

            matched = df17[cond]
            if not matched.empty:
                r17 = matched.iloc[0]
                if task_type == "regression":
                    m17 = r17["mae"]
                    m18 = r18["mae"]
                    delta = m17 - m18
                    pct_gain = (delta / (m17 + 1e-6)) * 100.0
                    comparisons.append({
                        "dataset": r18["dataset"],
                        "task_id": r18["task_id"],
                        "horizon": r18.get("horizon_minutes"),
                        "model_family": r18["model_family"],
                        "p17_mae": m17,
                        "p18_optimized_mae": m18,
                        "delta_mae": round(delta, 3),
                        "relative_gain_pct": round(pct_gain, 2),
                    })
                else:
                    a17 = r17.get("auroc", 0.5)
                    a18 = r18.get("auroc", 0.5)
                    delta_a = a18 - a17
                    pct_a = (delta_a / (a17 + 1e-6)) * 100.0
                    comparisons.append({
                        "dataset": r18["dataset"],
                        "task_id": r18["task_id"],
                        "model_variant": r18.get("model_variant", "ALL"),
                        "model_family": r18["model_family"],
                        "p17_auroc": a17,
                        "p18_optimized_auroc": a18,
                        "delta_auroc": round(delta_a, 4),
                        "relative_gain_pct": round(pct_a, 2),
                    })
        return pd.DataFrame(comparisons)
