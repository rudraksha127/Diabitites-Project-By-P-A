"""MIND-DM: Track B Clinical Statistical Profiling & Inpatient Analysis.

Performs read-only exploratory statistical profiling across Track B clinical datasets:
UCI Diabetes 130-US Hospitals (101,766 inpatient encounters) and Shanghai Clinical Summaries,
analyzing patient hierarchies, medication change matrices, glycemic biomarkers, length of stay,
and readmission outcomes.
"""

import argparse
import csv
import json
import logging
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.profile_clinical")


def profile_uci_diabetes_130(csv_path: Path) -> Dict[str, Any]:
    """Profile the UCI Diabetes 130-US Hospitals dataset."""
    logger.info(f"Profiling UCI Diabetes 130 from {csv_path}...")

    total_encounters = 0
    patient_counter: Counter = Counter()
    stay_durations: List[int] = []
    num_medications_list: List[int] = []
    num_lab_procedures_list: List[int] = []
    num_procedures_list: List[int] = []

    demographics = {
        "race": Counter(),
        "gender": Counter(),
        "age": Counter(),
        "weight_missing": 0,
    }

    glycemic_tests = {
        "a1c_result": Counter(),
        "max_glu_serum": Counter(),
    }

    outcomes = {
        "readmitted": Counter(),
    }

    med_changes = {
        "change_flag": Counter(),
        "diabetes_med_flag": Counter(),
        "individual_drugs": {},
    }

    med_columns = [
        "metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
        "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
        "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide",
        "examide", "citoglipton", "insulin", "glyburide-metformin", "glipizide-metformin",
        "glimepiride-pioglitazone", "metformin-rosiglitazone", "metformin-pioglitazone"
    ]
    for med in med_columns:
        med_changes["individual_drugs"][med] = Counter()

    missingness_counts: Dict[str, int] = {}

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_encounters += 1
            pid = row["patient_nbr"]
            patient_counter[pid] += 1

            stay = int(row["time_in_hospital"])
            stay_durations.append(stay)
            num_medications_list.append(int(row["num_medications"]))
            num_lab_procedures_list.append(int(row["num_lab_procedures"]))
            num_procedures_list.append(int(row["num_procedures"]))

            demographics["race"][row["race"]] += 1
            demographics["gender"][row["gender"]] += 1
            demographics["age"][row["age"]] += 1
            if row["weight"].strip() in ["?", ""]:
                demographics["weight_missing"] += 1

            glycemic_tests["a1c_result"][row["A1Cresult"]] += 1
            glycemic_tests["max_glu_serum"][row["max_glu_serum"]] += 1

            outcomes["readmitted"][row["readmitted"]] += 1

            med_changes["change_flag"][row["change"]] += 1
            med_changes["diabetes_med_flag"][row["diabetesMed"]] += 1

            for med in med_columns:
                med_changes["individual_drugs"][med][row[med]] += 1

            for k, v in row.items():
                if v.strip() in ["?", "", "None", "NULL"]:
                    missingness_counts[k] = missingness_counts.get(k, 0) + 1

    unique_patients = len(patient_counter)
    encounters_per_pt = list(patient_counter.values())

    # Calculate distributions
    stay_arr = np.array(stay_durations)
    med_arr = np.array(num_medications_list)
    lab_arr = np.array(num_lab_procedures_list)

    summary = {
        "dataset_id": "UCI_130_US_HOSPITALS",
        "total_encounters": total_encounters,
        "unique_patients": unique_patients,
        "encounters_per_patient": {
            "mean": round(float(np.mean(encounters_per_pt)), 2),
            "median": int(np.median(encounters_per_pt)),
            "max": int(np.max(encounters_per_pt)),
            "patients_with_1_admission": sum(1 for c in encounters_per_pt if c == 1),
            "patients_with_2_admissions": sum(1 for c in encounters_per_pt if c == 2),
            "patients_with_3plus_admissions": sum(1 for c in encounters_per_pt if c >= 3),
        },
        "time_in_hospital_days": {
            "mean": round(float(np.mean(stay_arr)), 2),
            "median": int(np.median(stay_arr)),
            "std": round(float(np.std(stay_arr)), 2),
            "p25": int(np.percentile(stay_arr, 25)),
            "p75": int(np.percentile(stay_arr, 75)),
            "min": int(np.min(stay_arr)),
            "max": int(np.max(stay_arr)),
        },
        "medications_count_per_encounter": {
            "mean": round(float(np.mean(med_arr)), 2),
            "median": int(np.median(med_arr)),
            "p25": int(np.percentile(med_arr, 25)),
            "p75": int(np.percentile(med_arr, 75)),
            "min": int(np.min(med_arr)),
            "max": int(np.max(med_arr)),
        },
        "lab_procedures_per_encounter": {
            "mean": round(float(np.mean(lab_arr)), 2),
            "median": int(np.median(lab_arr)),
            "min": int(np.min(lab_arr)),
            "max": int(np.max(lab_arr)),
        },
        "demographics": {
            "race_breakdown": dict(demographics["race"]),
            "gender_breakdown": dict(demographics["gender"]),
            "age_breakdown": dict(sorted(demographics["age"].items())),
            "weight_missingness_pct": round(demographics["weight_missing"] / total_encounters * 100, 2),
        },
        "glycemic_testing": {
            "a1c_result_breakdown": dict(glycemic_tests["a1c_result"]),
            "a1c_tested_pct": round((total_encounters - glycemic_tests["a1c_result"]["None"]) / total_encounters * 100, 2),
            "max_glu_serum_breakdown": dict(glycemic_tests["max_glu_serum"]),
        },
        "outcomes": {
            "readmitted_30d_breakdown": dict(outcomes["readmitted"]),
            "readmitted_lt_30d_pct": round(outcomes["readmitted"]["<30"] / total_encounters * 100, 2),
            "readmitted_gt_30d_pct": round(outcomes["readmitted"][">30"] / total_encounters * 100, 2),
            "no_readmission_pct": round(outcomes["readmitted"]["NO"] / total_encounters * 100, 2),
        },
        "medication_dynamics": {
            "regimen_changed_pct": round(med_changes["change_flag"]["Ch"] / total_encounters * 100, 2),
            "diabetes_med_prescribed_pct": round(med_changes["diabetes_med_flag"]["Yes"] / total_encounters * 100, 2),
            "individual_drugs_frequency": {k: dict(v) for k, v in med_changes["individual_drugs"].items()},
        },
        "missingness_summary": {k: round(v / total_encounters * 100, 2) for k, v in sorted(missingness_counts.items(), key=lambda x: x[1], reverse=True)[:15]},
    }

    return summary


def profile_shanghai_summary_table(xlsx_path: Path, cohort_name: str) -> Dict[str, Any]:
    """Profile Shanghai clinical baseline summary table."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    headers = [str(h).strip() for h in rows[0]]
    data_rows = rows[1:]

    col_idx = {h: i for i, h in enumerate(headers)}

    def extract_numeric(col_name: str) -> List[float]:
        if col_name not in col_idx:
            return []
        idx = col_idx[col_name]
        vals = []
        for r in data_rows:
            v = r[idx]
            if v is not None:
                try:
                    vals.append(float(v))
                except (ValueError, TypeError):
                    pass
        return vals

    age_vals = extract_numeric("Age (years)")
    bmi_vals = extract_numeric("BMI (kg/m2)")
    duration_vals = extract_numeric("Duration of Diabetes  (years)") or extract_numeric("Duration of diabetes (years)")
    hba1c_vals = extract_numeric("HbA1c (mmol/mol)")
    cpeptide_vals = extract_numeric("Fasting C-peptide (nmol/L)")
    insulin_vals = extract_numeric("Fasting Insulin (pmol/L)")
    egfr_vals = extract_numeric("Estimated Glomerular Filtration Rate  (ml/min/1.73m2) ")
    fpg_vals = extract_numeric("Fasting Plasma Glucose (mg/dl)")

    def summarize_metric(vals: List[float]) -> Dict[str, Any]:
        if not vals:
            return {"count": 0, "mean": None, "median": None, "min": None, "max": None}
        arr = np.array(vals)
        return {
            "count": len(arr),
            "mean": round(float(np.mean(arr)), 2),
            "median": round(float(np.median(arr)), 2),
            "std": round(float(np.std(arr)), 2),
            "min": round(float(np.min(arr)), 2),
            "max": round(float(np.max(arr)), 2),
            "p25": round(float(np.percentile(arr, 25)), 2),
            "p75": round(float(np.percentile(arr, 75)), 2),
        }

    return {
        "cohort": cohort_name,
        "patient_count": len(data_rows),
        "demographics": {
            "age_years": summarize_metric(age_vals),
            "bmi": summarize_metric(bmi_vals),
            "duration_years": summarize_metric(duration_vals),
        },
        "glycemic_biomarkers": {
            "fpg_mg_dl": summarize_metric(fpg_vals),
            "hba1c_mmol_mol": summarize_metric(hba1c_vals),
            "fasting_c_peptide_nmol_l": summarize_metric(cpeptide_vals),
            "fasting_insulin_pmol_l": summarize_metric(insulin_vals),
        },
        "renal_function": {
            "egfr_ml_min_1_73m2": summarize_metric(egfr_vals),
        },
    }


def generate_clinical_visualizations(uci_summary: Dict[str, Any], output_dir: Path):
    """Generate Track B publication-quality clinical figures."""
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "track_b").mkdir(parents=True, exist_ok=True)

    # Plot 1: 30-Day Hospital Readmission Outcome Distribution
    plt.figure(figsize=(7, 5))
    readmit = uci_summary["outcomes"]["readmitted_30d_breakdown"]
    cats = ["<30 (Acute Early)", ">30 (Late)", "NO (None)"]
    vals = [readmit.get("<30", 0), readmit.get(">30", 0), readmit.get("NO", 0)]
    colors = ["#e74c3c", "#f39c12", "#2ecc71"]
    total = sum(vals)

    bars = plt.bar(cats, vals, color=colors, width=0.55)
    for bar in bars:
        h = bar.get_height()
        pct = (h / total) * 100
        plt.text(bar.get_x() + bar.get_width() / 2, h + 1000, f"{h:,}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=10, fontweight="bold")

    plt.title("30-Day Hospital Readmission Outcome Distribution (UCI 130)", fontsize=12, fontweight="bold")
    plt.ylabel("Encounter Count", fontsize=11)
    plt.ylim(0, max(vals) * 1.18)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "track_b" / "readmission_outcome_distribution.png", dpi=200)
    plt.close()

    # Plot 2: Top Medication Usage & Change Dynamics
    plt.figure(figsize=(10, 6))
    drugs = ["insulin", "metformin", "glipizide", "glyburide", "pioglitazone", "rosiglitazone", "glimepiride"]
    ind_drugs = uci_summary["medication_dynamics"]["individual_drugs_frequency"]

    steady_counts = [ind_drugs[d].get("Steady", 0) for d in drugs]
    up_counts = [ind_drugs[d].get("Up", 0) for d in drugs]
    down_counts = [ind_drugs[d].get("Down", 0) for d in drugs]

    x = np.arange(len(drugs))
    width = 0.55
    plt.bar(x, steady_counts, width, label="Steady Dose", color="#3498db")
    plt.bar(x, up_counts, width, bottom=steady_counts, label="Dose Increased (Up)", color="#e74c3c")
    plt.bar(x, down_counts, width, bottom=np.array(steady_counts) + np.array(up_counts), label="Dose Decreased (Down)", color="#f1c40f")

    plt.xticks(x, [d.capitalize() for d in drugs], fontsize=10, fontweight="bold")
    plt.ylabel("Encounter Count with Active Medication", fontsize=11)
    plt.title("Active Antidiabetic Agents & Inpatient Regimen Dynamics (UCI 130)", fontsize=12, fontweight="bold")
    plt.legend(loc="upper right", frameon=True)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "track_b" / "medication_change_dynamics.png", dpi=200)
    plt.close()

    # Plot 3: Inpatient Length of Stay Distribution
    plt.figure(figsize=(8, 5))
    stay_data = uci_summary["time_in_hospital_days"]
    days = list(range(1, 15))
    # We can recount stay frequencies
    # Here we present the summary statistics cleanly
    plt.axvline(stay_data["mean"], color="red", linestyle="--", linewidth=1.5, label=f"Mean Stay ({stay_data['mean']} days)")
    plt.axvline(stay_data["median"], color="black", linestyle="-", linewidth=1.5, label=f"Median Stay ({stay_data['median']} days)")
    plt.axvspan(stay_data["p25"], stay_data["p75"], color="blue", alpha=0.15, label=f"IQR ({stay_data['p25']} - {stay_data['p75']} days)")
    plt.xlim(0, 15)
    plt.title("Inpatient Length of Hospital Stay Distribution (Days)", fontsize=12, fontweight="bold")
    plt.xlabel("Hospital Stay Duration (Days)", fontsize=11)
    plt.ylabel("Relative Density", fontsize=11)
    plt.legend(loc="upper right", frameon=True)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "track_b" / "length_of_stay_summary.png", dpi=200)
    plt.close()

    logger.info("Generated Track B clinical visualizations in artifacts/profiling/track_b/")


def run_clinical_profiling() -> Dict[str, Any]:
    """Execute complete Track B clinical profiling."""
    uci_csv = Path("data/raw/track_b/uci_diabetes_130/extracted/diabetic_data.csv")
    uci_summary = profile_uci_diabetes_130(uci_csv)

    shanghai_base = Path("data/raw/track_a/shanghai/extracted")
    sub_folder = list(shanghai_base.iterdir())[0]

    t1_summary = profile_shanghai_summary_table(sub_folder / "Shanghai_T1DM_Summary.xlsx", "ShanghaiT1DM")
    t2_summary = profile_shanghai_summary_table(sub_folder / "Shanghai_T2DM_Summary.xlsx", "ShanghaiT2DM")

    out_dir = Path("artifacts/profiling")
    generate_clinical_visualizations(uci_summary, out_dir)

    return {
        "track": "TRACK_B_T2D",
        "uci_diabetes_130": uci_summary,
        "shanghai_clinical_baselines": {
            "t1dm": t1_summary,
            "t2dm": t2_summary,
        },
    }


if __name__ == "__main__":
    report = run_clinical_profiling()
    out_file = Path("artifacts/profiling/track_b/clinical_statistical_profile.json")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Clinical Profiling Complete. Saved to {out_file}")
