"""MIND-DM: Dataset Profiling CLI Entrypoint.

Unified command-line interface for exploratory data analysis, statistical
profiling, and quality assessment across Track A (CGM) and Track B (Clinical)
datasets.

Usage:
    python -m scripts.profiling.profile_dataset --track track_a
    python -m scripts.profiling.profile_dataset --track track_b
    python -m scripts.profiling.profile_dataset --dataset shanghai_t1dm
    python -m scripts.profiling.profile_dataset --dataset uci_130
    python -m scripts.profiling.profile_dataset --track all --output-dir artifacts/profiling
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict

# Ensure UTF-8 output on Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

from scripts.profiling.analyze_measurement_quality import run_quality_assessment
from scripts.profiling.analyze_missingness import run_missingness_analysis
from scripts.profiling.analyze_sampling_intervals import run_sampling_analysis
from scripts.profiling.generate_profile_report import run_complete_profiling_pipeline
from scripts.profiling.profile_cgm import run_cgm_profiling
from scripts.profiling.profile_clinical import run_clinical_profiling

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.profile_dataset")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MIND-DM Dataset Profiling and Quality Assessment CLI"
    )
    parser.add_argument(
        "--track",
        type=str,
        choices=["track_a", "track_b", "all"],
        default=None,
        help="Specify analysis track: track_a (CGM), track_b (Clinical/Inpatient), or all.",
    )
    parser.add_argument(
        "--dataset",
        type=str,
        choices=["shanghai_t1dm", "shanghai_t2dm", "uci_130", "all"],
        default=None,
        help="Target dataset to profile.",
    )
    parser.add_argument(
        "--sub-analysis",
        type=str,
        choices=["missingness", "temporal", "quality", "none"],
        default=None,
        help="Run specific sub-analysis individually.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="artifacts/profiling",
        help="Directory to save profiling output JSONs and visual artifacts.",
    )

    args = parser.parse_args()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"Starting MIND-DM Dataset Profiling with track={args.track}, dataset={args.dataset}, sub-analysis={args.sub-analysis}")

    # Specific sub-analysis run
    if args.sub_analysis == "missingness":
        res = run_missingness_analysis()
        logger.info(f"Missingness analysis completed. Output saved to artifacts/profiling/missingness_summary.json")
        return
    elif args.sub_analysis == "temporal":
        res = run_sampling_analysis()
        logger.info(f"Sampling analysis completed. Output saved to artifacts/profiling/temporal_summary.json")
        return
    elif args.sub_analysis == "quality":
        res = run_quality_assessment()
        logger.info(f"Quality assessment completed. Output saved to artifacts/profiling/data_quality_summary.json")
        return

    # Dataset or track specific execution
    if args.dataset in ["shanghai_t1dm", "shanghai_t2dm"] or args.track == "track_a":
        logger.info("Executing Track A (CGM) Statistical Profiling...")
        cgm_res = run_cgm_profiling()
        logger.info(f"Track A profiling completed successfully. Cohorts: {list(cgm_res.get('cohorts', {}).keys())}")
        return

    if args.dataset == "uci_130" or args.track == "track_b":
        logger.info("Executing Track B (Clinical/Inpatient) Statistical Profiling...")
        clin_res = run_clinical_profiling()
        logger.info(f"Track B profiling completed successfully.")
        return

    # Default / 'all' execution: Run complete end-to-end pipeline
    logger.info("Running complete cross-track dataset profiling suite...")
    master_summary = run_complete_profiling_pipeline()
    logger.info("Complete profiling pipeline finished successfully.")


if __name__ == "__main__":
    main()
