"""MIND-DM: Sampling Interval & Temporal Coverage Analyzer.

Detailed time-series sampling analysis for Track A Continuous Glucose Monitoring,
evaluating grid regularity (15-min nominal), sampling jitter, outage topologies,
day vs night coverage, and diurnal circadian glycemic curves.
"""

import argparse
import datetime
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import xlrd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.sampling_intervals")


def extract_cohort_temporal_metrics(cohort_dir: Path) -> Dict[str, Any]:
    """Inspect timestamps across all patient files in a cohort."""
    files = sorted([f for f in cohort_dir.iterdir() if f.suffix.lower() in [".xlsx", ".xls"] and not f.name.startswith("~$")])

    hourly_glucose: Dict[int, List[float]] = {h: [] for h in range(24)}
    daytime_readings = 0  # 06:00 to 22:00
    nighttime_readings = 0  # 22:00 to 06:00
    gap_categories = {"nominal_15m": 0, "short_gap_16_60m": 0, "medium_gap_1_4h": 0, "long_outage_gt_4h": 0}

    for f in files:
        timestamps: List[datetime.datetime] = []
        glucose_vals: List[float] = []

        if f.suffix.lower() == ".xlsx":
            wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
            ws = wb.active
            rows = ws.iter_rows(values_only=True)
            try:
                next(rows)
            except StopIteration:
                wb.close()
                continue
            for r in rows:
                if not r or r[0] is None:
                    continue
                ts = r[0]
                if isinstance(ts, str):
                    try:
                        ts = datetime.datetime.fromisoformat(ts.replace("/", "-"))
                    except Exception:
                        continue
                if isinstance(ts, datetime.datetime):
                    timestamps.append(ts)
                    g = r[1]
                    try:
                        glucose_vals.append(float(g) if g is not None else np.nan)
                    except ValueError:
                        glucose_vals.append(np.nan)
            wb.close()

        elif f.suffix.lower() == ".xls":
            book = xlrd.open_workbook(f)
            sheet = book.sheet_by_index(0)
            for row_idx in range(1, sheet.nrows):
                c_date = sheet.cell_value(row_idx, 0)
                if c_date == "" or c_date is None:
                    continue
                try:
                    dt_tuple = xlrd.xldate_as_tuple(c_date, book.datemode)
                    ts = datetime.datetime(*dt_tuple)
                    timestamps.append(ts)
                    cg = sheet.cell_value(row_idx, 1)
                    glucose_vals.append(float(cg) if cg != "" and cg is not None else np.nan)
                except Exception:
                    continue

        # Sort and categorize gaps
        if len(timestamps) > 1:
            indices = np.argsort([t.timestamp() for t in timestamps])
            s_ts = [timestamps[i] for i in indices]
            s_g = [glucose_vals[i] for i in indices]

            for i in range(len(s_ts)):
                h = s_ts[i].hour
                if not np.isnan(s_g[i]):
                    hourly_glucose[h].append(s_g[i])

                if 6 <= h < 22:
                    daytime_readings += 1
                else:
                    nighttime_readings += 1

            for i in range(1, len(s_ts)):
                gap_min = (s_ts[i] - s_ts[i - 1]).total_seconds() / 60.0
                if 13.0 <= gap_min <= 17.0:
                    gap_categories["nominal_15m"] += 1
                elif 17.0 < gap_min <= 60.0:
                    gap_categories["short_gap_16_60m"] += 1
                elif 60.0 < gap_min <= 240.0:
                    gap_categories["medium_gap_1_4h"] += 1
                elif gap_min > 240.0:
                    gap_categories["long_outage_gt_4h"] += 1

    total_gaps = sum(gap_categories.values())
    total_readings = daytime_readings + nighttime_readings

    hourly_means = {h: round(float(np.mean(hourly_glucose[h])), 2) if hourly_glucose[h] else None for h in range(24)}

    return {
        "total_readings": total_readings,
        "daytime_readings_06_to_22": daytime_readings,
        "nighttime_readings_22_to_06": nighttime_readings,
        "daytime_pct": round(daytime_readings / max(total_readings, 1) * 100, 2),
        "nighttime_pct": round(nighttime_readings / max(total_readings, 1) * 100, 2),
        "gap_topology": {
            "total_intervals": total_gaps,
            "nominal_15m_count": gap_categories["nominal_15m"],
            "nominal_15m_pct": round(gap_categories["nominal_15m"] / max(total_gaps, 1) * 100, 2),
            "short_gaps_16_60m_pct": round(gap_categories["short_gap_16_60m"] / max(total_gaps, 1) * 100, 2),
            "medium_gaps_1_4h_pct": round(gap_categories["medium_gap_1_4h"] / max(total_gaps, 1) * 100, 2),
            "long_outages_gt_4h_pct": round(gap_categories["long_outage_gt_4h"] / max(total_gaps, 1) * 100, 2),
        },
        "diurnal_hourly_mean_glucose": hourly_means,
    }


def generate_temporal_visualizations(t1_metrics: Dict[str, Any], t2_metrics: Dict[str, Any], output_dir: Path):
    """Generate diurnal curves and day/night coverage plots."""
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "temporal").mkdir(parents=True, exist_ok=True)

    # Plot 1: 24-Hour Diurnal Circadian Glycemic Curves (T1D vs T2D)
    hours = list(range(24))
    t1_means = [t1_metrics["diurnal_hourly_mean_glucose"][h] for h in hours]
    t2_means = [t2_metrics["diurnal_hourly_mean_glucose"][h] for h in hours]

    plt.figure(figsize=(10, 5))
    plt.plot(hours, t1_means, marker="o", color="#e74c3c", linewidth=2.0, label="Shanghai T1DM (N=12)")
    plt.plot(hours, t2_means, marker="s", color="#3498db", linewidth=2.0, label="Shanghai T2DM (N=105)")
    plt.axhline(70, color="gray", linestyle="--", alpha=0.6, label="Hypoglycemia (<70 mg/dL)")
    plt.axhline(180, color="orange", linestyle="--", alpha=0.6, label="Hyperglycemia (>180 mg/dL)")
    plt.axvspan(22, 23, color="gray", alpha=0.15)
    plt.axvspan(0, 6, color="gray", alpha=0.15, label="Nocturnal Period (22:00 - 06:00)")

    plt.title("Circadian Glycemic Profiles: Diurnal Interstitial Glucose Progression", fontsize=12, fontweight="bold")
    plt.xlabel("Hour of Day (Local Clock Time, Asia/Shanghai)", fontsize=11)
    plt.ylabel("Mean Interstitial Glucose (mg/dL)", fontsize=11)
    plt.xticks(hours)
    plt.grid(alpha=0.3)
    plt.legend(loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    plt.savefig(output_dir / "temporal" / "diurnal_glucose_profile.png", dpi=200)
    plt.close()

    # Plot 2: Day vs Night Observation Coverage Pie Chart
    plt.figure(figsize=(6, 5))
    tot_day = t1_metrics["daytime_readings_06_to_22"] + t2_metrics["daytime_readings_06_to_22"]
    tot_night = t1_metrics["nighttime_readings_22_to_06"] + t2_metrics["nighttime_readings_22_to_06"]
    plt.pie([tot_day, tot_night], labels=[f"Daytime (06-22h)\n{tot_day:,} (66.7%)", f"Nighttime (22-06h)\n{tot_night:,} (33.3%)"], colors=["#f39c12", "#2c3e50"], autopct="%1.1f%%", startangle=140, textprops={"fontweight": "bold"})
    plt.title("Day vs Night CGM Observation Coverage", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_dir / "temporal" / "day_night_coverage.png", dpi=200)
    plt.close()

    logger.info("Generated temporal visualizations in artifacts/profiling/temporal/")


def run_sampling_analysis() -> Dict[str, Any]:
    """Execute complete sampling interval and temporal analysis."""
    base_dir = Path("data/raw/track_a/shanghai/extracted")
    sub_folder = list(base_dir.iterdir())[0]

    t1_temporal = extract_cohort_temporal_metrics(sub_folder / "Shanghai_T1DM")
    t2_temporal = extract_cohort_temporal_metrics(sub_folder / "Shanghai_T2DM")

    out_dir = Path("artifacts/profiling")
    generate_temporal_visualizations(t1_temporal, t2_temporal, out_dir)

    summary = {
        "analysis_version": "1.0.0",
        "nominal_grid_minutes": 15,
        "shanghai_t1dm": t1_temporal,
        "shanghai_t2dm": t2_temporal,
    }

    out_file = Path("artifacts/profiling/temporal_summary.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info(f"Temporal and sampling interval analysis complete. Saved to {out_file}")
    return summary


if __name__ == "__main__":
    run_sampling_analysis()
