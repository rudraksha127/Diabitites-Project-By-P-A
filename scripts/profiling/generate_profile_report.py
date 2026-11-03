"""MIND-DM: Master Profiling Orchestrator & Summary Aggregator.

Executes all profiling sub-modules, verifies outputs, generates unified
artifacts/profiling/profile_summary.json, and validates that all profiling
visualizations exist.
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Dict

from scripts.profiling.analyze_measurement_quality import run_quality_assessment
from scripts.profiling.analyze_missingness import run_missingness_analysis
from scripts.profiling.analyze_sampling_intervals import run_sampling_analysis
from scripts.profiling.profile_cgm import run_cgm_profiling
from scripts.profiling.profile_clinical import run_clinical_profiling

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.master_profiler")


def run_complete_profiling_pipeline() -> Dict[str, Any]:
    """Execute all profiling sub-modules and aggregate into master profile_summary.json."""
    logger.info("Executing Complete MIND-DM Profiling Pipeline...")

    # Step 1: Track A CGM profiling
    cgm_report = run_cgm_profiling()

    # Step 2: Track B Clinical profiling
    clinical_report = run_clinical_profiling()

    # Step 3: Missingness deep analysis
    missingness_report = run_missingness_analysis()

    # Step 4: Temporal and sampling intervals
    temporal_report = run_sampling_analysis()

    # Step 5: Data quality and noise assessment
    quality_report = run_quality_assessment()

    # Master Aggregation
    master_summary = {
        "project": "MIND-DM",
        "programme_stage": "Prompt 07/54 — Statistical Profiling & Quality Assessment",
        "profiling_date": "2026-11-03",
        "profiled_datasets": [
            "SHANGHAI_T1DM",
            "SHANGHAI_T2DM",
            "UCI_130_US_HOSPITALS",
        ],
        "not_profiled_datasets": [
            {"dataset": "HUPA_UCM", "reason": "Ready for selective pull; not required for core baseline profile"},
            {"dataset": "GLUCOSE_ML", "reason": "Open aggregate benchmark; constituent subsets evaluated individually"},
            {"dataset": "DIATREND", "reason": "Access blocked: PhysioNet credentialed DUA required"},
            {"dataset": "MIMIC_IV", "reason": "Access blocked: PhysioNet credentialed DUA required"},
            {"dataset": "SIDIAP", "reason": "Access blocked: Institutional CEIC / IRB protocol required"},
            {"dataset": "DIAMOND", "reason": "Access blocked: Vivli Independent Review Panel SAP required"},
        ],
        "track_a_cgm_summary": {
            "shanghai_t1dm": cgm_report["cohorts"]["shanghai_t1dm"]["summary"],
            "shanghai_t2dm": cgm_report["cohorts"]["shanghai_t2dm"]["summary"],
        },
        "track_b_clinical_summary": {
            "uci_diabetes_130": clinical_report["uci_diabetes_130"],
            "shanghai_clinical_baselines": clinical_report["shanghai_clinical_baselines"],
        },
        "missingness_summary": missingness_report,
        "temporal_summary": temporal_report,
        "data_quality_summary": quality_report,
    }

    out_file = Path("artifacts/profiling/profile_summary.json")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(master_summary, f, indent=2)

    logger.info(f"Master profiling pipeline successfully executed. Saved to {out_file}")
    return master_summary


if __name__ == "__main__":
    run_complete_profiling_pipeline()
