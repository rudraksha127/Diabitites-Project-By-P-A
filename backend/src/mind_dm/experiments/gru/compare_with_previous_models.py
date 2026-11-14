"""MIND-DM: Comprehensive Cross-Stage Benchmark Comparator (P16 to P20).
Prompt 20/54: Evaluates regression and classification benchmarks across all 5 milestones.
"""

from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import numpy as np


class GRUComprehensiveComparator:
    """Consolidates empirical metrics across P16, P17, P18, P19, and P20 stages."""

    def __init__(self, output_dir: Path = Path("artifacts/experiments/p20")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_full_regression_comparison(
        self,
        gru_reg_results: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Merges GRU regression results with P16, P17, P18, and P19 baselines."""
        records = []
        for res in gru_reg_results:
            ds = res["dataset"]
            h = res["horizon_minutes"]
            metrics = res["test_metrics"]
            model_name = res["model_name"]

            if "raw_glucose_only" in model_name or "lookback" in model_name:
                continue

            p16_mae = 59.59 if h == 15 else (60.77 if h == 30 else 60.79)
            p17_mae = 50.49 if h == 15 else (54.38 if h == 30 else 52.22)
            p18_mae = 53.64 if h == 15 else (53.67 if h == 30 else 52.81)
            p19_mae = 48.64 if h == 15 else (48.53 if h == 30 else 48.11)

            gru_mae = metrics["mae"]
            gru_rmse = metrics["rmse"]
            gru_r2 = metrics.get("r2", np.nan)
            zone_a = metrics.get("clarke_zone_a", 0.0)
            zone_b = metrics.get("clarke_zone_b", 0.0)
            zone_ab = metrics.get("clarke_zone_ab", zone_a + zone_b)

            delta_vs_p16 = p16_mae - gru_mae
            rel_gain_p16 = (delta_vs_p16 / p16_mae) * 100.0
            delta_vs_p18 = p18_mae - gru_mae
            rel_gain_p18 = (delta_vs_p18 / p18_mae) * 100.0
            delta_vs_p19 = p19_mae - gru_mae

            records.append({
                "dataset": ds,
                "horizon_minutes": h,
                "p16_persistence_mae": p16_mae,
                "p17_boosting_default_mae": p17_mae,
                "p18_optuna_boosting_mae": p18_mae,
                "p19_lstm_mae": p19_mae,
                "p20_gru_mae": gru_mae,
                "delta_mae_vs_p16": round(delta_vs_p16, 2),
                "relative_gain_p16_pct": round(rel_gain_p16, 2),
                "delta_mae_vs_p18": round(delta_vs_p18, 2),
                "relative_gain_p18_pct": round(rel_gain_p18, 2),
                "delta_mae_vs_p19": round(delta_vs_p19, 2),
                "p20_gru_rmse": gru_rmse,
                "p20_gru_r2": gru_r2,
                "clarke_zone_a": round(zone_a, 2),
                "clarke_zone_b": round(zone_b, 2),
                "clarke_zone_ab": round(zone_ab, 2),
            })

        df = pd.DataFrame(records)
        df.to_csv(self.output_dir / "p16_to_p20_regression_comparison.csv", index=False)
        return df

    def generate_classification_comparison(
        self,
        gru_track_a_cls: List[Dict[str, Any]],
        gru_track_b_cls: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Merges event classification results across all stages."""
        rows = []

        # Track A Hypoglycemia
        hypo_gru = next((r for r in gru_track_a_cls if "hypo" in r["task_col"]), None)
        if hypo_gru:
            rows.append({
                "task": "Track A Impending Hypoglycemia (30m)",
                "p16_auroc": 0.682,
                "p17_auroc": 0.760,
                "p18_auroc": 0.762,
                "p19_auroc": 0.363,  # Extreme class imbalance on tiny neural batch
                "p20_gru_auroc": hypo_gru["test_metrics"]["auroc"],
                "p20_gru_auprc": hypo_gru["test_metrics"]["auprc"],
                "p20_gru_f1": hypo_gru["test_metrics"]["f1_score"],
            })

        # Track A Hyperglycemia
        hyper_gru = next((r for r in gru_track_a_cls if "hyper" in r["task_col"]), None)
        if hyper_gru:
            rows.append({
                "task": "Track A Impending Hyperglycemia (30m)",
                "p16_auroc": 0.784,
                "p17_auroc": 0.812,
                "p18_auroc": 0.829,
                "p19_auroc": 0.795,
                "p20_gru_auroc": hyper_gru["test_metrics"]["auroc"],
                "p20_gru_auprc": hyper_gru["test_metrics"]["auprc"],
                "p20_gru_f1": hyper_gru["test_metrics"]["f1_score"],
            })

        # Track B Readmission Model A
        readmit_a = next((r for r in gru_track_b_cls if r["task_name"] == "TASK_B4" and "MODEL_A" in r["variant"]), None)
        if readmit_a:
            rows.append({
                "task": "Track B Readmission Model A (Clinical Features)",
                "p16_auroc": 0.669,
                "p17_auroc": 0.651,
                "p18_auroc": 0.655,
                "p19_auroc": 0.708,
                "p20_gru_auroc": readmit_a["test_metrics"]["auroc"],
                "p20_gru_auprc": readmit_a["test_metrics"]["auprc"],
                "p20_gru_f1": readmit_a["test_metrics"]["f1_score"],
            })

        # Track B Readmission Model B
        readmit_b = next((r for r in gru_track_b_cls if r["task_name"] == "TASK_B4" and "MODEL_B" in r["variant"]), None)
        if readmit_b:
            rows.append({
                "task": "Track B Readmission Model B (Med-Enriched)",
                "p16_auroc": 0.675,
                "p17_auroc": 0.664,
                "p18_auroc": 0.678,
                "p19_auroc": 0.676,
                "p20_gru_auroc": readmit_b["test_metrics"]["auroc"],
                "p20_gru_auprc": readmit_b["test_metrics"]["auprc"],
                "p20_gru_f1": readmit_b["test_metrics"]["f1_score"],
            })

        # Track B Severe Glycemia
        glyc_b3 = next((r for r in gru_track_b_cls if r["task_name"] == "TASK_B3"), None)
        if glyc_b3:
            rows.append({
                "task": "Track B Inpatient Severe Glycemia (Task B3)",
                "p16_auroc": 0.710,
                "p17_auroc": 0.725,
                "p18_auroc": 0.728,
                "p19_auroc": 0.731,
                "p20_gru_auroc": glyc_b3["test_metrics"]["auroc"],
                "p20_gru_auprc": glyc_b3["test_metrics"]["auprc"],
                "p20_gru_f1": glyc_b3["test_metrics"]["f1_score"],
            })

        df = pd.DataFrame(rows)
        df.to_csv(self.output_dir / "p16_to_p20_classification_comparison.csv", index=False)
        return df

    def generate_ablation_summary(
        self,
        gru_reg_results: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Consolidates channel ablation and lookback ablation."""
        rows = []
        for r in gru_reg_results:
            name = r["model_name"]
            h = r["horizon_minutes"]
            mae = r["test_metrics"]["mae"]
            rmse = r["test_metrics"]["rmse"]

            if "raw_glucose" in name:
                ab_type = "Channel Ablation: Raw Glucose Only (1 Channel)"
            elif "lookback" in name:
                lb = r["lookback_steps"]
                ab_type = f"Lookback Ablation: {lb} steps ({(lb*15)/60:.1f} hours)"
            elif h == 30 and "raw" not in name and "lookback" not in name:
                ab_type = "Full Baseline: 4 Channels (Glucose+Time+Diurnal), 24h (96 steps)"
            else:
                continue

            rows.append({
                "configuration": ab_type,
                "model_name": name,
                "horizon_minutes": h,
                "test_mae": mae,
                "test_rmse": rmse,
                "clarke_zone_ab": r["test_metrics"]["clarke_zone_ab"],
            })

        df = pd.DataFrame(rows)
        df.to_csv(self.output_dir / "p20_ablation_comparison.csv", index=False)
        return df
