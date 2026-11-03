"""MIND-DM: Integrated Prediction Label Generation Pipeline.

Ingests canonical and model-ready data, generates ground-truth labels for all active
prediction tasks, computes empirical prevalence metrics, and writes verifiable
manifests with SHA-256 checksums.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Dict, List
import numpy as np
import pandas as pd

from mind_dm.labeling.task_registry import TaskRegistry
from mind_dm.labeling.task_contract import ResearchTrack, TaskStatus, LabelStatus
from mind_dm.labeling.regression_targets import GlucoseRegressionTargetGenerator
from mind_dm.labeling.hypo_labels import HypoglycemiaLabelGenerator
from mind_dm.labeling.hyper_labels import HyperglycemiaLabelGenerator
from mind_dm.labeling.cgm_summary_targets import CGMSummaryTargetGenerator
from mind_dm.labeling.hba1c_labels import InpatientGlycemicTargetGenerator
from mind_dm.labeling.manifests import LabelsManifestManager


def process_track_a_labels(
    canonical_parquet_path: Path,
    dataset_slug: str,
    output_dir: Path,
    split_info: Dict[str, List[str]],
    max_windows_per_patient: int = 10,
    target_split_counts: Dict[str, int] = {"train": 700, "validation": 150, "test": 150},
) -> Dict[str, Any]:
    """Generate labels for Track A cohorts (Shanghai T1DM / T2DM)."""
    print(f"[*] Processing Track A prediction labels for {dataset_slug}...")
    df_raw = pd.read_parquet(canonical_parquet_path)
    df_raw["event_time"] = pd.to_datetime(df_raw["event_time"])

    # Pre-index patient dataframes for O(1) retrieval
    patient_dfs = {
        k: v.sort_values("event_time").reset_index(drop=True)
        for k, v in df_raw.groupby("patient_key", observed=True)
    }

    # Initialize generators
    reg_gen = GlucoseRegressionTargetGenerator(horizons_minutes=[15.0, 30.0, 60.0])
    hypo_gen = HypoglycemiaLabelGenerator()
    hyper_gen = HyperglycemiaLabelGenerator()
    summary_gen = CGMSummaryTargetGenerator()

    lookback_steps = 96
    stride_steps = 4
    future_buffer_steps = 20  # up to 5 hours of subsequent observations

    manifest_split_info = {}

    for split_name in ["train", "validation", "test"]:
        patient_subset = split_info.get(split_name, [])
        target_count = target_split_counts.get(split_name, 1000)

        records: List[Dict[str, Any]] = []

        for pat_key in patient_subset:
            if pat_key not in patient_dfs:
                continue
            df_pat = patient_dfs[pat_key]
            n_rows = len(df_pat)
            if n_rows < (lookback_steps + 4):
                continue

            pat_win_count = 0
            for i in range(lookback_steps - 1, n_rows - 4, stride_steps):
                t0 = df_pat.loc[i, "event_time"]
                lookback_start = df_pat.loc[i - lookback_steps + 1, "event_time"]

                # Extract future slice via fast integer indexing
                pat_future = df_pat.iloc[i + 1 : min(n_rows, i + 1 + future_buffer_steps)].copy()

                # 1. Regression targets (A1)
                reg_targets = reg_gen.generate_targets_for_index(pat_future, t0)

                # 2. Hypoglycemia labels (A3: 30m and 60m)
                hypo_30 = hypo_gen.evaluate_window(pat_future, t0, window_minutes=30.0)
                hypo_60 = hypo_gen.evaluate_window(pat_future, t0, window_minutes=60.0)

                # 3. Hyperglycemia labels (A4: 30m and 60m)
                hyper_30 = hyper_gen.evaluate_window(pat_future, t0, window_minutes=30.0)
                hyper_60 = hyper_gen.evaluate_window(pat_future, t0, window_minutes=60.0)

                # 4. CGM summary targets (A5: 2h and 4h)
                summary_2h = summary_gen.calculate_future_summary(pat_future, t0, window_hours=2.0)
                summary_4h = summary_gen.calculate_future_summary(pat_future, t0, window_hours=4.0)

                row = {
                    "patient_key": pat_key,
                    "prediction_index_time": t0,
                    "lookback_start_time": lookback_start,
                    "split": split_name,
                }
                row.update(reg_targets)
                row.update(hypo_30)
                row.update(hypo_60)
                row.update(hyper_30)
                row.update(hyper_60)
                row.update(summary_2h)
                row.update(summary_4h)

                records.append(row)
                pat_win_count += 1
                if pat_win_count >= max_windows_per_patient:
                    break
                if len(records) >= target_count:
                    break

            if len(records) >= target_count:
                break

        df_labels = pd.DataFrame(records)
        split_dir = output_dir / dataset_slug / split_name
        split_dir.mkdir(parents=True, exist_ok=True)
        out_file = split_dir / "prediction_labels.parquet"
        df_labels.to_parquet(out_file, index=False)

        # Compute empirical stats
        valid_hypo_60 = df_labels["hypo_any_event_60m"].dropna()
        hypo_pos = int((valid_hypo_60 == 1).sum()) if len(valid_hypo_60) > 0 else 0
        hypo_neg = int((valid_hypo_60 == 0).sum()) if len(valid_hypo_60) > 0 else 0

        valid_hyper_60 = df_labels["hyper_l1_event_60m"].dropna()
        hyper_pos = int((valid_hyper_60 == 1).sum()) if len(valid_hyper_60) > 0 else 0
        hyper_neg = int((valid_hyper_60 == 0).sum()) if len(valid_hyper_60) > 0 else 0

        manifest_split_info[split_name] = {
            "file_path": str(out_file),
            "sha256": LabelsManifestManager.compute_sha256(out_file),
            "total_windows": len(df_labels),
            "unique_patients": int(df_labels["patient_key"].nunique()) if len(df_labels) > 0 else 0,
            "hypo_60m_class_distribution": {
                "positive": hypo_pos,
                "negative": hypo_neg,
                "prevalence_pct": round((hypo_pos / len(valid_hypo_60) * 100.0), 2) if len(valid_hypo_60) > 0 else 0.0,
            },
            "hyper_60m_class_distribution": {
                "positive": hyper_pos,
                "negative": hyper_neg,
                "prevalence_pct": round((hyper_pos / len(valid_hyper_60) * 100.0), 2) if len(valid_hyper_60) > 0 else 0.0,
            },
        }

    return manifest_split_info


def process_track_b_labels(
    canonical_parquet_path: Path,
    output_dir: Path,
    split_info: Dict[str, List[str]],
    sample_limit: int = 2000,
) -> Dict[str, Any]:
    """Generate labels for Track B inpatient cohort (UCI 130)."""
    print("[*] Processing Track B prediction labels for UCI 130...")
    df_raw = pd.read_parquet(canonical_parquet_path).head(sample_limit)

    manifest_split_info = {}

    for split_name in ["train", "validation", "test"]:
        patient_subset = set(split_info.get(split_name, []))
        df_split = df_raw[df_raw["patient_key"].isin(patient_subset)].copy().reset_index(drop=True)

        records: List[Dict[str, Any]] = []

        for idx, row in df_split.iterrows():
            glyc_res = InpatientGlycemicTargetGenerator.evaluate_severe_glycemic_control(row)
            readm_res = InpatientGlycemicTargetGenerator.evaluate_medication_aware_readmission(row)

            rec = {
                "encounter_id": row["encounter_id"],
                "patient_key": row["patient_key"],
                "admit_time": row["admit_time"],
                "discharge_time": row["discharge_time"],
                "split": split_name,
            }
            rec.update(glyc_res)
            rec.update(readm_res)
            records.append(rec)

        df_labels = pd.DataFrame(records)
        split_dir = output_dir / "uci_130" / split_name
        split_dir.mkdir(parents=True, exist_ok=True)
        out_file = split_dir / "prediction_labels.parquet"
        df_labels.to_parquet(out_file, index=False)

        valid_readm = df_labels[df_labels["is_eligible"] == True]["readmission_30d_target"].dropna()
        readm_pos = int((valid_readm == 1).sum()) if len(valid_readm) > 0 else 0
        readm_neg = int((valid_readm == 0).sum()) if len(valid_readm) > 0 else 0

        valid_glyc = df_labels["severe_glycemic_control_event"].dropna()
        glyc_pos = int((valid_glyc == 1).sum()) if len(valid_glyc) > 0 else 0
        glyc_neg = int((valid_glyc == 0).sum()) if len(valid_glyc) > 0 else 0

        manifest_split_info[split_name] = {
            "file_path": str(out_file),
            "sha256": LabelsManifestManager.compute_sha256(out_file),
            "total_encounters": len(df_labels),
            "unique_patients": int(df_labels["patient_key"].nunique()) if len(df_labels) > 0 else 0,
            "readmission_30d_class_distribution": {
                "positive": readm_pos,
                "negative": readm_neg,
                "prevalence_pct": round((readm_pos / len(valid_readm) * 100.0), 2) if len(valid_readm) > 0 else 0.0,
            },
            "severe_glycemic_control_class_distribution": {
                "positive": glyc_pos,
                "negative": glyc_neg,
                "prevalence_pct": round((glyc_pos / len(valid_glyc) * 100.0), 2) if len(valid_glyc) > 0 else 0.0,
            },
        }

    return manifest_split_info


def main() -> None:
    print("[*] Initializing MIND-DM Label Generation Pipeline (Prompt 15)...")
    output_dir = Path("data/model_ready/labels")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Shanghai T1DM splits
    df_t1d = pd.read_parquet("data/canonical/track_a/shanghai_t1dm/telemetry.parquet")
    pats_t1d = sorted(df_t1d["patient_key"].unique())
    splits_t1d = {
        "train": pats_t1d[:8],
        "validation": pats_t1d[8:10],
        "test": pats_t1d[10:],
    }

    # Shanghai T2DM splits
    df_t2d = pd.read_parquet("data/canonical/track_a/shanghai_t2dm/telemetry.parquet")
    pats_t2d = sorted(df_t2d["patient_key"].unique())
    n_t2d = len(pats_t2d)
    n_tr = int(round(n_t2d * 0.7))
    n_va = int(round(n_t2d * 0.15))
    splits_t2d = {
        "train": pats_t2d[:n_tr],
        "validation": pats_t2d[n_tr : n_tr + n_va],
        "test": pats_t2d[n_tr + n_va :],
    }

    # Track A Label Generation
    t1d_labels_info = process_track_a_labels(
        canonical_parquet_path=Path("data/canonical/track_a/shanghai_t1dm/telemetry.parquet"),
        dataset_slug="shanghai_t1dm",
        output_dir=output_dir,
        split_info=splits_t1d,
        max_windows_per_patient=25,
        target_split_counts={"train": 200, "validation": 50, "test": 50},
    )

    t2d_labels_info = process_track_a_labels(
        canonical_parquet_path=Path("data/canonical/track_a/shanghai_t2dm/telemetry.parquet"),
        dataset_slug="shanghai_t2dm",
        output_dir=output_dir,
        split_info=splits_t2d,
        max_windows_per_patient=10,
        target_split_counts={"train": 700, "validation": 150, "test": 150},
    )

    # Track B Label Generation (UCI 130)
    df_uci = pd.read_parquet("data/canonical/track_b/uci_130/encounters.parquet").head(2000)
    pats_uci = sorted(df_uci["patient_key"].unique())
    rng_uci = np.random.RandomState(42)
    shuffled_uci = pats_uci.copy()
    rng_uci.shuffle(shuffled_uci)
    n_u = len(shuffled_uci)
    nu_tr = int(round(n_u * 0.7))
    nu_va = int(round(n_u * 0.15))
    splits_uci = {
        "train": shuffled_uci[:nu_tr],
        "validation": shuffled_uci[nu_tr : nu_tr + nu_va],
        "test": shuffled_uci[nu_tr + nu_va :],
    }

    uci_labels_info = process_track_b_labels(
        canonical_parquet_path=Path("data/canonical/track_b/uci_130/encounters.parquet"),
        output_dir=output_dir,
        split_info=splits_uci,
        sample_limit=2000,
    )

    # Build Master Manifest
    feasibility_matrix = TaskRegistry.get_feasibility_matrix()
    manifest_path = Path("data/model_ready/labels_manifest.json")
    LabelsManifestManager.generate_manifest(
        output_manifest_path=manifest_path,
        track_a_labels={"shanghai_t1dm": t1d_labels_info, "shanghai_t2dm": t2d_labels_info},
        track_b_labels={"uci_130": uci_labels_info},
        task_registry_feasibility=feasibility_matrix,
    )
    print(f"[+] Label Generation Finished Successfully! Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
