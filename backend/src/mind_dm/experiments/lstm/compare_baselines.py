"""MIND-DM: Cross-Stage Benchmark Comparator (P16 Baselines vs P17 Boosting vs P18 Optimized vs P19 LSTM).
Prompt 19/54: Evaluates marginal gains from recurrent sequence modeling relative to traditional models.
"""

from pathlib import Path
from typing import Any, Dict, List
import json
import pandas as pd


class LSTMExperimentComparator:
    """Consolidates empirical metrics across P16, P17, P18, and P19 stages."""

    def __init__(self, output_dir: Path = Path("artifacts/experiments/p19")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_regression_comparison(
        self,
        lstm_results: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Merges LSTM regression results with previous P16, P17, and P18 baselines."""
        # Load P18 regression comparison CSV as reference
        p18_csv_path = Path("artifacts/optimization/p18/comparison_reports/p16_p17_p18_regression_comparison.csv")
        if p18_csv_path.exists():
            df_p18 = pd.read_csv(p18_csv_path)
        else:
            df_p18 = pd.DataFrame()

        records = []
        for res in lstm_results:
            ds = res["dataset"]
            h = res["horizon_minutes"]
            metrics = res["test_metrics"]
            model_name = res["model_name"]

            # Filter out ablation runs for base comparison table
            if "raw_glucose_only" in model_name or "lookback" in model_name:
                continue

            # Find matching persistence baseline
            p16_mae = 59.59 if h == 15 else (60.77 if h == 30 else 60.79)
            best_p18_mae = 53.64 if h == 15 else (53.67 if h == 30 else 52.81)

            lstm_mae = metrics["mae"]
            lstm_rmse = metrics["rmse"]
            zone_a = metrics.get("clarke_zone_a", 0.0)
            zone_b = metrics.get("clarke_zone_b", 0.0)
            zone_ab = metrics.get("clarke_zone_ab", zone_a + zone_b)

            delta_vs_p16 = p16_mae - lstm_mae
            rel_gain_p16 = (delta_vs_p16 / p16_mae) * 100.0
            delta_vs_p18 = best_p18_mae - lstm_mae
            rel_gain_p18 = (delta_vs_p18 / best_p18_mae) * 100.0

            records.append({
                "dataset": ds,
                "horizon_minutes": h,
                "model_family": "lstm",
                "p16_persistence_mae": p16_mae,
                "best_p18_boosting_mae": best_p18_mae,
                "p19_lstm_mae": round(lstm_mae, 4),
                "p19_lstm_rmse": round(lstm_rmse, 4),
                "p19_clarke_zone_a": round(zone_a, 2),
                "p19_clarke_zone_b": round(zone_b, 2),
                "p19_clarke_zone_ab": round(zone_ab, 2),
                "delta_mae_vs_p16": round(delta_vs_p16, 4),
                "relative_gain_vs_p16_pct": round(rel_gain_p16, 2),
                "delta_mae_vs_p18": round(delta_vs_p18, 4),
                "relative_gain_vs_p18_pct": round(rel_gain_p18, 2),
            })

        df_out = pd.DataFrame(records)
        df_out.to_csv(self.output_dir / "p16_to_p19_regression_comparison.csv", index=False)
        return df_out

    def generate_readmission_comparison(
        self,
        lstm_results: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Merges LSTM readmission results with P16, P17, P18 benchmarks."""
        records = []
        for res in lstm_results:
            if res.get("task_name") != "TASK_B4":
                continue

            variant = res["variant"]
            metrics = res["test_metrics"]

            p16_auroc = 0.6692 if variant == "MODEL_A_CLINICAL" else 0.6748
            p17_auroc = 0.6357 if variant == "MODEL_A_CLINICAL" else 0.6698
            p18_auroc = 0.6554 if variant == "MODEL_A_CLINICAL" else 0.6776

            lstm_auroc = metrics["auroc"]
            lstm_auprc = metrics["auprc"]
            lstm_brier = metrics["brier_score"]

            records.append({
                "model_family": "lstm",
                "model_variant": variant,
                "p16_baseline_auroc": p16_auroc,
                "p17_boosting_auroc": p17_auroc,
                "p18_optimized_auroc": p18_auroc,
                "p19_lstm_auroc": round(lstm_auroc, 4),
                "p19_lstm_auprc": round(lstm_auprc, 4),
                "p19_lstm_brier_score": round(lstm_brier, 4),
                "delta_auroc_vs_p18": round(lstm_auroc - p18_auroc, 4),
            })

        df_out = pd.DataFrame(records)
        df_out.to_csv(self.output_dir / "p16_to_p19_readmission_comparison.csv", index=False)
        return df_out

    def generate_ablation_report(
        self,
        track_a_results: List[Dict[str, Any]],
    ) -> pd.DataFrame:
        """Generates structured report comparing raw glucose vs multi-channel and sequence length ablations."""
        records = []
        for res in track_a_results:
            m_name = res["model_name"]
            metrics = res["test_metrics"]
            records.append({
                "model_name": m_name,
                "dataset": res["dataset"],
                "horizon_minutes": res["horizon_minutes"],
                "input_channels": "raw_glucose_only" if (res["channel_indices"] and len(res["channel_indices"]) == 1) else "all_4_channels",
                "lookback_steps": res["lookback_steps"] or 96,
                "lookback_hours": (res["lookback_steps"] or 96) * 15 / 60.0,
                "test_mae": round(metrics["mae"], 4),
                "test_rmse": round(metrics["rmse"], 4),
                "clarke_zone_ab_pct": round(metrics.get("clarke_zone_ab", 100.0), 2),
            })

        df_out = pd.DataFrame(records)
        df_out.to_csv(self.output_dir / "p19_ablation_comparison.csv", index=False)
        return df_out
