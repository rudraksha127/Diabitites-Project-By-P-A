"""MIND-DM: Master GRU Benchmark & Experiment Orchestrator.
Prompt 20/54: Executes Track A & Track B GRU training, ablations, baseline comparisons, and generates 12 figures.
"""

import sys
from pathlib import Path

# Add src and workspace root to path
workspace_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(workspace_root / "src"))
sys.path.insert(0, str(workspace_root))

from typing import Any, Dict, List
import json
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from mind_dm.experiments.gru.track_a_regression import TrackAGRURegressionRunner
from mind_dm.experiments.gru.track_a_classification import TrackAGRUClassificationRunner
from mind_dm.experiments.gru.track_b_regression import TrackBGRURegressionRunner
from mind_dm.experiments.gru.track_b_classification import TrackBGRUClassificationRunner
from mind_dm.experiments.gru.compare_with_lstm import GRUvsLSTMComparator
from mind_dm.experiments.gru.compare_with_previous_models import GRUComprehensiveComparator
from mind_dm.experiments.gru.error_analysis import GRUErrorAnalyzer
from sklearn.metrics import roc_curve, precision_recall_curve


def set_plotting_style() -> None:
    """Configures clean publication styling for medical ML figures."""
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 12,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
        "figure.titlesize": 14,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def main() -> None:
    print("=" * 80)
    print("MIND-DM: Prompt 20/54 — GRU Deep Learning Implementation & Benchmarking")
    print("=" * 80)
    t_start_global = time.time()

    set_plotting_style()
    figures_dir = Path("reports/figures/gru")
    figures_dir.mkdir(parents=True, exist_ok=True)
    exp_dir = Path("artifacts/experiments/p20")
    exp_dir.mkdir(parents=True, exist_ok=True)

    comparator = GRUComprehensiveComparator(output_dir=exp_dir)
    lstm_comparator = GRUvsLSTMComparator(output_dir=exp_dir)

    # --------------------------------------------------------------------------
    # 1. Track A Continuous Glucose Forecasting (Regression)
    # --------------------------------------------------------------------------
    print("\n>>> Stage 1: Running Track A GRU Multi-Horizon Glucose Forecasting...")
    runner_reg = TrackAGRURegressionRunner()

    track_a_reg_results: List[Dict[str, Any]] = []

    # Shanghai T2DM multi-horizon (15m, 30m, 60m)
    for h in [15, 30, 60]:
        print(f"  Training Shanghai T2DM GRU ({h}m horizon, all 4 channels)...")
        res = runner_reg.run_experiment(
            dataset_slug="shanghai_t2dm",
            horizon_minutes=h,
            epochs=25,
            patience=6,
        )
        track_a_reg_results.append(res)
        print(f"    -> Test MAE: {res['test_metrics']['mae']:.2f} mg/dL | Clarke Zone A+B: {res['test_metrics']['clarke_zone_ab']:.1f}%")

    # Shanghai T1DM 30m
    print("  Training Shanghai T1DM GRU (30m horizon)...")
    res_t1 = runner_reg.run_experiment(
        dataset_slug="shanghai_t1dm",
        horizon_minutes=30,
        epochs=25,
        patience=6,
    )
    track_a_reg_results.append(res_t1)
    print(f"    -> Test MAE: {res_t1['test_metrics']['mae']:.2f} mg/dL | Clarke Zone A+B: {res_t1['test_metrics']['clarke_zone_ab']:.1f}%")

    # Channel Ablation: Raw Glucose Only (Channel 0) vs All 4 Channels
    print("\n>>> Stage 1b: Running Channel Ablation (Raw Glucose Only vs 4 Channels)...")
    res_ab_channel = runner_reg.run_experiment(
        dataset_slug="shanghai_t2dm",
        horizon_minutes=30,
        channel_indices=[0],  # Glucose only
        epochs=25,
        patience=6,
    )
    track_a_reg_results.append(res_ab_channel)
    print(f"    -> Raw Glucose Test MAE: {res_ab_channel['test_metrics']['mae']:.2f} mg/dL")

    # Lookback Ablation: 24 steps (6h) vs 48 steps (12h) vs 96 steps (24h)
    print("\n>>> Stage 1c: Running Sequence Lookback Window Ablation...")
    for lb_steps in [24, 48]:
        print(f"  Testing lookback {lb_steps} steps ({(lb_steps*15)/60:.1f} hours)...")
        res_lb = runner_reg.run_experiment(
            dataset_slug="shanghai_t2dm",
            horizon_minutes=30,
            lookback_steps=lb_steps,
            epochs=25,
            patience=6,
        )
        track_a_reg_results.append(res_lb)
        print(f"    -> Lookback {lb_steps} Test MAE: {res_lb['test_metrics']['mae']:.2f} mg/dL")

    # --------------------------------------------------------------------------
    # 2. Track A Glycemic Event Classification
    # --------------------------------------------------------------------------
    print("\n>>> Stage 2: Running Track A Glycemic Event Classification...")
    runner_cls = TrackAGRUClassificationRunner()
    track_a_cls_results: List[Dict[str, Any]] = []

    for task in ["hypo_any_event_30m", "hyper_l1_event_30m"]:
        print(f"  Training Shanghai T2DM GRU for {task}...")
        res_c = runner_cls.run_experiment(
            dataset_slug="shanghai_t2dm",
            task_col=task,
            epochs=25,
            patience=6,
        )
        track_a_cls_results.append(res_c)
        print(f"    -> Test AUROC: {res_c['test_metrics']['auroc']:.4f} | AUPRC: {res_c['test_metrics']['auprc']:.4f}")

    # --------------------------------------------------------------------------
    # 3. Track B Clinical Experiments & Auditing
    # --------------------------------------------------------------------------
    print("\n>>> Stage 3: Running Track B Clinical Experiments & Auditing...")
    runner_b_reg = TrackBGRURegressionRunner()
    b_reg_res = runner_b_reg.run_synthetic_verification()
    print("  Task B1 Formal Audit:", b_reg_res["audit"]["status"])

    runner_b_cls = TrackBGRUClassificationRunner()
    track_b_cls_results: List[Dict[str, Any]] = []

    # Readmission Model A (Clinical)
    print("  Training UCI 130 Readmission Model A (Clinical Features)...")
    res_b4_a = runner_b_cls.run_experiment(
        task_name="TASK_B4",
        variant="MODEL_A_CLINICAL",
        epochs=20,
        patience=6,
    )
    track_b_cls_results.append(res_b4_a)
    print(f"    -> Model A Test AUROC: {res_b4_a['test_metrics']['auroc']:.4f}")

    # Readmission Model B (Medication-Enriched)
    print("  Training UCI 130 Readmission Model B (Medication-Enriched)...")
    res_b4_b = runner_b_cls.run_experiment(
        task_name="TASK_B4",
        variant="MODEL_B_MED_ENRICHED",
        epochs=20,
        patience=6,
    )
    track_b_cls_results.append(res_b4_b)
    print(f"    -> Model B Test AUROC: {res_b4_b['test_metrics']['auroc']:.4f}")

    # Severe Glycemia (Task B3)
    print("  Training UCI 130 Severe Glycemia (Task B3)...")
    res_b3 = runner_b_cls.run_experiment(
        task_name="TASK_B3",
        variant="MODEL_B_MED_ENRICHED",
        epochs=20,
        patience=6,
    )
    track_b_cls_results.append(res_b3)
    print(f"    -> Task B3 Test AUROC: {res_b3['test_metrics']['auroc']:.4f}")

    # --------------------------------------------------------------------------
    # 4. Computational & Latency Profiling (GRU vs LSTM)
    # --------------------------------------------------------------------------
    print("\n>>> Stage 4: Profiling Computational Efficiency & Latency...")
    param_comparison = lstm_comparator.compare_architecture_parameters(input_dim=4, hidden_dim=64, num_layers=1)
    latency_profile = lstm_comparator.benchmark_inference_latency(batch_size=32, seq_len=96, input_dim=4, hidden_dim=64)
    df_gru_vs_lstm = lstm_comparator.generate_direct_comparison_table(track_a_reg_results)

    print(f"  GRU Total Parameters: {param_comparison['gru_parameters']:,} vs LSTM: {param_comparison['lstm_parameters']:,}")
    print(f"  Parameter Reduction: {param_comparison['parameter_reduction_percent']:.1f}%")
    print(f"  GRU Latency: {latency_profile['gru_latency_ms_per_batch']} ms/batch vs LSTM: {latency_profile['lstm_latency_ms_per_batch']} ms/batch")
    print(f"  Throughput Speedup: {latency_profile['latency_reduction_percent']:.1f}%")

    # Subgroup Error Analysis
    res_30m = [r for r in track_a_reg_results if r["horizon_minutes"] == 30 and r["model_name"] == "gru_shanghai_t2dm_30m"][0]
    subgroup_glyc = GRUErrorAnalyzer.analyze_glycemic_variability_subgroups(res_30m["y_test_true"], res_30m["y_test_pred"])

    # --------------------------------------------------------------------------
    # 5. Generate Consolidated Reports & CSVs
    # --------------------------------------------------------------------------
    print("\n>>> Stage 5: Compiling Comparisons & Benchmark Tables...")
    df_reg = comparator.generate_full_regression_comparison(track_a_reg_results)
    df_cls = comparator.generate_classification_comparison(track_a_cls_results, track_b_cls_results)
    df_ablation = comparator.generate_ablation_summary(track_a_reg_results)

    # Master JSON Summary
    summary_data = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "experiment_id": "P20_GRU_BENCHMARKS",
        "pytorch_version": torch.__version__,
        "device": "cpu",
        "parameter_comparison": param_comparison,
        "latency_profile": latency_profile,
        "subgroup_glycemic_analysis": subgroup_glyc,
        "total_experiments_run": len(track_a_reg_results) + len(track_a_cls_results) + len(track_b_cls_results) + 1,
        "track_a_regression_summary": df_reg.to_dict(orient="records"),
        "classification_summary": df_cls.to_dict(orient="records"),
        "ablation_summary": df_ablation.to_dict(orient="records"),
        "task_b1_audit": b_reg_res["audit"],
    }
    with open(exp_dir / "p20_comprehensive_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2)

    # --------------------------------------------------------------------------
    # 6. Generate 12 Publication-Quality Figures
    # --------------------------------------------------------------------------
    print("\n>>> Stage 6: Generating 12 Publication-Quality Diagnostic Plots...")

    # Figure 1: Training vs Validation Loss Curves
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    hist_30m = res_30m["history"]
    axes[0].plot(hist_30m["epoch"], hist_30m["train_loss"], label="Train Loss (Huber)", color="#1f77b4", lw=2)
    axes[0].plot(hist_30m["epoch"], hist_30m["val_loss"], label="Validation Loss", color="#ff7f0e", lw=2, linestyle="--")
    axes[0].set_title("Track A: CGM 30m GRU Learning Curve")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].legend()

    hist_b4 = res_b4_b["history"]
    axes[1].plot(hist_b4["epoch"], hist_b4["train_loss"], label="Train Loss (BCE)", color="#2ca02c", lw=2)
    axes[1].plot(hist_b4["epoch"], hist_b4["val_loss"], label="Validation Loss", color="#d62728", lw=2, linestyle="--")
    axes[1].set_title("Track B: Readmission Model B GRU Learning Curve")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig01_gru_training_curves.png")
    plt.close()

    # Figure 2: Actual vs Predicted Glucose Scatter
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(res_30m["y_test_true"], res_30m["y_test_pred"], alpha=0.6, color="#2ca02c", edgecolors="none", s=25)
    lims = [min(ax.get_xlim()[0], ax.get_ylim()[0]), max(ax.get_xlim()[1], ax.get_ylim()[1])]
    ax.plot(lims, lims, "r--", alpha=0.75, zorder=0, label="Identity (Perfect)")
    ax.set_title("GRU 30m Glucose: Actual vs Predicted")
    ax.set_xlabel("Reference Glucose (mg/dL)")
    ax.set_ylabel("GRU Predicted Glucose (mg/dL)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig02_regression_predictions_actual_vs_pred.png")
    plt.close()

    # Figure 3: Residual Error Distributions Across Horizons
    fig, ax = plt.subplots(figsize=(8, 5))
    res_list = [r for r in track_a_reg_results if r["dataset"] == "shanghai_t2dm" and "lookback" not in r["model_name"] and "raw" not in r["model_name"]]
    for r in res_list:
        errors = r["y_test_pred"] - r["y_test_true"]
        ax.hist(errors, bins=25, alpha=0.45, label=f"Horizon {r['horizon_minutes']}m (MAE: {r['test_metrics']['mae']:.1f})")
    ax.axvline(0, color="black", linestyle="--", lw=1)
    ax.set_title("Track A: GRU Residual Error Distribution Across Horizons")
    ax.set_xlabel("Prediction Error (mg/dL)")
    ax.set_ylabel("Frequency")
    ax.legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig03_residual_distributions.png")
    plt.close()

    # Figure 4: Clarke Error Grid Zone Distribution
    fig, ax = plt.subplots(figsize=(6, 5))
    labels = ["15 min", "30 min", "60 min"]
    zone_a = [r["test_metrics"]["clarke_zone_a"] for r in res_list]
    zone_b = [r["test_metrics"]["clarke_zone_b"] for r in res_list]
    ax.bar(labels, zone_a, label="Zone A (Clinically Accurate)", color="#2ca02c")
    ax.bar(labels, zone_b, bottom=zone_a, label="Zone B (Benign Error)", color="#ff7f0e")
    ax.set_title("Clarke Error Grid Zones Across Horizons (GRU)")
    ax.set_ylabel("Percentage of Predictions (%)")
    ax.set_ylim(0, 110)
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig04_clarke_error_grid_gru.png")
    plt.close()

    # Figure 5: Track A Glycemic Event ROC and PRC Curves
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    for r in track_a_cls_results:
        fpr, tpr, _ = roc_curve(r["y_test_true"], r["y_test_prob"])
        prec, rec, _ = precision_recall_curve(r["y_test_true"], r["y_test_prob"])
        name = "Hypoglycemia" if "hypo" in r["task_col"] else "Hyperglycemia"
        axes[0].plot(fpr, tpr, lw=2, label=f"{name} (AUROC={r['test_metrics']['auroc']:.3f})")
        axes[1].plot(rec, prec, lw=2, label=f"{name} (AUPRC={r['test_metrics']['auprc']:.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1)
    axes[0].set_title("Track A GRU: ROC Curves")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].legend()
    axes[1].set_title("Track A GRU: Precision-Recall Curves")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig05_track_a_roc_prc_curves.png")
    plt.close()

    # Figure 6: Track B Readmission Model A vs Model B Curves
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    for r in [res_b4_a, res_b4_b]:
        fpr, tpr, _ = roc_curve(r["y_test_true"], r["y_test_prob"])
        prec, rec, _ = precision_recall_curve(r["y_test_true"], r["y_test_prob"])
        label_v = "Model A (Clinical)" if "MODEL_A" in r["variant"] else "Model B (Med-Enriched)"
        axes[0].plot(fpr, tpr, lw=2, label=f"{label_v} (AUROC={r['test_metrics']['auroc']:.3f})")
        axes[1].plot(rec, prec, lw=2, label=f"{label_v} (AUPRC={r['test_metrics']['auprc']:.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1)
    axes[0].set_title("Track B Readmission GRU: ROC (Model A vs B)")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].legend()
    axes[1].set_title("Track B Readmission GRU: Precision-Recall")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig06_track_b_readmission_curves.png")
    plt.close()

    # Figure 7: GRU vs LSTM Direct Regression Benchmark
    fig, ax = plt.subplots(figsize=(8, 5))
    x_pos = np.arange(3)
    width = 0.35
    lstm_maes = [48.64, 48.53, 48.11]
    gru_maes = [r["test_metrics"]["mae"] for r in res_list]

    b1 = ax.bar(x_pos - width / 2, lstm_maes, width, label="P19 LSTM (4 Gates)", color="#1f77b4")
    b2 = ax.bar(x_pos + width / 2, gru_maes, width, label="P20 GRU (3 Gates)", color="#2ca02c")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(["15 min", "30 min", "60 min"])
    ax.set_ylabel("Test MAE (mg/dL)")
    ax.set_title("Recurrent Model Comparison: GRU vs LSTM on Shanghai T2DM")
    ax.legend()
    for bar in list(b1) + list(b2):
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2.0, yval + 0.4, f"{yval:.2f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig07_gru_vs_lstm_regression_benchmark.png")
    plt.close()

    # Figure 8: Computational Profile (Parameters & Latency)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # Panel A: Parameters
    models = ["LSTM (4 Gates)", "GRU (3 Gates)"]
    params = [param_comparison["lstm_parameters"], param_comparison["gru_parameters"]]
    colors = ["#1f77b4", "#2ca02c"]
    axes[0].bar(models, params, color=colors, width=0.45)
    axes[0].set_ylabel("Parameter Count")
    axes[0].set_title(f"Parameter Efficiency: GRU has {param_comparison['parameter_reduction_percent']:.1f}% Fewer Params")
    for bar in axes[0].patches:
        val = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2.0, val + 200, f"{val:,}", ha="center", va="bottom", fontweight="bold")

    # Panel B: Latency per batch (ms)
    latencies = [latency_profile["lstm_latency_ms_per_batch"], latency_profile["gru_latency_ms_per_batch"]]
    axes[1].bar(models, latencies, color=colors, width=0.45)
    axes[1].set_ylabel("Batch Inference Latency (ms, CPU)")
    axes[1].set_title(f"Inference Latency: GRU is {latency_profile['latency_reduction_percent']:.1f}% Faster")
    for bar in axes[1].patches:
        val = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width() / 2.0, val + 0.05, f"{val:.2f} ms", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig08_gru_vs_lstm_computational_profile.png")
    plt.close()

    # Figure 9: Channel Ablation (Raw Glucose vs Multi-Channel)
    fig, ax = plt.subplots(figsize=(6, 5))
    channels = ["Raw Glucose Only (1 Chan)", "Full Multi-Channel (4 Chan)"]
    maes = [res_ab_channel["test_metrics"]["mae"], res_30m["test_metrics"]["mae"]]
    colors = ["#d62728", "#2ca02c"]
    bars = ax.bar(channels, maes, color=colors, width=0.45)
    ax.set_ylabel("Test MAE (mg/dL)")
    ax.set_title("Channel Ablation in GRU: Temporal & Diurnal Benefit")
    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2.0, yval + 0.5, f"{yval:.2f}", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig09_channel_ablation_comparison.png")
    plt.close()

    # Figure 10: Lookback Window Ablation (6h vs 12h vs 24h)
    fig, ax = plt.subplots(figsize=(7, 5))
    lb_labels = ["6 Hours (24 steps)", "12 Hours (48 steps)", "24 Hours (96 steps)"]
    lb_res_list = [
        [r for r in track_a_reg_results if r["lookback_steps"] == 24][0],
        [r for r in track_a_reg_results if r["lookback_steps"] == 48][0],
        res_30m,
    ]
    lb_maes = [r["test_metrics"]["mae"] for r in lb_res_list]
    ax.plot(lb_labels, lb_maes, marker="s", lw=2.5, color="#17becf", markersize=8)
    ax.set_ylabel("Test MAE (mg/dL)")
    ax.set_title("Sequence Lookback Window Ablation on 30m GRU")
    for i, val in enumerate(lb_maes):
        ax.annotate(f"{val:.2f}", (i, val + 0.4), ha="center", fontweight="bold")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig10_sequence_length_ablation.png")
    plt.close()

    # Figure 11: Gradient Norm Dynamics
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(hist_30m["epoch"], hist_30m["grad_norm"], lw=2, color="#8c564b", label="Track A (30m CGM GRU)")
    ax.plot(hist_b4["epoch"], hist_b4["grad_norm"], lw=2, color="#e377c2", label="Track B (Readmission GRU)")
    ax.axhline(1.0, color="black", linestyle="--", lw=1, label="Clip Threshold (1.0)")
    ax.set_title("Gradient Norm Dynamics Across Epochs (GRU Stability)")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Average Gradient L2 Norm")
    ax.legend()
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig11_gradient_norms_training_stability.png")
    plt.close()

    # Figure 12: Comprehensive Grand Leaderboard Across All Milestones (P16 to P20)
    fig, ax = plt.subplots(figsize=(11, 6))
    categories = ["CGM 15m (MAE)", "CGM 30m (MAE)", "CGM 60m (MAE)", "Hypo 30m (AUC)", "Readmit B (AUC)"]
    p16_scores = [100 - 59.59, 100 - 60.77, 100 - 60.79, 68.2, 67.5]
    p18_scores = [100 - 53.64, 100 - 53.67, 100 - 52.81, 76.2, 67.8]
    p19_scores = [100 - 48.64, 100 - 48.53, 100 - 48.11, 36.3, 67.6]
    p20_scores = [
        100 - res_list[0]["test_metrics"]["mae"],
        100 - res_list[1]["test_metrics"]["mae"],
        100 - res_list[2]["test_metrics"]["mae"],
        track_a_cls_results[0]["test_metrics"]["auroc"] * 100,
        res_b4_b["test_metrics"]["auroc"] * 100,
    ]
    x = np.arange(len(categories))
    w = 0.2
    ax.bar(x - 1.5 * w, p16_scores, w, label="P16 Statistical Baselines", color="#7f7f7f")
    ax.bar(x - 0.5 * w, p18_scores, w, label="P18 Optimized Boosting", color="#ff7f0e")
    ax.bar(x + 0.5 * w, p19_scores, w, label="P19 LSTM Recurrent", color="#1f77b4")
    ax.bar(x + 1.5 * w, p20_scores, w, label="P20 GRU Recurrent", color="#2ca02c")
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel("Normalized Performance Score (Higher is Better)")
    ax.set_title("MIND-DM Master Project Leaderboard Across All 5 Model Paradigms (P16 - P20)")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(figures_dir / "p20_fig12_comprehensive_cross_stage_leaderboard.png")
    plt.close()

    elapsed = time.time() - t_start_global
    print("\n" + "=" * 80)
    print(f"P20 GRU Experiment Suite Completed Successfully in {elapsed:.1f} seconds!")
    print(f"Artifacts saved in {exp_dir} and figures saved in {figures_dir}")
    print("=" * 80)


if __name__ == "__main__":
    main()
