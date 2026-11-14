"""MIND-DM: Direct GRU vs LSTM Comparative Evaluator.
Prompt 20/54: Direct controlled head-to-head evaluation between GRU and LSTM across identical tasks and cohorts.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import time
import numpy as np
import pandas as pd
import torch

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.models.gru.gru_regressor import GRURegressor
from mind_dm.models.lstm.lstm_classifier import LSTMClassifier
from mind_dm.models.gru.gru_classifier import GRUClassifier


class GRUvsLSTMComparator:
    """Computes exact architectural, parameter, latency, and performance comparisons between GRU and LSTM."""

    def __init__(self, output_dir: Path = Path("artifacts/experiments/p20")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def compare_architecture_parameters(
        input_dim: int,
        hidden_dim: int,
        num_layers: int = 1,
    ) -> Dict[str, Any]:
        """Calculates exact parameter counts and architectural theoretical scaling."""
        gru_model = GRURegressor(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers)
        lstm_model = LSTMRegressor(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers)

        if hasattr(gru_model, "count_parameters"):
            gru_params = gru_model.count_parameters()["total_parameters"]
        else:
            gru_params = sum(p.numel() for p in gru_model.parameters())

        if hasattr(lstm_model, "count_parameters"):
            lstm_params = lstm_model.count_parameters()["total_parameters"]
        else:
            lstm_params = sum(p.numel() for p in lstm_model.parameters())

        param_reduction = (lstm_params - gru_params) / max(1, lstm_params) * 100.0

        return {
            "input_dim": input_dim,
            "hidden_dim": hidden_dim,
            "num_layers": num_layers,
            "gru_parameters": gru_params,
            "lstm_parameters": lstm_params,
            "parameter_difference": lstm_params - gru_params,
            "parameter_reduction_percent": param_reduction,
            "theoretical_gates_gru": 3,
            "theoretical_gates_lstm": 4,
        }

    @staticmethod
    def benchmark_inference_latency(
        batch_size: int = 32,
        seq_len: int = 96,
        input_dim: int = 4,
        hidden_dim: int = 64,
        num_trials: int = 50,
    ) -> Dict[str, Any]:
        """Empirically measures microsecond inference latency and throughput on CPU."""
        gru_model = GRURegressor(input_dim=input_dim, hidden_dim=hidden_dim).eval()
        lstm_model = LSTMRegressor(input_dim=input_dim, hidden_dim=hidden_dim).eval()

        dummy_x = torch.randn(batch_size, seq_len, input_dim)
        dummy_lens = torch.full((batch_size,), seq_len, dtype=torch.int64)

        # Warmup
        for _ in range(5):
            _ = gru_model(dummy_x, lengths=dummy_lens)
            _ = lstm_model(dummy_x, lengths=dummy_lens)

        # Measure GRU
        t0 = time.perf_counter()
        with torch.no_grad():
            for _ in range(num_trials):
                _ = gru_model(dummy_x, lengths=dummy_lens)
        gru_total = time.perf_counter() - t0
        gru_latency_ms = (gru_total / num_trials) * 1000.0

        # Measure LSTM
        t0 = time.perf_counter()
        with torch.no_grad():
            for _ in range(num_trials):
                _ = lstm_model(dummy_x, lengths=dummy_lens)
        lstm_total = time.perf_counter() - t0
        lstm_latency_ms = (lstm_total / num_trials) * 1000.0

        speedup_percent = (lstm_latency_ms - gru_latency_ms) / max(1e-6, lstm_latency_ms) * 100.0

        return {
            "batch_size": batch_size,
            "seq_len": seq_len,
            "gru_latency_ms_per_batch": round(gru_latency_ms, 3),
            "lstm_latency_ms_per_batch": round(lstm_latency_ms, 3),
            "gru_throughput_samples_sec": round((batch_size * num_trials) / max(1e-6, gru_total), 1),
            "lstm_throughput_samples_sec": round((batch_size * num_trials) / max(1e-6, lstm_total), 1),
            "latency_reduction_percent": round(speedup_percent, 2),
        }

    def generate_direct_comparison_table(
        self,
        gru_reg_results: List[Dict[str, Any]],
        p19_summary_path: Path = Path("artifacts/experiments/p19/p19_comprehensive_summary.json"),
    ) -> pd.DataFrame:
        """Constructs a direct tabular comparison of GRU and LSTM metrics across prediction horizons."""
        lstm_data = {}
        if p19_summary_path.exists():
            with open(p19_summary_path, "r", encoding="utf-8") as f:
                p19_json = json.load(f)
                for rec in p19_json.get("track_a_regression_summary", []):
                    key = (rec["dataset"], rec["horizon_minutes"])
                    lstm_data[key] = rec

        rows = []
        for gru_res in gru_reg_results:
            # Skip ablations in primary comparison
            if "raw_glucose" in gru_res["model_name"] or "lookback" in gru_res["model_name"]:
                continue

            ds = gru_res["dataset"]
            h = gru_res["horizon_minutes"]
            gru_mae = gru_res["test_metrics"]["mae"]
            gru_rmse = gru_res["test_metrics"]["rmse"]
            gru_zone_ab = gru_res["test_metrics"]["clarke_zone_ab"]

            lstm_rec = lstm_data.get((ds, h), {})
            lstm_mae = lstm_rec.get("lstm_mae", np.nan)
            lstm_rmse = lstm_rec.get("lstm_rmse", np.nan)
            lstm_zone_ab = lstm_rec.get("clarke_zone_ab", np.nan)

            delta_mae = gru_mae - lstm_mae if not np.isnan(lstm_mae) else 0.0

            rows.append({
                "dataset": ds,
                "horizon_minutes": h,
                "gru_mae": gru_mae,
                "lstm_mae": lstm_mae,
                "delta_mae_gru_minus_lstm": round(delta_mae, 2),
                "gru_rmse": gru_rmse,
                "lstm_rmse": lstm_rmse,
                "gru_clarke_zone_ab": gru_zone_ab,
                "lstm_clarke_zone_ab": lstm_zone_ab,
            })

        df = pd.DataFrame(rows)
        csv_path = self.output_dir / "p20_gru_vs_lstm_regression_comparison.csv"
        df.to_csv(csv_path, index=False)
        return df
