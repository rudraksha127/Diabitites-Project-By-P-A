"""MIND-DM: Complete Deep Missingness Analysis Orchestrator.

Executes end-to-end missingness topology profiling, elapsed-time calculations,
co-missingness modeling, mechanism hypothesis testing, and publication figure generation.
Prompt 11/54 — Deep Missingness Analysis & Representation Engine.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import yaml

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from mind_dm.data_engineering.missingness import (
    MissingnessMaskGenerator,
    ElapsedTimeCalculator,
    GapDetector,
    MissingnessTopologyAnalyzer,
    CoMissingnessAnalyzer,
    ObservationProcessAnalyzer,
    MissingnessMechanismAnalyzer,
    MissingnessRepresentationEngine,
    MissingnessVisualizer,
    MissingnessValidator,
)


def run_pipeline() -> Dict[str, Any]:
    print("[*] Initializing MIND-DM Deep Missingness Analysis Pipeline...")
    root = Path.cwd()
    data_dir = root / "data" / "canonical"
    out_dir = root / "data" / "missingness"
    fig_dir = root / "reports" / "figures" / "missingness"

    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    visualizer = MissingnessVisualizer(output_dir=fig_dir)
    results: Dict[str, Any] = {
        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
        "track_a": {},
        "track_b": {},
        "figures_generated": [],
    }

    # =========================================================================
    # 1. TRACK A: SHANGHAI T1DM & T2DM CGM TELEMETRY
    # =========================================================================
    print("[*] Analyzing Track A Continuous Glucose Monitoring Telemetry...")
    t1d_path = data_dir / "track_a" / "shanghai_t1dm" / "telemetry.parquet"
    t2d_path = data_dir / "track_a" / "shanghai_t2dm" / "telemetry.parquet"

    df_t1d = pd.read_parquet(t1d_path)
    df_t2d = pd.read_parquet(t2d_path)

    # Shanghai T1D Gap and Elapsed Time Analysis
    m_t1d, s_t1d = MissingnessMaskGenerator.generate_cgm_mask(df_t1d["glucose_canonical_value"])
    delta_t1d, _ = ElapsedTimeCalculator.calculate_cgm_elapsed_time(
        df_t1d["event_time"], mask=m_t1d, time_unit="minutes"
    )
    gaps_t1d = GapDetector.detect_cgm_gaps(df_t1d["event_time"], expected_interval_minutes=15.0)
    gap_summary_t1d = GapDetector.summarize_gaps(gaps_t1d, total_observation_hours=len(df_t1d) * 0.25)
    topo_t1d = MissingnessTopologyAnalyzer.classify_topology(m_t1d)

    # Shanghai T2D Gap and Elapsed Time Analysis
    m_t2d, s_t2d = MissingnessMaskGenerator.generate_cgm_mask(df_t2d["glucose_canonical_value"])
    delta_t2d, _ = ElapsedTimeCalculator.calculate_cgm_elapsed_time(
        df_t2d["event_time"], mask=m_t2d, time_unit="minutes"
    )
    gaps_t2d = GapDetector.detect_cgm_gaps(df_t2d["event_time"], expected_interval_minutes=15.0)
    gap_summary_t2d = GapDetector.summarize_gaps(gaps_t2d, total_observation_hours=len(df_t2d) * 0.25)
    topo_t2d = MissingnessTopologyAnalyzer.classify_topology(m_t2d)

    # Mechanism analysis for T1D (dependence on prior glucose)
    mech_t1d = MissingnessMechanismAnalyzer.test_cgm_missingness_dependence_on_prior_state(
        timestamps=df_t1d["event_time"], glucose_values=df_t1d["glucose_canonical_value"]
    )

    # Post-excursion monitoring intensity
    obs_proc_t1d = ObservationProcessAnalyzer.analyze_post_event_monitoring_intensity(
        timestamps=df_t1d["event_time"], glucose_values=df_t1d["glucose_canonical_value"]
    )

    results["track_a"]["shanghai_t1dm"] = {
        "total_records": len(df_t1d),
        "unique_patients": int(df_t1d["patient_key"].nunique()),
        "topology": topo_t1d,
        "gap_summary": gap_summary_t1d,
        "mechanism_test": mech_t1d,
        "observation_process": obs_proc_t1d,
    }

    results["track_a"]["shanghai_t2dm"] = {
        "total_records": len(df_t2d),
        "unique_patients": int(df_t2d["patient_key"].nunique()),
        "topology": topo_t2d,
        "gap_summary": gap_summary_t2d,
    }

    # =========================================================================
    # 2. TRACK B: UCI 130 HOSPITAL ENCOUNTERS
    # =========================================================================
    print("[*] Analyzing Track B Inpatient Encounters...")
    enc_path = data_dir / "track_b" / "uci_130" / "encounters.parquet"
    df_enc = pd.read_parquet(enc_path)

    track_b_vars = ["max_glu_serum", "a1c_result", "weight", "race", "payer_code", "medical_specialty"]
    masks_b = MissingnessMaskGenerator.generate_multivariate_masks(
        df=df_enc, variable_cols=track_b_vars
    )

    binary_masks_b = {k: v["mask"] for k, v in masks_b.items()}
    phi_b, jaccard_b = CoMissingnessAnalyzer.compute_comissingness_matrix(binary_masks_b)

    # Testing intensity across care settings
    testing_proc_b = ObservationProcessAnalyzer.analyze_inpatient_testing_intensity(df_enc)

    # Chi-Square test of A1C testing vs Admission Type
    chi2_adm = MissingnessMechanismAnalyzer.test_categorical_missingness_association(
        df=df_enc, covariate_col="admission_type_id", missing_target_col="a1c_result"
    )

    # Variable missingness rates for Track B
    missing_rates_b = {k: float(1.0 - np.mean(v["mask"])) for k, v in masks_b.items()}

    results["track_b"]["uci_130"] = {
        "total_encounters": len(df_enc),
        "unique_patients": int(df_enc["patient_key"].nunique()),
        "missing_rates": missing_rates_b,
        "comissingness_phi": phi_b.to_dict(),
        "comissingness_jaccard": jaccard_b.to_dict(),
        "testing_process": testing_proc_b,
        "chi2_admission_urgency": chi2_adm,
    }

    # =========================================================================
    # 3. GENERATE PUBLICATION VISUALIZATIONS
    # =========================================================================
    print("[*] Generating Publication Visualizations...")

    # Fig 1: Variable Missingness Rates (Track B)
    f1 = visualizer.plot_variable_missingness_rates(missing_rates_b, "fig1_variable_missingness_rates.png")
    results["figures_generated"].append(str(f1.relative_to(root)))

    # Fig 2: Consecutive Missing Run Lengths (Track A T1D + T2D)
    combined_runs = topo_t1d["run_lengths"] + topo_t2d["run_lengths"]
    f2 = visualizer.plot_consecutive_run_distribution(combined_runs, "fig2_consecutive_missing_run_lengths.png")
    results["figures_generated"].append(str(f2.relative_to(root)))

    # Fig 3: Co-Missingness Heatmap (Track B)
    f3 = visualizer.plot_comissingness_heatmap(phi_b, "fig3_comissingness_correlation_heatmap.png")
    results["figures_generated"].append(str(f3.relative_to(root)))

    # Fig 4: Elapsed Time Distribution (Track A T1D)
    f4 = visualizer.plot_elapsed_time_distribution(delta_t1d, time_unit="minutes", filename="fig4_elapsed_time_distribution.png")
    results["figures_generated"].append(str(f4.relative_to(root)))

    # Fig 5: Patient-by-Time Observation Mask (First 15 patients, first 100 timesteps)
    sample_pats = df_t1d["patient_key"].unique()[:15]
    grid_matrix = []
    pat_labels = []
    for pat in sample_pats:
        sub_m = m_t1d[df_t1d["patient_key"] == pat][:96]  # 24 hours of 15-min points
        if len(sub_m) < 96:
            sub_m = np.pad(sub_m, (0, 96 - len(sub_m)), constant_values=0)
        grid_matrix.append(sub_m)
        pat_labels.append(str(pat))

    f5 = visualizer.plot_patient_observation_mask(np.array(grid_matrix), pat_labels, "fig5_patient_by_time_observation_mask.png")
    results["figures_generated"].append(str(f5.relative_to(root)))

    # Fig 6: Diurnal Missingness by Time of Day
    df_t1d["hour"] = pd.to_datetime(df_t1d["event_time"]).dt.hour
    hourly_counts = df_t1d.groupby("hour")["glucose_canonical_value"].apply(lambda s: s.isna().mean())
    f6 = visualizer.plot_time_of_day_missingness(hourly_counts, "fig6_missingness_by_time_of_day.png")
    results["figures_generated"].append(str(f6.relative_to(root)))

    # Save summary json
    summary_path = out_dir / "missingness_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"[+] Missingness Analysis Summary exported to: {summary_path}")
    print("[+] All Publication Visualizations successfully generated!")

    return results


if __name__ == "__main__":
    run_pipeline()
