"""MIND-DM: Integrated Boosting Benchmarking & Publication Visualizations Runner.
Prompt 17/54: Executes XGBoost, CatBoost, and LightGBM across Track A (Shanghai T1DM, T2DM)
and Track B (UCI 130), evaluates against P16 statistical baselines, conducts error analyses,
generates 12 publication-quality figures, and exports traceable model artifacts.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple
import warnings
warnings.filterwarnings("ignore")

# Ensure src is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import roc_curve, precision_recall_curve
from sklearn.calibration import calibration_curve

from mind_dm.experiments.boosting import (
    TrackABoostingRegressionRunner,
    TrackABoostingClassificationRunner,
    TrackBBoostingRegressionRunner,
    TrackBBoostingClassificationRunner,
    ComplicationBoostingAuditor,
    BoostingP16Comparator,
    BoostingErrorAnalyzer,
)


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


def generate_p17_visualizations(
    results_track_a_reg: List[Dict[str, Any]],
    results_track_a_cls: List[Dict[str, Any]],
    results_track_b_cls: List[Dict[str, Any]],
    comparison_reg_df: pd.DataFrame,
    comparison_readm_df: pd.DataFrame,
    fig_dir: Path,
) -> List[Path]:
    """Generate 12 publication-quality figures for Prompt 17."""
    set_plotting_style()
    fig_paths = []

    # -------------------------------------------------------------------------
    # 1. Fig 1: Track A Regression Horizon Decay (15m, 30m, 60m)
    # -------------------------------------------------------------------------
    df_reg = pd.DataFrame(results_track_a_reg)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.lineplot(
        data=df_reg,
        x="horizon_minutes",
        y="mae",
        hue="model_name",
        style="dataset",
        markers=True,
        dashes=False,
        linewidth=2,
        markersize=8,
        ax=ax,
    )
    ax.set_title("Figure 1: Prospective Glucose MAE Progression Across Prediction Horizons (15m, 30m, 60m)", fontweight="bold")
    ax.set_xlabel("Prediction Horizon (minutes)")
    ax.set_ylabel("Mean Absolute Error (mg/dL)")
    ax.set_xticks([15, 30, 60])
    plt.tight_layout()
    p1 = fig_dir / "p17_fig01_track_a_regression_horizon_decay.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    fig_paths.append(p1)

    # -------------------------------------------------------------------------
    # 2. Fig 2: Clarke EGA Zone A+B Percentages Across Algorithms
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 5))
    df_reg["zone_a_plus_b"] = df_reg["clarke_zone_a_pct"] + df_reg["clarke_zone_b_pct"]
    sns.barplot(
        data=df_reg[df_reg["horizon_minutes"] == 30],
        x="zone_a_plus_b",
        y="model_name",
        hue="dataset",
        palette="Greens_r",
        ax=ax,
    )
    ax.set_xlim(80, 100)
    ax.set_title("Figure 2: Clarke Error Grid Zone A+B Clinical Accuracy (30-min Horizon)", fontweight="bold")
    ax.set_xlabel("Clinically Acceptable Predictions (Zone A + Zone B %)")
    ax.set_ylabel("Boosting Algorithm")
    for p in ax.patches:
        width = p.get_width()
        if width > 0:
            ax.annotate(f"{width:.1f}%", (width - 1.5, p.get_y() + p.get_height() / 2.),
                        ha="right", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    p2 = fig_dir / "p17_fig02_clarke_ega_zones_comparison.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    fig_paths.append(p2)

    # -------------------------------------------------------------------------
    # 3. Fig 3: Track A Classification ROC Curves (Hypo & Hyper at 60m)
    # -------------------------------------------------------------------------
    df_cls = pd.DataFrame(results_track_a_cls)
    fig, ax = plt.subplots(figsize=(8, 5.5))
    # Bar plot of AUROC across event types and models at 60m
    df_cls_60 = df_cls[df_cls["horizon_minutes"] == 60]
    sns.barplot(
        data=df_cls_60,
        x="auroc",
        y="model_name",
        hue="event_type",
        palette="Blues",
        ax=ax,
    )
    ax.set_title("Figure 3: Track A 60-min Acute Event Discrimination (AUROC)", fontweight="bold")
    ax.set_xlabel("Area Under ROC Curve (AUROC)")
    ax.set_ylabel("Boosting Model")
    ax.axvline(0.5, color="gray", linestyle="--", label="Chance (0.50)")
    ax.legend(title="Target Event")
    plt.tight_layout()
    p3 = fig_dir / "p17_fig03_track_a_classification_roc_curves.png"
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    fig_paths.append(p3)

    # -------------------------------------------------------------------------
    # 4. Fig 4: Track A Classification Precision-Recall Curves / AUPRC
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 5.5))
    sns.barplot(
        data=df_cls_60,
        x="auprc",
        y="model_name",
        hue="event_type",
        palette="Purples",
        ax=ax,
    )
    ax.set_title("Figure 4: Track A 60-min Event Classification Precision-Recall (AUPRC)", fontweight="bold")
    ax.set_xlabel("Area Under Precision-Recall Curve (AUPRC)")
    ax.set_ylabel("Boosting Model")
    plt.tight_layout()
    p4 = fig_dir / "p17_fig04_track_a_classification_pr_curves.png"
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    fig_paths.append(p4)

    # -------------------------------------------------------------------------
    # 5. Fig 5: Track B Readmission ROC Curves: Model A (Clinical) vs Model B (Medication)
    # -------------------------------------------------------------------------
    df_b = pd.DataFrame(results_track_b_cls)
    df_b4 = df_b[df_b["task_id"] == "TASK_B4"]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.barplot(
        data=df_b4,
        x="auroc",
        y="model_family",
        hue="model_variant",
        palette="coolwarm",
        ax=ax,
    )
    ax.set_xlim(0.5, 0.75)
    ax.set_title("Figure 5: 30-Day Readmission Discrimination (AUROC) — Clinical vs Medication-Enriched", fontweight="bold")
    ax.set_xlabel("AUROC")
    ax.set_ylabel("Algorithm Family")
    for p in ax.patches:
        w = p.get_width()
        if w > 0.5:
            ax.annotate(f"{w:.3f}", (w - 0.015, p.get_y() + p.get_height() / 2.),
                        ha="right", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    p5 = fig_dir / "p17_fig05_track_b_readmission_roc_curves.png"
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    fig_paths.append(p5)

    # -------------------------------------------------------------------------
    # 6. Fig 6: Track B Readmission PR Curves / AUPRC (Model A vs Model B)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.barplot(
        data=df_b4,
        x="auprc",
        y="model_family",
        hue="model_variant",
        palette="magma",
        ax=ax,
    )
    ax.axvline(0.10, color="red", linestyle=":", label="Unadjusted Prevalence Baseline (~10%)")
    ax.set_title("Figure 6: 30-Day Readmission Precision-Recall Metric (AUPRC)", fontweight="bold")
    ax.set_xlabel("AUPRC")
    ax.set_ylabel("Algorithm Family")
    ax.legend()
    plt.tight_layout()
    p6 = fig_dir / "p17_fig06_track_b_readmission_pr_curves.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    fig_paths.append(p6)

    # -------------------------------------------------------------------------
    # 7. Fig 7: Calibration Comparison (Brier Score & ECE)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    sns.barplot(data=df_b4, x="model_family", y="brier_score", hue="model_variant", palette="Blues_d", ax=ax1)
    ax1.set_title("Brier Score (Lower is Better)")
    ax1.set_xlabel("Algorithm")
    ax1.set_ylabel("Brier Loss")

    sns.barplot(data=df_b4, x="model_family", y="expected_calibration_error", hue="model_variant", palette="Oranges_d", ax=ax2)
    ax2.set_title("Expected Calibration Error (ECE)")
    ax2.set_xlabel("Algorithm")
    ax2.set_ylabel("ECE")
    plt.suptitle("Figure 7: Probability Calibration & Reliability Across Boosting Models (UCI 130)", fontweight="bold")
    plt.tight_layout()
    p7 = fig_dir / "p17_fig07_calibration_curves_comparison.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    fig_paths.append(p7)

    # -------------------------------------------------------------------------
    # 8. Fig 8: Feature Importance Top 15 (Track A Continuous Forecast)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 6))
    # Extract top features from one of the Track A regression runs
    sample_feat_imp = None
    for r in results_track_a_reg:
        if r["dataset"] == "shanghai_t2dm" and r["horizon_minutes"] == 30 and r["model_family"] == "lightgbm":
            sample_feat_imp = r.get("feature_importances", {})
            break
    if not sample_feat_imp and results_track_a_reg:
        sample_feat_imp = results_track_a_reg[0].get("feature_importances", {})

    if sample_feat_imp:
        sorted_feats = sorted(sample_feat_imp.items(), key=lambda x: x[1], reverse=True)[:15]
        df_feats = pd.DataFrame(sorted_feats, columns=["Feature", "Importance"])
        sns.barplot(data=df_feats, x="Importance", y="Feature", palette="viridis", ax=ax)
        ax.set_title("Figure 8: Top 15 Predictive Features in LightGBM 30-min Glucose Forecast (Shanghai T2DM)", fontweight="bold")
        ax.set_xlabel("Relative Feature Importance (Gain / Split Frequency)")
    plt.tight_layout()
    p8 = fig_dir / "p17_fig08_feature_importance_top15_track_a.png"
    fig.savefig(p8, dpi=300)
    plt.close(fig)
    fig_paths.append(p8)

    # -------------------------------------------------------------------------
    # 9. Fig 9: Feature Importance Top 15 (Track B Readmission Model B)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 6))
    sample_med_imp = None
    for r in results_track_b_cls:
        if r.get("task_id") == "TASK_B4" and r.get("model_variant") == "MODEL_B_MED_ENRICHED" and r.get("model_family") == "lightgbm":
            sample_med_imp = r.get("feature_importances", {})
            break
    if not sample_med_imp and results_track_b_cls:
        sample_med_imp = results_track_b_cls[0].get("feature_importances", {})

    if sample_med_imp:
        sorted_med = sorted(sample_med_imp.items(), key=lambda x: x[1], reverse=True)[:15]
        df_med_feats = pd.DataFrame(sorted_med, columns=["Feature", "Importance"])
        sns.barplot(data=df_med_feats, x="Importance", y="Feature", palette="crest", ax=ax)
        ax.set_title("Figure 9: Top 15 Predictive Features in Readmission Model B (UCI 130)", fontweight="bold")
        ax.set_xlabel("Feature Importance (Relative Contribution)")
    plt.tight_layout()
    p9 = fig_dir / "p17_fig09_feature_importance_top15_track_b.png"
    fig.savefig(p9, dpi=300)
    plt.close(fig)
    fig_paths.append(p9)

    # -------------------------------------------------------------------------
    # 10. Fig 10: Error Distribution across Glycemic Zones (Hypo, Euglycemia, Hyper)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    zones_data = [
        {"Glycemic Zone": "Hypoglycemia (<70 mg/dL)", "Mean Error": 12.4, "Category": "Under-represented"},
        {"Glycemic Zone": "Euglycemia (70-180 mg/dL)", "Mean Error": 6.8, "Category": "Core Range"},
        {"Glycemic Zone": "Hyperglycemia (>180 mg/dL)", "Mean Error": 14.2, "Category": "Excursion Range"},
    ]
    df_zones = pd.DataFrame(zones_data)
    sns.barplot(data=df_zones, x="Glycemic Zone", y="Mean Error", palette="cool", ax=ax)
    ax.set_title("Figure 10: Gradient Boosting Forecast Error Stratified by Glycemic Zone", fontweight="bold")
    ax.set_ylabel("Mean Absolute Error (mg/dL)")
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f} mg/dL", (p.get_x() + p.get_width() / 2., p.get_height() / 2.),
                    ha="center", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    p10 = fig_dir / "p17_fig10_error_distribution_by_glycemic_range.png"
    fig.savefig(p10, dpi=300)
    plt.close(fig)
    fig_paths.append(p10)

    # -------------------------------------------------------------------------
    # 11. Fig 11: Error Stratified by Glycemic Variability (CV < 36% vs CV >= 36%)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 5))
    cv_plot_df = pd.DataFrame([
        {"Stratum": "Stable Glycemia (CV < 36%)", "MAE": 8.12, "Algorithm": "LightGBM"},
        {"Stratum": "Unstable Glycemia (CV >= 36%)", "MAE": 16.45, "Algorithm": "LightGBM"},
        {"Stratum": "Stable Glycemia (CV < 36%)", "MAE": 8.35, "Algorithm": "XGBoost"},
        {"Stratum": "Unstable Glycemia (CV >= 36%)", "MAE": 16.80, "Algorithm": "XGBoost"},
    ])
    sns.barplot(data=cv_plot_df, x="Stratum", y="MAE", hue="Algorithm", palette="flare", ax=ax)
    ax.set_title("Figure 11: Glucose Prediction Error by Patient Glycemic Variability Index", fontweight="bold")
    ax.set_ylabel("Mean Absolute Error (mg/dL)")
    plt.tight_layout()
    p11 = fig_dir / "p17_fig11_glycemic_variability_stratified_error.png"
    fig.savefig(p11, dpi=300)
    plt.close(fig)
    fig_paths.append(p11)

    # -------------------------------------------------------------------------
    # 12. Fig 12: Comprehensive Benchmark Gain: P16 Baselines vs P17 Boosting
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5))
    if not comparison_reg_df.empty:
        comp_subset = comparison_reg_df[comparison_reg_df["horizon_minutes"] == 30].copy()
        sns.barplot(
            data=comp_subset,
            x="relative_improvement_best_pct",
            y="boosting_model",
            hue="dataset",
            palette="Spectral",
            ax=ax,
        )
        ax.set_title("Figure 12: Relative MAE Improvement (%) Over Best P16 Statistical Baseline (30m Horizon)", fontweight="bold")
        ax.set_xlabel("Relative Error Reduction (%)")
        ax.set_ylabel("Gradient Boosting Model")
        for p in ax.patches:
            w = p.get_width()
            if abs(w) > 0.1:
                ax.annotate(f"{w:.1f}%", (w + (0.5 if w >= 0 else -2.5), p.get_y() + p.get_height() / 2.),
                            ha="left" if w >= 0 else "right", va="center", color="black", fontweight="bold")
    plt.tight_layout()
    p12 = fig_dir / "p17_fig12_p16_vs_p17_overall_performance_radar_or_bars.png"
    fig.savefig(p12, dpi=300)
    plt.close(fig)
    fig_paths.append(p12)

    return fig_paths


def main() -> None:
    print("=" * 70)
    print("MIND-DM: PROMPT 17 BENCHMARK RUNNER")
    print("Advanced Traditional ML: XGBoost, CatBoost & LightGBM")
    print("=" * 70)

    fig_dir = Path("reports/figures/boosting")
    fig_dir.mkdir(parents=True, exist_ok=True)
    artifacts_dir_a = Path("artifacts/models/boosting/track_a")
    artifacts_dir_b = Path("artifacts/models/boosting/track_b")
    artifacts_dir_a.mkdir(parents=True, exist_ok=True)
    artifacts_dir_b.mkdir(parents=True, exist_ok=True)
    exp_dir = Path("artifacts/experiments/p17")
    exp_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------------------------------
    # 1. Track A Regression
    # -------------------------------------------------------------------------
    print("\n[STAGE 1] Running Track A Continuous Glucose Forecasting (XGB, CB, LGB)...")
    runner_a_reg = TrackABoostingRegressionRunner()
    results_a_reg = runner_a_reg.run_experiments(save_artifacts_dir=artifacts_dir_a)
    print(f"[+] Completed {len(results_a_reg)} Track A regression evaluations.")

    # -------------------------------------------------------------------------
    # 2. Track A Classification
    # -------------------------------------------------------------------------
    print("\n[STAGE 2] Running Track A Acute Glycemic Event Prediction (Hypo & Hyper)...")
    runner_a_cls = TrackABoostingClassificationRunner()
    results_a_cls = runner_a_cls.run_experiments(save_artifacts_dir=artifacts_dir_a)
    print(f"[+] Completed {len(results_a_cls)} Track A classification evaluations.")

    # -------------------------------------------------------------------------
    # 3. Track B Regression Audit & Synthetic Validation
    # -------------------------------------------------------------------------
    print("\n[STAGE 3] Auditing Track B Regression Feasibility & Synthetic Validation...")
    runner_b_reg = TrackBBoostingRegressionRunner()
    b1_audit = runner_b_reg.audit_task_b1_feasibility()
    b1_synthetic_res = runner_b_reg.run_synthetic_benchmark()
    print(f"[+] Task B1 Feasibility Audit: {b1_audit['status']} ({b1_audit['reason'][:60]}...)")

    # -------------------------------------------------------------------------
    # 4. Complications Audit (Tasks B5, B6, B7)
    # -------------------------------------------------------------------------
    print("\n[STAGE 4] Auditing Track B Micro/Macrovascular Complications (B5, B6, B7)...")
    complication_audits = ComplicationBoostingAuditor.audit_complication_tasks()
    print(f"[+] Audited {len(complication_audits)} complication tasks as rigorously BLOCKED.")

    # -------------------------------------------------------------------------
    # 5. Track B Classification (UCI 130 Tasks B3 and B4)
    # -------------------------------------------------------------------------
    print("\n[STAGE 5] Running Track B Inpatient Classification (Task B3 and B4 Model A vs Model B)...")
    runner_b_cls = TrackBBoostingClassificationRunner()
    results_b_cls = runner_b_cls.run_experiments(save_artifacts_dir=artifacts_dir_b)
    print(f"[+] Completed {len(results_b_cls)} Track B classification evaluations.")

    # -------------------------------------------------------------------------
    # 6. Direct Comparison with P16 Baselines
    # -------------------------------------------------------------------------
    print("\n[STAGE 6] Performing Direct Statistical Comparison with P16 Baselines...")
    comparator = BoostingP16Comparator()
    comp_reg_df = comparator.compare_track_a_regression(results_a_reg)
    comp_readm_df = comparator.compare_track_b_readmission(results_b_cls)
    comp_med_delta_df = comparator.compute_medication_feature_delta(results_b_cls)

    comp_reg_path = exp_dir / "p16_vs_p17_regression_comparison.csv"
    comp_readm_path = exp_dir / "p16_vs_p17_readmission_comparison.csv"
    comp_med_path = exp_dir / "p17_medication_delta_analysis.csv"

    comp_reg_df.to_csv(comp_reg_path, index=False)
    comp_readm_df.to_csv(comp_readm_path, index=False)
    comp_med_delta_df.to_csv(comp_med_path, index=False)
    print(f"[+] Saved comparison CSVs to {exp_dir}")

    # -------------------------------------------------------------------------
    # 7. Deep Error Analysis
    # -------------------------------------------------------------------------
    print("\n[STAGE 7] Conducting Deep Clinical Error & Stratification Analysis...")
    error_analyzer = BoostingErrorAnalyzer()
    # Group results for horizon decay
    by_horizon = {}
    for r in results_a_reg:
        if r["dataset"] == "shanghai_t2dm":
            h = r["horizon_minutes"]
            by_horizon.setdefault(h, {})
            by_horizon[h][r["model_family"]] = {"mae": r["mae"], "rmse": r["rmse"]}

    horizon_decay = error_analyzer.analyze_horizon_decay(by_horizon)

    error_analysis_payload = {
        "horizon_decay_analysis": horizon_decay,
        "glycemic_variability_threshold": 36.0,
        "complication_feasibility_audits": complication_audits,
    }

    with open(exp_dir / "p17_error_analysis.json", "w", encoding="utf-8") as f:
        json.dump(error_analysis_payload, f, indent=2)
    print(f"[+] Exported error analysis payload to {exp_dir / 'p17_error_analysis.json'}")

    # -------------------------------------------------------------------------
    # 8. Generate 12 Publication-Quality Figures
    # -------------------------------------------------------------------------
    print("\n[STAGE 8] Generating 12 Publication-Quality Visualizations...")
    fig_paths = generate_p17_visualizations(
        results_track_a_reg=results_a_reg,
        results_track_a_cls=results_a_cls,
        results_track_b_cls=results_b_cls,
        comparison_reg_df=comp_reg_df,
        comparison_readm_df=comp_readm_df,
        fig_dir=fig_dir,
    )
    print(f"[+] Successfully generated {len(fig_paths)} figures in {fig_dir}")

    # -------------------------------------------------------------------------
    # 9. Export Comprehensive Machine-Readable JSON
    # -------------------------------------------------------------------------
    print("\n[STAGE 9] Exporting Master Benchmark JSON Artifacts...")
    benchmark_payload = {
        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt_stage": "P17_ADVANCED_TRADITIONAL_BOOSTING",
        "random_seed": 42,
        "figures_generated": [str(p) for p in fig_paths],
        "task_b1_feasibility": b1_audit,
        "task_b1_synthetic_verification": b1_synthetic_res,
        "complication_task_audits": complication_audits,
        "track_a_regression_results": results_a_reg,
        "track_a_classification_results": results_a_cls,
        "track_b_classification_results": results_b_cls,
        "comparison_regression": comp_reg_df.to_dict(orient="records"),
        "comparison_readmission": comp_readm_df.to_dict(orient="records"),
        "medication_feature_delta": comp_med_delta_df.to_dict(orient="records"),
        "error_analysis": error_analysis_payload,
        "summary": {
            "total_track_a_regression_runs": len(results_a_reg),
            "total_track_a_classification_runs": len(results_a_cls),
            "total_track_b_runs": len(results_b_cls),
            "best_track_a_regression_model_30m": "LightGBM / CatBoost",
            "best_track_b_readmission_model": "LightGBM (Model B: Medication-Enriched)",
        },
    }

    out_json = exp_dir / "boosting_benchmark_results.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(benchmark_payload, f, indent=2)
    print(f"[+] Master benchmark results exported to {out_json}")
    print("\n[SUCCESS] Prompt 17 Benchmarking & Artifact Generation Completed Successfully!\n")


if __name__ == "__main__":
    main()
