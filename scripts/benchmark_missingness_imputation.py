"""MIND-DM: Missingness Imputation Empirical Benchmarking Script (V2-P26).

Executes systematic comparison of:
1. Imputation Reconstruction Error (NRMSE, MAE) across MCAR, MAR, and Burst Dropout.
2. Downstream Clinical Decision Support Risk Metrics (AUROC, AUPRC, Brier Score, Retention Rate).

Outputs audited empirical findings to data/manifests/V2-P26_IMPUTATION_BENCHMARK_RESULTS.json.
"""

import json
from pathlib import Path
import sys
from typing import Dict, Any, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import numpy as np
import pandas as pd

from mind_dm.data_engineering.imputation.benchmark_engine import (
    ImputationBenchmarkEngine,
    MissingnessInjector,
    MissingnessMechanism,
    assert_no_universal_imputation_claim,
)


def generate_benchmark_datasets() -> Dict[str, Any]:
    """Generates synthetic clinical cohorts representing Track B (EHR) and Track A (CGM)."""
    rng = np.random.RandomState(42)

    # 1. Track B: Outpatient / Inpatient EHR cohort (1,000 encounters)
    n_ehr = 1000
    age = rng.normal(62, 11, size=n_ehr).clip(25, 90)
    duration_dm = rng.exponential(8, size=n_ehr).clip(0.5, 40)
    bmi = rng.normal(28.5, 4.5, size=n_ehr).clip(17, 50)
    systolic_bp = rng.normal(136, 18, size=n_ehr).clip(90, 210)
    egfr = rng.normal(78, 22, size=n_ehr).clip(15, 130)
    creatinine = rng.normal(1.1, 0.4, size=n_ehr).clip(0.4, 6.0)
    hba1c = rng.normal(8.2, 1.6, size=n_ehr).clip(5.2, 14.5)
    random_glucose = rng.normal(164, 45, size=n_ehr).clip(70, 380)

    # Inherent correlated ground truth
    df_ehr_clean = pd.DataFrame({
        "age": age,
        "duration_dm": duration_dm,
        "bmi": bmi,
        "systolic_bp": systolic_bp,
        "egfr": egfr,
        "creatinine": creatinine,
        "hba1c": hba1c,
        "random_glucose": random_glucose,
    })

    # Ground truth binary event: 30-day readmission / glycemic deterioration (~14% prevalence)
    linear_risk = (
        0.03 * (age - 60)
        + 0.05 * (duration_dm - 8)
        + 0.35 * (hba1c - 8.0)
        + 0.02 * (random_glucose - 150)
        - 0.025 * (egfr - 75)
        + rng.normal(0, 0.6, size=n_ehr)
    )
    prob_event = 1.0 / (1.0 + np.exp(-linear_risk + 1.8))
    y_ehr = (rng.uniform(0, 1, size=n_ehr) < prob_event).astype(int)

    # Inject natural clinical missingness into EHR (e.g. HbA1c is not tested every visit: MAR conditioned on age/glucose)
    df_ehr_sparse, _ = MissingnessInjector.inject_mar(
        df_ehr_clean,
        target_cols=["hba1c", "creatinine", "egfr"],
        condition_col="age",
        missing_rate_high=0.30,
        missing_rate_low=0.10,
        seed=42,
    )
    # Also add some random missingness (MCAR) for BMI & BP
    df_ehr_sparse, _ = MissingnessInjector.inject_mcar(
        df_ehr_sparse,
        target_cols=["bmi", "systolic_bp"],
        missing_rate=0.15,
        seed=42,
    )

    # Split: 700 Train, 300 Validation
    X_ehr_train = df_ehr_sparse.iloc[:700].reset_index(drop=True)
    y_ehr_train = y_ehr[:700]
    X_ehr_val = df_ehr_sparse.iloc[700:].reset_index(drop=True)
    y_ehr_val = y_ehr[700:]

    # 2. Track A: CGM Telemetry (5-min intervals, 2,000 steps ~ 7 days)
    n_cgm = 2000
    t = np.linspace(0, 14 * np.pi, n_cgm)
    diurnal = 135 + 25 * np.sin(t) + 15 * np.cos(2 * t)
    noise = rng.normal(0, 8, size=n_cgm)
    cgm_clean = (diurnal + noise).clip(40, 400)
    df_cgm_clean = pd.DataFrame({"cgm_glucose": cgm_clean})

    return {
        "df_ehr_clean": df_ehr_clean,
        "X_ehr_train": X_ehr_train,
        "y_ehr_train": y_ehr_train,
        "X_ehr_val": X_ehr_val,
        "y_ehr_val": y_ehr_val,
        "df_cgm_clean": df_cgm_clean,
    }


def run_all_benchmarks() -> Dict[str, Any]:
    print("MIND-DM: Running Missingness Imputation Benchmarks (V2-P26)...")
    data = generate_benchmark_datasets()

    # 1. Reconstruction Benchmark on Clean Multivariable EHR
    print("--> 1. Evaluating Reconstruction Error across MCAR, MAR, Burst Dropout...")
    target_lab_cols = ["hba1c", "creatinine", "egfr", "random_glucose"]
    recon_metrics = ImputationBenchmarkEngine.run_reconstruction_benchmark(
        clean_df=data["df_ehr_clean"],
        target_cols=target_lab_cols,
        condition_col="age",
        missing_rate=0.25,
        seed=42,
    )
    recon_dict_list = [m.to_dict() for m in recon_metrics]

    # 2. CGM Burst Dropout Reconstruction Benchmark
    print("--> 2. Evaluating Continuous CGM Burst Dropout Reconstruction...")
    cgm_recon_metrics = ImputationBenchmarkEngine.run_reconstruction_benchmark(
        clean_df=data["df_cgm_clean"],
        target_cols=["cgm_glucose"],
        condition_col=None,
        missing_rate=0.20,
        seed=42,
    )
    cgm_recon_dict_list = [m.to_dict() for m in cgm_recon_metrics]

    # 3. Downstream Risk Discrimination on Inpatient/Outpatient EHR
    print("--> 3. Evaluating Downstream Clinical Risk Discrimination (AUROC, AUPRC, Brier)...")
    downstream_metrics = ImputationBenchmarkEngine.run_downstream_ehr_benchmark(
        X_train=data["X_ehr_train"],
        y_train=data["y_ehr_train"],
        X_val=data["X_ehr_val"],
        y_val=data["y_ehr_val"],
        task_id="TASK_B1_READMISSION_OR_DETERIORATION",
    )
    downstream_dict_list = [m.to_dict() for m in downstream_metrics]

    # 4. Multi-modal Architectural Strategy Assignment
    strategy_matrix = assert_no_universal_imputation_claim()

    benchmark_manifest = {
        "benchmark_id": "V2-P26_IMPUTATION_BENCHMARKS",
        "timestamp_iso": "2026-11-07T17:10:00+05:30",
        "regulatory_disclaimer": "Non-Device CDS under US FDA 520(o) and CDSCO Medical Device Rules 2017. All outputs assert is_diagnostic: false.",
        "invariants_enforced": [
            "Strict separation of reconstruction error from downstream clinical risk",
            "Imputers fitted exclusively on training partition (partition isolation)",
            "Observed raw values non-destructively preserved with boolean masks",
            "No universal imputation claim formally codified",
        ],
        "reconstruction_benchmarks_ehr": recon_dict_list,
        "reconstruction_benchmarks_cgm": cgm_recon_dict_list,
        "downstream_risk_benchmarks_ehr": downstream_dict_list,
        "codified_imputation_strategy_matrix": strategy_matrix,
    }

    output_path = Path("data/manifests/V2-P26_IMPUTATION_BENCHMARK_RESULTS.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_manifest, f, indent=2)

    print(f"--> Benchmark completed successfully. Saved results to {output_path}")
    return benchmark_manifest


if __name__ == "__main__":
    results = run_all_benchmarks()
    print("\n--- Summary of Downstream Risk Benchmarks ---")
    for m in results["downstream_risk_benchmarks_ehr"]:
        print(f"Strategy: {m['strategy']:<30} | Model: {m['model_type']:<18} | AUROC: {m['auroc']} | AUPRC: {m['auprc']} | Brier: {m['brier_score']} | Retention: {m['sample_retention_rate']}")
