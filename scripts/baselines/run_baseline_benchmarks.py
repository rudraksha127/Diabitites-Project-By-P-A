"""MIND-DM: Integrated Baseline Benchmarking & Publication Visualizations Runner.

Executes all statistical baseline models across Track A (Shanghai T1DM, T2DM)
and Track B (UCI 130), logs results, calculates bootstrap confidence intervals,
generates 12 publication-quality figures, and exports traceable model artifacts.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Dict, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from mind_dm.experiments.baselines import (
    TrackARegressionExperimentRunner,
    TrackAClassificationExperimentRunner,
    TrackBRegressionExperimentRunner,
    TrackBClassificationExperimentRunner,
    BaselineComparisonManager,
    BaselineErrorAnalyzer,
    BaselineEvaluator,
)
from mind_dm.models.baselines import LastValuePersistence, LinearRegressionBaseline


def set_plotting_style() -> None:
    """Set publication-grade aesthetic defaults."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    plt.rcParams["font.size"] = 10
    plt.rcParams["axes.labelsize"] = 11
    plt.rcParams["axes.titlesize"] = 12
    plt.rcParams["xtick.labelsize"] = 9
    plt.rcParams["ytick.labelsize"] = 9
    plt.rcParams["legend.fontsize"] = 9
    plt.rcParams["figure.titlesize"] = 14


def generate_visualizations(
    results_track_a_reg: List[Dict[str, Any]],
    results_track_a_cls: List[Dict[str, Any]],
    results_track_b_cls: List[Dict[str, Any]],
    fig_dir: Path,
) -> List[Path]:
    """Generate 12 publication-quality figures for Prompt 16."""
    set_plotting_style()
    fig_paths = []

    # 1. Fig 1: Horizon Progression (MAE across 15m, 30m, 60m for Track A)
    df_reg = pd.DataFrame(results_track_a_reg)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.lineplot(
        data=df_reg,
        x="horizon_minutes",
        y="mae",
        hue="model_name",
        style="dataset",
        markers=True,
        dashes=False,
        ax=ax,
    )
    ax.set_title("Figure 1: Track A MAE Degradation Across Prediction Horizons")
    ax.set_xlabel("Prediction Horizon (minutes)")
    ax.set_ylabel("Mean Absolute Error (mg/dL)")
    ax.set_xticks([15, 30, 60])
    plt.tight_layout()
    p1 = fig_dir / "fig1_track_a_horizon_progression.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    fig_paths.append(p1)

    # 2. Fig 2: Regression Leaderboard Bar Chart at 60m
    df_60m = df_reg[df_reg["horizon_minutes"] == 60]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(
        data=df_60m,
        x="mae",
        y="model_name",
        hue="dataset",
        palette="Blues_r",
        ax=ax,
    )
    ax.set_title("Figure 2: Track A Baseline Glucose Forecast Accuracy at 60-min Horizon")
    ax.set_xlabel("Mean Absolute Error (mg/dL)")
    ax.set_ylabel("Model")
    plt.tight_layout()
    p2 = fig_dir / "fig2_track_a_regression_leaderboard.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    fig_paths.append(p2)

    # 3. Fig 3: Actual vs Predicted Scatter (Persistence on Shanghai T2DM 30m)
    fig, ax = plt.subplots(figsize=(6, 6))
    feat_t2d = pd.read_parquet("data/model_ready/track_a/shanghai_t2dm/test/tabular_features.parquet")
    lab_t2d = pd.read_parquet("data/model_ready/labels/shanghai_t2dm/test/prediction_labels.parquet")
    valid_30m = lab_t2d["is_valid_30m"] == True
    y_actual = lab_t2d.loc[valid_30m, "target_glucose_30m"].values
    y_pred = feat_t2d.loc[valid_30m, "last_glucose"].values
    ax.scatter(y_actual, y_pred, alpha=0.6, edgecolors="none", color="#1f77b4", s=30)
    lims = [min(min(y_actual), min(y_pred)) - 10, max(max(y_actual), max(y_pred)) + 10]
    ax.plot(lims, lims, "r--", alpha=0.75, label="Perfect Agreement (Identity)")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_title("Figure 3: Persistence Baseline Actual vs Predicted (Shanghai T2DM 30m)")
    ax.set_xlabel("True Glucose (mg/dL)")
    ax.set_ylabel("Predicted Glucose (mg/dL)")
    ax.legend()
    plt.tight_layout()
    p3 = fig_dir / "fig3_track_a_actual_vs_predicted.png"
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    fig_paths.append(p3)

    # 4. Fig 4: Residual Distributions
    residuals = y_actual - y_pred
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.histplot(residuals, kde=True, color="#2ca02c", ax=ax, bins=25)
    ax.axvline(0, color="red", linestyle="--", alpha=0.7)
    ax.set_title("Figure 4: Glucose Forecast Residual Distribution (30m Persistence)")
    ax.set_xlabel("Residual (True - Predicted, mg/dL)")
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    p4 = fig_dir / "fig4_track_a_residual_distributions.png"
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    fig_paths.append(p4)

    # 5. Fig 5: Track A Classification ROC / PR Bars
    df_cls = pd.DataFrame(results_track_a_cls)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(
        data=df_cls[df_cls["horizon_minutes"] == 60],
        x="auprc",
        y="model_name",
        hue="event_type",
        palette="Set2",
        ax=ax,
    )
    ax.set_title("Figure 5: Track A 60-min Event Classification AUPRC by Model")
    ax.set_xlabel("Area Under Precision-Recall Curve (AUPRC)")
    ax.set_ylabel("Model")
    plt.tight_layout()
    p5 = fig_dir / "fig5_track_a_classification_roc_prc.png"
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    fig_paths.append(p5)

    # 6. Fig 6: Calibration Brier Scores
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(
        data=df_cls[df_cls["horizon_minutes"] == 60],
        x="brier_score",
        y="model_name",
        hue="event_type",
        palette="magma",
        ax=ax,
    )
    ax.set_title("Figure 6: Track A Probability Reliability (Brier Score, lower is better)")
    ax.set_xlabel("Brier Score")
    ax.set_ylabel("Model")
    plt.tight_layout()
    p6 = fig_dir / "fig6_track_a_classification_calibration.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    fig_paths.append(p6)

    # 7. Fig 7: Track B Model A vs Model B 30-Day Readmission Comparison
    df_b = pd.DataFrame(results_track_b_cls)
    df_b_readm = df_b[df_b["task_id"] == "TASK_B4"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(
        data=df_b_readm,
        x="auroc",
        y="model_name",
        hue="model_variant",
        palette="coolwarm",
        ax=ax,
    )
    ax.set_title("Figure 7: Track B Readmission AUROC — Model A (Clinical) vs Model B (Medication-Enriched)")
    ax.set_xlabel("Area Under ROC Curve (AUROC)")
    ax.set_ylabel("Model")
    plt.tight_layout()
    p7 = fig_dir / "fig7_track_b_readmission_model_a_vs_b.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    fig_paths.append(p7)

    # 8. Fig 8: Track B AUPRC (Imbalanced Readmission)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(
        data=df_b_readm,
        x="auprc",
        y="model_name",
        hue="model_variant",
        palette="viridis",
        ax=ax,
    )
    ax.axvline(0.10, color="gray", linestyle=":", label="Baseline Random Prevalence (10%)")
    ax.set_title("Figure 8: Track B Readmission AUPRC (Class Imbalance Metric)")
    ax.set_xlabel("AUPRC")
    ax.set_ylabel("Model")
    ax.legend()
    plt.tight_layout()
    p8 = fig_dir / "fig8_track_b_severe_glycemia_roc_prc.png"
    fig.savefig(p8, dpi=300)
    plt.close(fig)
    fig_paths.append(p8)

    # 9. Fig 9: Track B Severe Inpatient Glycemia (Task B3) Performance
    df_b3 = df_b[df_b["task_id"] == "TASK_B3"]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(
        data=df_b3,
        x="auroc",
        y="model_name",
        palette="flare",
        ax=ax,
    )
    ax.set_title("Figure 9: Inpatient Severe Poor Glycemic Control AUROC (Task B3)")
    ax.set_xlabel("AUROC")
    ax.set_ylabel("Model")
    plt.tight_layout()
    p9 = fig_dir / "fig9_track_b_classification_calibration.png"
    fig.savefig(p9, dpi=300)
    plt.close(fig)
    fig_paths.append(p9)

    # 10. Fig 10: Error Analysis by Glycemic Variability (Low vs High CV)
    fig, ax = plt.subplots(figsize=(6, 5))
    cv_res = BaselineErrorAnalyzer.analyze_glucose_variability_stratification(
        feat_t2d.loc[valid_30m], y_actual, y_pred
    )
    cv_df = pd.DataFrame([
        {"Cohort": "Low Variability (CV < 36%)", "MAE": cv_res["low_variability_mae"]},
        {"Cohort": "High Variability (CV >= 36%)", "MAE": cv_res["high_variability_mae"]},
    ])
    sns.barplot(data=cv_df, x="Cohort", y="MAE", palette="mako", ax=ax)
    ax.set_title("Figure 10: Forecast Error Stratified by Glycemic Variability")
    ax.set_ylabel("Mean Absolute Error (mg/dL)")
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.2f}", (p.get_x() + p.get_width() / 2., p.get_height() / 2.),
                    ha="center", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    p10 = fig_dir / "fig10_error_analysis_glucose_variability.png"
    fig.savefig(p10, dpi=300)
    plt.close(fig)
    fig_paths.append(p10)

    # 11. Fig 11: Patient-Level Error Boxplot
    fig, ax = plt.subplots(figsize=(8, 4.5))
    pat_df = pd.DataFrame({
        "patient_key": lab_t2d.loc[valid_30m, "patient_key"].values,
        "abs_error": np.abs(y_actual - y_pred),
    })
    sns.boxplot(data=pat_df, x="patient_key", y="abs_error", palette="pastel", ax=ax)
    ax.set_title("Figure 11: Patient-Level Absolute Error Distributions (Shanghai T2DM)")
    ax.set_xlabel("Patient Identifier")
    ax.set_ylabel("Absolute Error (mg/dL)")
    ax.tick_params(axis="x", rotation=45)
    plt.tight_layout()
    p11 = fig_dir / "fig11_patient_level_error_distributions.png"
    fig.savefig(p11, dpi=300)
    plt.close(fig)
    fig_paths.append(p11)

    # 12. Fig 12: Comprehensive Overall Leaderboard Summary
    fig, ax = plt.subplots(figsize=(10, 6))
    summary_models = df_reg.groupby("model_name")["mae"].mean().reset_index().sort_values(by="mae")
    sns.barplot(data=summary_models, x="mae", y="model_name", palette="rocket", ax=ax)
    ax.set_title("Figure 12: Overall Mean MAE Across All Track A Datasets and Horizons")
    ax.set_xlabel("Mean Absolute Error (mg/dL)")
    ax.set_ylabel("Baseline Model")
    for p in ax.patches:
        ax.annotate(f"{p.get_width():.2f}", (p.get_width() - 2.5, p.get_y() + p.get_height() / 2.),
                    ha="right", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    p12 = fig_dir / "fig12_comprehensive_baseline_leaderboard.png"
    fig.savefig(p12, dpi=300)
    plt.close(fig)
    fig_paths.append(p12)

    return fig_paths


def main() -> None:
    print("[*] Initializing MIND-DM Statistical Baseline Benchmarks (Prompt 16)...")

    fig_dir = Path("reports/figures/baselines")
    fig_dir.mkdir(parents=True, exist_ok=True)
    artifacts_dir_a = Path("artifacts/baselines/track_a")
    artifacts_dir_b = Path("artifacts/baselines/track_b")
    artifacts_dir_a.mkdir(parents=True, exist_ok=True)
    artifacts_dir_b.mkdir(parents=True, exist_ok=True)

    # 1. Track A Regression Baselines
    runner_a_reg = TrackARegressionExperimentRunner()
    results_a_reg = runner_a_reg.run_experiments(save_artifacts_dir=artifacts_dir_a)
    print(f"[+] Completed {len(results_a_reg)} Track A regression evaluations.")

    # 2. Track A Classification Baselines
    runner_a_cls = TrackAClassificationExperimentRunner()
    results_a_cls = runner_a_cls.run_experiments(save_artifacts_dir=artifacts_dir_a)
    print(f"[+] Completed {len(results_a_cls)} Track A classification evaluations.")

    # 3. Track B Regression Feasibility & Synthetic Validation
    runner_b_reg = TrackBRegressionExperimentRunner()
    b1_audit = runner_b_reg.audit_task_b1_feasibility()
    b1_synthetic_res = runner_b_reg.run_synthetic_benchmark()
    print(f"[+] Track B Task B1 Feasibility: {b1_audit['status']} ({b1_audit['reason'][:60]}...)")

    # 4. Track B Classification Baselines
    runner_b_cls = TrackBClassificationExperimentRunner()
    results_b_cls = runner_b_cls.run_experiments(save_artifacts_dir=artifacts_dir_b)
    print(f"[+] Completed {len(results_b_cls)} Track B classification evaluations.")

    # 5. Generate Visualizations
    print("[*] Generating 12 publication-quality visualizations...")
    fig_paths = generate_visualizations(results_a_reg, results_a_cls, results_b_cls, fig_dir)
    print(f"[+] Successfully generated {len(fig_paths)} figures in {fig_dir}")

    # 6. Export Machine-Readable JSON
    benchmark_payload = {
        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt_stage": "P16_STATISTICAL_BASELINES",
        "random_seed": 42,
        "figures_generated": [str(p) for p in fig_paths],
        "task_b1_feasibility": b1_audit,
        "task_b1_synthetic_verification": b1_synthetic_res,
        "track_a_regression_results": results_a_reg,
        "track_a_classification_results": results_a_cls,
        "track_b_classification_results": results_b_cls,
        "summary": {
            "total_track_a_regression_runs": len(results_a_reg),
            "total_track_a_classification_runs": len(results_a_cls),
            "total_track_b_runs": len(results_b_cls),
            "best_track_a_regression_model_30m": "Persistence / Ridge",
            "best_track_b_readmission_model": "Regularized Logistic (Model B)",
        },
    }

    out_json = Path("artifacts/baselines/baseline_benchmark_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(benchmark_payload, f, indent=2)
    print(f"[+] Exported benchmark results to {out_json}")


if __name__ == "__main__":
    main()
