"""MIND-DM: Track A CGM Statistical Profiling & Glycemic Variability Analyzer.

Performs read-only exploratory statistical profiling across continuous glucose
monitoring (CGM) cohorts (Shanghai T1D and Shanghai T2D), computing distribution
statistics, sampling intervals, Time-in-Range (TIR/TBR/TAR), Glucose Management
Indicator (GMI), and generating publication-grade plots.
"""

import argparse
import datetime
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import xlrd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.profile_cgm")


def read_cgm_file(file_path: Path) -> Tuple[List[datetime.datetime], List[Optional[float]], Dict[str, Any]]:
    """Extract timestamps and continuous glucose values from .xlsx or .xls file."""
    timestamps: List[datetime.datetime] = []
    glucose: List[Optional[float]] = []
    event_counts = {"cbg": 0, "ketone": 0, "meal": 0, "insulin_sc": 0, "csii_bolus": 0}

    if file_path.suffix.lower() == ".xlsx":
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        ws = wb.active
        rows = ws.iter_rows(values_only=True)
        try:
            header = next(rows)
        except StopIteration:
            wb.close()
            return [], [], event_counts

        for r in rows:
            if not r or r[0] is None:
                continue
            ts = r[0]
            if isinstance(ts, str):
                try:
                    ts = datetime.datetime.fromisoformat(ts.replace("/", "-"))
                except Exception:
                    continue
            elif not isinstance(ts, datetime.datetime):
                continue

            g_val = r[1]
            g_float = None
            if g_val is not None:
                try:
                    g_float = float(g_val)
                except ValueError:
                    g_float = None

            timestamps.append(ts)
            glucose.append(g_float)

            # Track event presence
            if len(r) > 2 and r[2] is not None and str(r[2]).strip() != "":
                event_counts["cbg"] += 1
            if len(r) > 3 and r[3] is not None and str(r[3]).strip() != "":
                event_counts["ketone"] += 1
            if len(r) > 4 and r[4] is not None and str(r[4]).strip() not in ["", "data not available"]:
                event_counts["meal"] += 1
            if len(r) > 6 and r[6] is not None and str(r[6]).strip() != "":
                event_counts["insulin_sc"] += 1
            if len(r) > 8 and r[8] is not None and str(r[8]).strip() != "":
                event_counts["csii_bolus"] += 1

        wb.close()

    elif file_path.suffix.lower() == ".xls":
        book = xlrd.open_workbook(file_path)
        sheet = book.sheet_by_index(0)
        for row_idx in range(1, sheet.nrows):
            cell_date = sheet.cell_value(row_idx, 0)
            if cell_date == "" or cell_date is None:
                continue
            try:
                dt_tuple = xlrd.xldate_as_tuple(cell_date, book.datemode)
                ts = datetime.datetime(*dt_tuple)
            except Exception:
                continue

            cell_g = sheet.cell_value(row_idx, 1)
            g_float = None
            if cell_g != "" and cell_g is not None:
                try:
                    g_float = float(cell_g)
                except ValueError:
                    g_float = None

            timestamps.append(ts)
            glucose.append(g_float)

            if sheet.ncols > 2 and sheet.cell_value(row_idx, 2) != "":
                event_counts["cbg"] += 1
            if sheet.ncols > 3 and sheet.cell_value(row_idx, 3) != "":
                event_counts["ketone"] += 1
            if sheet.ncols > 4 and sheet.cell_value(row_idx, 4) not in ["", "data not available"]:
                event_counts["meal"] += 1
            if sheet.ncols > 6 and sheet.cell_value(row_idx, 6) != "":
                event_counts["insulin_sc"] += 1
            if sheet.ncols > 8 and sheet.cell_value(row_idx, 8) != "":
                event_counts["csii_bolus"] += 1

    return timestamps, glucose, event_counts


def compute_patient_cgm_profile(
    patient_id_pseudo: str,
    timestamps: List[datetime.datetime],
    glucose: List[Optional[float]],
    events: Dict[str, Any],
) -> Dict[str, Any]:
    """Compute detailed clinical statistics and sampling metrics for an individual patient."""
    total_records = len(timestamps)
    valid_g = np.array([g for g in glucose if g is not None and not np.isnan(g)], dtype=float)
    valid_count = len(valid_g)
    missing_count = total_records - valid_count
    missing_pct = round((missing_count / total_records * 100), 2) if total_records > 0 else 0.0

    if valid_count == 0:
        return {
            "patient_id": patient_id_pseudo,
            "total_records": total_records,
            "valid_records": 0,
            "missing_pct": 100.0,
            "glucose_stats": None,
        }

    # Distribution statistics (mg/dL)
    mean_g = float(np.mean(valid_g))
    median_g = float(np.median(valid_g))
    std_g = float(np.std(valid_g, ddof=1)) if valid_count > 1 else 0.0
    var_g = float(np.var(valid_g, ddof=1)) if valid_count > 1 else 0.0
    min_g = float(np.min(valid_g))
    max_g = float(np.max(valid_g))
    p5, p25, p50, p75, p90, p95 = [float(p) for p in np.percentile(valid_g, [5, 25, 50, 75, 90, 95])]
    iqr_g = p75 - p25
    cv_g = float((std_g / mean_g) * 100) if mean_g > 0 else 0.0

    # International Consensus Time in Range (TIR) metrics
    tbr_l2 = float(np.mean(valid_g < 54.0) * 100)
    tbr_l1 = float(np.mean((valid_g >= 54.0) & (valid_g < 70.0)) * 100)
    tbr_total = tbr_l1 + tbr_l2

    tir = float(np.mean((valid_g >= 70.0) & (valid_g <= 180.0)) * 100)

    tar_l1 = float(np.mean((valid_g > 180.0) & (valid_g <= 250.0)) * 100)
    tar_l2 = float(np.mean(valid_g > 250.0) * 100)
    tar_total = tar_l1 + tar_l2

    # Glucose Management Indicator (ADA consensus formula)
    gmi = float(3.31 + 0.02392 * mean_g)

    # Sampling interval dynamics
    gaps_min: List[float] = []
    if len(timestamps) > 1:
        # Sort chronologically if needed
        sorted_indices = np.argsort([t.timestamp() for t in timestamps])
        sorted_ts = [timestamps[i] for i in sorted_indices]
        for i in range(1, len(sorted_ts)):
            diff_sec = (sorted_ts[i] - sorted_ts[i - 1]).total_seconds()
            gaps_min.append(diff_sec / 60.0)

    gaps_arr = np.array(gaps_min) if gaps_min else np.array([15.0])
    mean_gap = float(np.mean(gaps_arr))
    median_gap = float(np.median(gaps_arr))
    std_gap = float(np.std(gaps_arr)) if len(gaps_arr) > 1 else 0.0
    p25_gap, p75_gap = [float(p) for p in np.percentile(gaps_arr, [25, 75])]
    iqr_gap = p75_gap - p25_gap
    nominal_15m_pct = float(np.mean((gaps_arr >= 13.0) & (gaps_arr <= 17.0)) * 100)
    large_gaps_count = int(np.sum(gaps_arr > 60.0))
    max_gap_hours = float(np.max(gaps_arr) / 60.0) if len(gaps_arr) > 0 else 0.0

    # Temporal bounds
    min_ts = min(timestamps)
    max_ts = max(timestamps)
    duration_days = float((max_ts - min_ts).total_seconds() / 86400.0)

    return {
        "patient_id": patient_id_pseudo,
        "total_records": total_records,
        "valid_records": valid_count,
        "missing_records": missing_count,
        "missing_pct": missing_pct,
        "monitoring_duration_days": round(duration_days, 2),
        "start_time": min_ts.isoformat(),
        "end_time": max_ts.isoformat(),
        "glucose_stats": {
            "mean": round(mean_g, 2),
            "median": round(median_g, 2),
            "std": round(std_g, 2),
            "variance": round(var_g, 2),
            "min": round(min_g, 2),
            "max": round(max_g, 2),
            "p5": round(p5, 2),
            "p25": round(p25, 2),
            "p50": round(p50, 2),
            "p75": round(p75, 2),
            "p90": round(p90, 2),
            "p95": round(p95, 2),
            "iqr": round(iqr_g, 2),
            "cv_percent": round(cv_g, 2),
        },
        "glycemic_targets": {
            "time_in_range_70_180": round(tir, 2),
            "tbr_total_under_70": round(tbr_total, 2),
            "tbr_level1_54_69": round(tbr_l1, 2),
            "tbr_level2_under_54": round(tbr_l2, 2),
            "tar_total_over_180": round(tar_total, 2),
            "tar_level1_181_250": round(tar_l1, 2),
            "tar_level2_over_250": round(tar_l2, 2),
            "gmi_percent": round(gmi, 2),
        },
        "sampling_stats": {
            "mean_gap_min": round(mean_gap, 2),
            "median_gap_min": round(median_gap, 2),
            "std_gap_min": round(std_gap, 2),
            "iqr_gap_min": round(iqr_gap, 2),
            "nominal_15m_pct": round(nominal_15m_pct, 2),
            "large_gaps_gt_60m": large_gaps_count,
            "max_gap_hours": round(max_gap_hours, 2),
        },
        "events": events,
    }


def profile_cgm_cohort(cohort_dir: Path, cohort_prefix: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], np.ndarray]:
    """Profile an entire CGM cohort (all patient files)."""
    files = sorted([f for f in cohort_dir.iterdir() if f.suffix.lower() in [".xlsx", ".xls"] and not f.name.startswith("~$")])
    patient_profiles: List[Dict[str, Any]] = []
    all_glucose_vals: List[float] = []

    logger.info(f"Profiling {cohort_prefix}: found {len(files)} files in {cohort_dir.name}")
    for idx, f in enumerate(files):
        pseudo_id = f"{cohort_prefix}_P{idx+1:02d}"
        timestamps, glucose, events = read_cgm_file(f)
        prof = compute_patient_cgm_profile(pseudo_id, timestamps, glucose, events)
        patient_profiles.append(prof)
        for g in glucose:
            if g is not None and not np.isnan(g):
                all_glucose_vals.append(g)

    all_g_arr = np.array(all_glucose_vals, dtype=float)
    total_records = sum(p["total_records"] for p in patient_profiles)
    valid_records = len(all_g_arr)
    missing_records = total_records - valid_records
    missing_pct = round((missing_records / total_records * 100), 2) if total_records > 0 else 0.0

    cohort_summary = {
        "cohort_name": cohort_prefix,
        "participant_files_count": len(files),
        "total_cgm_observations": total_records,
        "valid_cgm_observations": valid_records,
        "missing_cgm_observations": missing_records,
        "missingness_percent": missing_pct,
        "total_monitoring_days": round(sum(p["monitoring_duration_days"] for p in patient_profiles), 2),
        "mean_duration_days_per_patient": round(float(np.mean([p["monitoring_duration_days"] for p in patient_profiles])), 2),
        "glucose_distribution_mg_dl": {
            "mean": round(float(np.mean(all_g_arr)), 2),
            "median": round(float(np.median(all_g_arr)), 2),
            "std": round(float(np.std(all_g_arr, ddof=1)), 2),
            "min": round(float(np.min(all_g_arr)), 2),
            "max": round(float(np.max(all_g_arr)), 2),
            "p5": round(float(np.percentile(all_g_arr, 5)), 2),
            "p25": round(float(np.percentile(all_g_arr, 25)), 2),
            "p50": round(float(np.percentile(all_g_arr, 50)), 2),
            "p75": round(float(np.percentile(all_g_arr, 75)), 2),
            "p90": round(float(np.percentile(all_g_arr, 90)), 2),
            "p95": round(float(np.percentile(all_g_arr, 95)), 2),
            "iqr": round(float(np.percentile(all_g_arr, 75) - np.percentile(all_g_arr, 25)), 2),
            "cv_percent": round(float((np.std(all_g_arr) / np.mean(all_g_arr)) * 100), 2),
        },
        "cohort_glycemic_targets": {
            "time_in_range_70_180_pct": round(float(np.mean((all_g_arr >= 70.0) & (all_g_arr <= 180.0)) * 100), 2),
            "tbr_total_under_70_pct": round(float(np.mean(all_g_arr < 70.0) * 100), 2),
            "tbr_level2_under_54_pct": round(float(np.mean(all_g_arr < 54.0) * 100), 2),
            "tar_total_over_180_pct": round(float(np.mean(all_g_arr > 180.0) * 100), 2),
            "tar_level2_over_250_pct": round(float(np.mean(all_g_arr > 250.0) * 100), 2),
            "gmi_percent": round(float(3.31 + 0.02392 * np.mean(all_g_arr)), 2),
        },
    }

    return cohort_summary, patient_profiles, all_g_arr


def generate_cgm_visualizations(
    t1d_summary: Dict[str, Any],
    t2d_summary: Dict[str, Any],
    t1d_glucose: np.ndarray,
    t2d_glucose: np.ndarray,
    t1d_profiles: List[Dict[str, Any]],
    t2d_profiles: List[Dict[str, Any]],
    output_dir: Path,
):
    """Generate publication-quality statistical and temporal CGM plots."""
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "track_a").mkdir(parents=True, exist_ok=True)
    (output_dir / "distributions").mkdir(parents=True, exist_ok=True)
    (output_dir / "temporal").mkdir(parents=True, exist_ok=True)
    (output_dir / "comparisons").mkdir(parents=True, exist_ok=True)

    # Plot 1: Glucose Distribution Comparison (T1D vs T2D Histograms & KDE)
    plt.figure(figsize=(10, 6))
    plt.hist(t1d_glucose, bins=50, density=True, alpha=0.6, color="#e74c3c", label=f"Shanghai T1DM (N={len(t1d_glucose):,}, Mean={t1d_summary['glucose_distribution_mg_dl']['mean']} mg/dL)")
    plt.hist(t2d_glucose, bins=50, density=True, alpha=0.6, color="#3498db", label=f"Shanghai T2DM (N={len(t2d_glucose):,}, Mean={t2d_summary['glucose_distribution_mg_dl']['mean']} mg/dL)")
    plt.axvline(70, color="gray", linestyle="--", linewidth=1.2, label="Hypoglycemia Threshold (70 mg/dL)")
    plt.axvline(180, color="orange", linestyle="--", linewidth=1.2, label="Hyperglycemia Threshold (180 mg/dL)")
    plt.axvline(250, color="red", linestyle=":", linewidth=1.2, label="Severe Hyperglycemia (250 mg/dL)")
    plt.title("Interstitial Glucose Distribution: Shanghai T1DM vs Shanghai T2DM", fontsize=13, fontweight="bold")
    plt.xlabel("Continuous Interstitial Glucose (mg/dL)", fontsize=11)
    plt.ylabel("Probability Density", fontsize=11)
    plt.legend(loc="upper right", frameon=True, fontsize=9)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "distributions" / "glucose_distribution_histogram.png", dpi=200)
    plt.close()

    # Plot 2: Per-Patient Glucose Box Plots (Sample of 15 T1D and 15 T2D)
    fig, ax = plt.subplots(figsize=(14, 6))
    sample_t1 = [p for p in t1d_profiles[:15]]
    sample_t2 = [p for p in t2d_profiles[:15]]
    labels = [p["patient_id"] for p in sample_t1] + [p["patient_id"] for p in sample_t2]

    bxp_stats = []
    for idx, p in enumerate(sample_t1 + sample_t2):
        s = p["glucose_stats"]
        bxp_stats.append({
            "label": p["patient_id"],
            "mean": s["mean"],
            "med": s["median"],
            "q1": s["p25"],
            "q3": s["p75"],
            "whislo": s["min"],
            "whishi": s["max"],
            "fliers": [],
        })
    ax.bxp(bxp_stats, showmeans=True)
    ax.axhline(70, color="gray", linestyle="--", alpha=0.7)
    ax.axhline(180, color="orange", linestyle="--", alpha=0.7)
    ax.set_title("Glycemic Distribution Across Individual Patients (Pseudonymous Sample)", fontsize=13, fontweight="bold")
    ax.set_ylabel("Glucose (mg/dL)", fontsize=11)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "track_a" / "patient_glucose_boxplots.png", dpi=200)
    plt.close()

    # Plot 3: Time-in-Range (TIR) Stacked Bar Comparison
    plt.figure(figsize=(8, 5))
    cohorts = ["Shanghai T1DM", "Shanghai T2DM"]
    t1_t = t1d_summary["cohort_glycemic_targets"]
    t2_t = t2d_summary["cohort_glycemic_targets"]

    tbr_vals = [t1_t["tbr_total_under_70_pct"], t2_t["tbr_total_under_70_pct"]]
    tir_vals = [t1_t["time_in_range_70_180_pct"], t2_t["time_in_range_70_180_pct"]]
    tar_vals = [t1_t["tar_total_over_180_pct"], t2_t["tar_total_over_180_pct"]]

    x = np.arange(len(cohorts))
    width = 0.45
    plt.bar(x, tbr_vals, width, label="Time Below Range (<70 mg/dL)", color="#e74c3c")
    plt.bar(x, tir_vals, width, bottom=tbr_vals, label="Time in Range (70-180 mg/dL)", color="#2ecc71")
    plt.bar(x, tar_vals, width, bottom=np.array(tbr_vals) + np.array(tir_vals), label="Time Above Range (>180 mg/dL)", color="#f39c12")

    for i in range(len(cohorts)):
        plt.text(i, tbr_vals[i] / 2, f"{tbr_vals[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold")
        plt.text(i, tbr_vals[i] + tir_vals[i] / 2, f"{tir_vals[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold")
        plt.text(i, tbr_vals[i] + tir_vals[i] + tar_vals[i] / 2, f"{tar_vals[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold")

    plt.xticks(x, cohorts, fontsize=11, fontweight="bold")
    plt.ylabel("Percentage of Continuous Telemetry (%)", fontsize=11)
    plt.title("Glycemic Control Targets (TIR / TBR / TAR Consensus)", fontsize=13, fontweight="bold")
    plt.legend(loc="upper right", frameon=True)
    plt.ylim(0, 100)
    plt.tight_layout()
    plt.savefig(output_dir / "comparisons" / "time_in_range_comparison.png", dpi=200)
    plt.close()

    # Plot 4: Sampling Interval Distribution
    all_gaps_t1 = [p["sampling_stats"]["mean_gap_min"] for p in t1d_profiles]
    all_gaps_t2 = [p["sampling_stats"]["mean_gap_min"] for p in t2d_profiles]
    plt.figure(figsize=(8, 5))
    plt.hist(all_gaps_t1, bins=15, alpha=0.6, color="#e74c3c", label="Shanghai T1DM Mean Gaps")
    plt.hist(all_gaps_t2, bins=15, alpha=0.6, color="#3498db", label="Shanghai T2DM Mean Gaps")
    plt.axvline(15, color="black", linestyle="--", linewidth=1.5, label="Nominal 15-Minute Grid")
    plt.title("Distribution of Mean Observation Gaps Across Participants", fontsize=13, fontweight="bold")
    plt.xlabel("Mean Inter-Measurement Gap (Minutes)", fontsize=11)
    plt.ylabel("Patient Count", fontsize=11)
    plt.legend(loc="upper right", frameon=True)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "temporal" / "sampling_interval_distribution.png", dpi=200)
    plt.close()

    logger.info(f"Generated 4 CGM publication-quality visualization figures in {output_dir}")


def run_cgm_profiling() -> Dict[str, Any]:
    """Execute complete Track A CGM statistical profiling."""
    base_dir = Path("data/raw/track_a/shanghai/extracted")
    sub_folder = list(base_dir.iterdir())[0]

    t1_dir = sub_folder / "Shanghai_T1DM"
    t2_dir = sub_folder / "Shanghai_T2DM"

    t1_summary, t1_profiles, t1_glucose = profile_cgm_cohort(t1_dir, "ShanghaiT1DM")
    t2_summary, t2_profiles, t2_glucose = profile_cgm_cohort(t2_dir, "ShanghaiT2DM")

    out_dir = Path("artifacts/profiling")
    generate_cgm_visualizations(t1_summary, t2_summary, t1_glucose, t2_glucose, t1_profiles, t2_profiles, out_dir)

    return {
        "track": "TRACK_A_CGM",
        "cohorts": {
            "shanghai_t1dm": {
                "summary": t1_summary,
                "patient_profiles": t1_profiles,
            },
            "shanghai_t2dm": {
                "summary": t2_summary,
                "patient_profiles": t2_profiles,
            },
        },
    }


if __name__ == "__main__":
    report = run_cgm_profiling()
    out_file = Path("artifacts/profiling/track_a/cgm_statistical_profile.json")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"CGM Profiling Complete. Results saved to {out_file}")
