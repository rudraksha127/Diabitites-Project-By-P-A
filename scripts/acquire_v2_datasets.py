"""
MIND-DM: Reproducible Dataset Acquisition & Integrity Verification Pipeline (v2.0)
Stage: V2-P16 — Data Acquisition and Integrity
Compliance: DPDP Act 2023 / HIPAA Safe Harbor / CC BY 4.0

This script validates SHA-256 checksums of authorized biomedical datasets,
safely extracts archive contents without path traversal, and generates the
canonical synthetic Indian outpatient cohort fixture (SYNTH_INDIA_T2D)
with explicit 5-tier medication semantics and 4-tier timestamps.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("mind_dm.v2_acquisition")

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CANONICAL_DIR = DATA_DIR / "canonical"
MANIFESTS_DIR = DATA_DIR / "manifests"

EXPECTED_CHECKSUMS: Dict[str, str] = {
    "data/raw/track_a/shanghai/data.zip": "5ea3d97d189edc38de69a73ab5a7b653085c5cda4691b2eabe2a474295e0d05e",
    "data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip": "f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a",
}


def compute_sha256(filepath: Path) -> str:
    """Computes SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    return sha256.hexdigest().lower()


def verify_dataset_integrity() -> bool:
    """Verifies that all registered raw archives exist and match expected SHA-256 checksums."""
    all_valid = True
    for rel_path, expected_hash in EXPECTED_CHECKSUMS.items():
        file_path = ROOT_DIR / rel_path
        if not file_path.exists():
            logger.error("Dataset archive missing: %s", rel_path)
            all_valid = False
            continue

        actual_hash = compute_sha256(file_path)
        if actual_hash == expected_hash:
            logger.info("Checksum VERIFIED: %s (%s)", rel_path, actual_hash[:16] + "...")
        else:
            logger.error(
                "Checksum MISMATCH for %s! Expected: %s, Actual: %s",
                rel_path,
                expected_hash,
                actual_hash,
            )
            all_valid = False

    return all_valid


def safe_extract_zip(zip_path: Path, target_dir: Path) -> int:
    """Safely extracts a ZIP archive, preventing Zip-Slip directory traversal vulnerabilities."""
    target_dir.mkdir(parents=True, exist_ok=True)
    extracted_count = 0

    with zipfile.ZipFile(zip_path, "r") as archive:
        for member in archive.infolist():
            # Check for path traversal attempt
            resolved_target = (target_dir / member.filename).resolve()
            if not str(resolved_target).startswith(str(target_dir.resolve())):
                raise ValueError(f"Security Alert: Malicious archive member {member.filename} violates sandbox path!")

            if not member.is_dir():
                archive.extract(member, target_dir)
                extracted_count += 1

    logger.info("Safely extracted %d files from %s to %s", extracted_count, zip_path.name, target_dir.name)
    return extracted_count


def generate_synthetic_indian_outpatient_cohort(
    num_patients: int = 5000,
    seed: int = 42,
) -> Path:
    """
    Generates a reproducible, high-fidelity synthetic Indian outpatient T2DM cohort
    strictly implementing the 5-Tier Medication Semantic Hierarchy and 4-Tier Timestamps.
    """
    np.random.seed(seed)
    logger.info("Generating Synthetic Indian Outpatient Cohort (N=%d patients)...", num_patients)

    CANONICAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CANONICAL_DIR / "track_b" / "synth_india_t2d.parquet"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    records: List[Dict[str, Any]] = []

    # Common Indian diabetes medications & semantic tiers
    med_catalog = [
        {"name": "Metformin 500mg", "code": "6809", "default_tier": "1_PRESCRIPTION"},
        {"name": "Teneligliptin 20mg", "code": "1441819", "default_tier": "1_PRESCRIPTION"},
        {"name": "Glimepiride 1mg", "code": "25789", "default_tier": "1_PRESCRIPTION"},
        {"name": "Dapagliflozin 10mg", "code": "1488564", "default_tier": "1_PRESCRIPTION"},
        {"name": "Voglibose 0.2mg", "code": "38454", "default_tier": "1_PRESCRIPTION"},
        {"name": "Insulin Glargine 100U/mL", "code": "274783", "default_tier": "1_PRESCRIPTION"},
    ]

    base_date = datetime(2023, 1, 1, 9, 0, 0, tzinfo=timezone.utc)

    for i in range(num_patients):
        patient_id = f"IND-T2D-{i+1:05d}"
        age = int(np.random.normal(54, 10))
        age = max(25, min(88, age))
        gender = np.random.choice(["MALE", "FEMALE"], p=[0.58, 0.42])

        # 4 to 8 quarterly outpatient encounters per patient
        num_encounters = np.random.randint(4, 9)
        baseline_hba1c = np.random.uniform(7.2, 11.5)

        current_date = base_date + timedelta(days=int(np.random.randint(0, 180)))
        current_hba1c = baseline_hba1c

        for enc in range(num_encounters):
            encounter_id = f"ENC-{patient_id}-{enc+1:02d}"

            # 4-Tier Timestamps
            effective_time = current_date  # Blood draw / consultation
            recorded_time = effective_time + timedelta(hours=np.random.randint(2, 24))  # Lab certification
            received_time = recorded_time + timedelta(minutes=np.random.randint(5, 60))  # Server ingestion
            available_time = received_time + timedelta(minutes=1)  # Clinician query visibility

            # Biological trajectory drift
            drift = np.random.normal(-0.15, 0.4)  # Slight improvement or worsening
            current_hba1c = float(np.clip(current_hba1c + drift, 4.8, 14.5))
            fpg = float(np.clip(current_hba1c * 20.0 + np.random.normal(0, 15), 70.0, 350.0))
            sbp = int(np.clip(130 + np.random.normal(0, 15), 95, 190))
            dbp = int(np.clip(82 + np.random.normal(0, 8), 60, 115))

            # Select 1 to 3 antidiabetic medications
            patient_meds = np.random.choice(med_catalog, size=np.random.randint(1, 4), replace=False)

            for med in patient_meds:
                # 5-Tier Semantic Allocation
                semantic_tier = np.random.choice(
                    ["1_PRESCRIPTION", "2_DISPENSING", "3_ADMINISTRATION", "4_SELF_REPORT", "5_VERIFIED_INGESTION"],
                    p=[0.35, 0.25, 0.10, 0.25, 0.05],
                )
                # PDC Adherence probability
                adherence_ratio = float(np.clip(np.random.beta(7, 3), 0.2, 1.0))

                records.append(
                    {
                        "tenant_id": "tenant-delhi-01",
                        "patient_id": patient_id,
                        "encounter_id": encounter_id,
                        "age": age,
                        "gender": gender,
                        "effective_time": effective_time.isoformat(),
                        "recorded_time": recorded_time.isoformat(),
                        "received_time": received_time.isoformat(),
                        "available_time": available_time.isoformat(),
                        "hba1c_percent": round(current_hba1c, 2),
                        "fasting_glucose_mg_dl": round(fpg, 1),
                        "systolic_bp": sbp,
                        "diastolic_bp": dbp,
                        "medication_name": med["name"],
                        "rxnorm_code": med["code"],
                        "semantic_tier": semantic_tier,
                        "pdc_adherence_180d": round(adherence_ratio, 3),
                        "is_diagnostic": False,
                    }
                )

            # Advance 90 to 120 days to next outpatient visit
            current_date += timedelta(days=int(np.random.randint(85, 125)))

    df = pd.DataFrame(records)
    df.to_parquet(out_path, index=False)
    logger.info("Successfully saved %d records to %s", len(df), out_path)
    return out_path


def main() -> int:
    logger.info("=== MIND-DM Dataset Acquisition & Integrity Check ===")

    # 1. Verify Checksums
    logger.info("Step 1: Auditing registered raw archive SHA-256 checksums...")
    if not verify_dataset_integrity():
        logger.error("Data integrity audit FAILED! Checksums do not match.")
        return 1

    # 2. Extract Archives Safely
    logger.info("Step 2: Ensuring raw archives are safely unpacked...")
    shanghai_zip = ROOT_DIR / "data/raw/track_a/shanghai/data.zip"
    if shanghai_zip.exists():
        safe_extract_zip(shanghai_zip, shanghai_zip.parent / "extracted")

    uci_zip = ROOT_DIR / "data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip"
    if uci_zip.exists():
        safe_extract_zip(uci_zip, uci_zip.parent / "extracted")

    # 3. Generate Synthetic Outpatient Fixture (SYNTH_INDIA_T2D)
    logger.info("Step 3: Generating Synthetic Indian Outpatient Cohort...")
    parquet_path = generate_synthetic_indian_outpatient_cohort(num_patients=5000, seed=42)
    logger.info("Synthetic outpatient cohort verified at: %s", parquet_path)

    logger.info("=== Acquisition & Integrity Pipeline COMPLETED SUCCESSFULLY ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
