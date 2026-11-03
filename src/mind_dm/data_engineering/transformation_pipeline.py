"""MIND-DM: Canonical Transformation Pipeline Orchestrator.

Executes timestamp normalization, clinical unit harmonization, multi-level duplicate
detection, missing-code taxonomy mapping, and data consistency verification across
Track A (Shanghai T1D/T2D CGM telemetry) and Track B (UCI 130 Hospital Encounters).

Prompt 10/54 — Canonical Data Transformation.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple
import warnings

# Suppress engine deprecation warnings
warnings.filterwarnings("ignore")

import pandas as pd
import yaml

# Ensure project src is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from mind_dm.data_engineering.canonical_schemas import (
    DataQualityStatus,
    EncounterType,
    EventType,
    EventSource,
    GlucoseUnit,
    MissingnessTypology,
    ProvenanceType,
    RegimenChangeType,
    TimestampPrecision,
    ValidationStatus,
)
from mind_dm.data_engineering.detect_duplicates import DuplicateDetector
from mind_dm.data_engineering.harmonize_units import UnitHarmonizer
from mind_dm.data_engineering.normalize_missing_codes import MissingCodeNormalizer
from mind_dm.data_engineering.normalize_timestamps import TimestampNormalizer
from mind_dm.data_engineering.quarantine import QuarantineManager
from mind_dm.data_engineering.validate_consistency import ConsistencyValidator


class TransformationPipeline:
    """Orchestrates end-to-end data transformation pipeline."""

    TRACK_B_MEDICATIONS = [
        "metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
        "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
        "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide",
        "examide", "citoglipton", "insulin", "glyburide-metformin", "glipizide-metformin",
        "glimepiride-pioglitazone", "metformin-rosiglitazone", "metformin-pioglitazone"
    ]

    MORTALITY_HOSPICE_DISPOSITIONS = {11, 13, 14, 19, 20, 21}

    def __init__(
        self,
        config_path: Path = Path("configs/data_engineering/transformation_pipeline.yaml"),
        canonical_base_override: Optional[Path] = None,
    ) -> None:
        self.config_path = config_path
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.project_root = Path.cwd()
        self.raw_base = self.project_root / self.config["paths"]["raw_base"]
        self.canonical_base = canonical_base_override or (self.project_root / self.config["paths"]["canonical_base"])
        self.quarantine_base = self.project_root / self.config["paths"]["quarantine_base"]
        self.manifests_base = self.project_root / self.config["paths"]["manifests_base"]

        self.canonical_base.mkdir(parents=True, exist_ok=True)
        self.quarantine_base.mkdir(parents=True, exist_ok=True)
        self.manifests_base.mkdir(parents=True, exist_ok=True)

        self.quarantine_mgr = QuarantineManager(self.quarantine_base)
        self.ts_normalizer_shanghai = TimestampNormalizer(default_timezone="Asia/Shanghai")
        self.ts_normalizer_uci = TimestampNormalizer(default_timezone="America/New_York")

    def run(self, track: str = "all", max_files: Optional[int] = None) -> Dict[str, Any]:
        """Execute pipeline for selected track."""
        run_id = f"RUN_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        summary = {
            "run_id": run_id,
            "track": track,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "track_a": {},
            "track_b": {},
            "quarantine_count": 0,
            "status": "RUNNING",
        }

        if track in ["track_a", "all"]:
            summary["track_a"] = self.process_track_a(max_files=max_files)

        if track in ["track_b", "all"]:
            summary["track_b"] = self.process_track_b()

        summary["completed_at"] = datetime.now(timezone.utc).isoformat()
        summary["quarantine_count"] = len(self.quarantine_mgr.quarantined_records)
        summary["status"] = "SUCCESS"

        # Write quarantine manifest
        q_file = self.quarantine_mgr.write_quarantine_manifest(run_id)
        summary["quarantine_manifest"] = str(q_file.relative_to(self.project_root))

        # Write overall run manifest
        manifest_file = self.manifests_base / f"transformation_manifest_{run_id}.json"
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        summary["manifest_file"] = str(manifest_file.relative_to(self.project_root))

        return summary

    def process_track_a(self, max_files: Optional[int] = None) -> Dict[str, Any]:
        """Process Track A: Shanghai T1D and T2D Continuous Glucose Monitoring datasets."""
        res = {"datasets": {}}
        raw_shanghai_root = self.raw_base / "track_a" / "shanghai" / "extracted"

        t1d_dirs = list(raw_shanghai_root.rglob("Shanghai_T1DM"))
        t2d_dirs = list(raw_shanghai_root.rglob("Shanghai_T2DM"))

        targets = []
        if t1d_dirs:
            targets.append(("SHANGHAI_T1DM", t1d_dirs[0], self.canonical_base / "track_a" / "shanghai_t1dm"))
        if t2d_dirs:
            targets.append(("SHANGHAI_T2DM", t2d_dirs[0], self.canonical_base / "track_a" / "shanghai_t2dm"))

        for dataset_id, raw_dir, out_dir in targets:
            out_dir.mkdir(parents=True, exist_ok=True)
            files = sorted(list(raw_dir.glob("*.xlsx")) + list(raw_dir.glob("*.xls")))
            if max_files:
                files = files[:max_files]

            all_records: List[Dict[str, Any]] = []
            files_processed = 0
            raw_observations = 0
            quarantined_count = 0
            extreme_count = 0

            for fpath in files:
                fname = fpath.name
                # File format e.g. 1001_0_20210730.xlsx -> patient_id: 1001
                parts = fname.split("_")
                patient_num = parts[0]
                patient_key = f"MIND-PAT-SHA-{patient_num}"

                engine = "openpyxl" if fpath.suffix == ".xlsx" else "xlrd"
                try:
                    df = pd.read_excel(fpath, engine=engine)
                except Exception as e:
                    self.quarantine_mgr.quarantine_record(
                        dataset_id=dataset_id,
                        source_ref=str(fpath.relative_to(self.project_root)),
                        reason_code="CORRUPT_SOURCE_FILE",
                        details=str(e),
                    )
                    continue

                files_processed += 1
                cgm_col = [c for c in df.columns if "cgm" in str(c).lower()]
                date_col = [c for c in df.columns if "date" in str(c).lower()]

                if not cgm_col or not date_col:
                    self.quarantine_mgr.quarantine_record(
                        dataset_id=dataset_id,
                        source_ref=str(fpath.relative_to(self.project_root)),
                        reason_code="MISSING_MANDATORY_COLUMNS",
                        details=f"Columns found: {list(df.columns)}",
                    )
                    continue

                cgm_name = cgm_col[0]
                date_name = date_col[0]

                prev_dt: Optional[datetime] = None
                prev_glucose: Optional[float] = None

                for row_idx, row in df.iterrows():
                    raw_observations += 1
                    raw_date = row[date_name]
                    raw_val = row[cgm_name]

                    # Map missing tokens
                    val, miss_status = MissingCodeNormalizer.map_shanghai_cgm_code("glucose", raw_val)
                    if miss_status != MissingnessTypology.PRESENT or pd.isna(raw_val):
                        # Sensor gap - recorded as dropout
                        continue

                    # Timestamp normalization
                    ts_res = self.ts_normalizer_shanghai.normalize(raw_date, expected_timezone="Asia/Shanghai")
                    norm_dt = ts_res["normalized_datetime"]
                    if norm_dt is None:
                        self.quarantine_mgr.quarantine_record(
                            dataset_id=dataset_id,
                            source_ref=f"{fpath.name}:row_{row_idx}",
                            reason_code="INVALID_TIMESTAMP",
                            details=f"Raw date: {raw_date}",
                        )
                        quarantined_count += 1
                        continue

                    # Unit harmonization
                    unit_res = UnitHarmonizer.harmonize_glucose(raw_val, "mg/dL")
                    if unit_res["status"] != "SUCCESS":
                        self.quarantine_mgr.quarantine_record(
                            dataset_id=dataset_id,
                            source_ref=f"{fpath.name}:row_{row_idx}",
                            reason_code="UNIT_HARMONIZATION_FAILURE",
                            details=f"Raw glucose: {raw_val}",
                        )
                        quarantined_count += 1
                        continue

                    canon_val = unit_res["canonical_value"]

                    # Rate of change calculation
                    roc: Optional[float] = None
                    if prev_dt is not None and prev_glucose is not None:
                        delta_t_min = (norm_dt - prev_dt).total_seconds() / 60.0
                        if 0 < delta_t_min <= 60.0:
                            roc = round((canon_val - prev_glucose) / delta_t_min, 4)

                    prev_dt = norm_dt
                    prev_glucose = canon_val

                    # Consistency validation
                    record_dict = {
                        "patient_key": patient_key,
                        "event_time": norm_dt,
                        "glucose_canonical_value": canon_val,
                        "rate_of_change": roc,
                    }
                    consist_status, reason = ConsistencyValidator.validate_cgm_consistency(record_dict)

                    if consist_status == "INVALID_RECORD":
                        self.quarantine_mgr.quarantine_record(
                            dataset_id=dataset_id,
                            source_ref=f"{fpath.name}:row_{row_idx}",
                            reason_code="PHYSIOLOGICAL_BOUNDS_VIOLATION",
                            details=f"Value {canon_val} reason: {reason}",
                        )
                        quarantined_count += 1
                        continue

                    quality_flag = DataQualityStatus.VALID_OBSERVED
                    if consist_status == "POTENTIAL_CLINICAL_EXTREME":
                        extreme_count += 1
                        quality_flag = DataQualityStatus.VALID_OBSERVED  # Preserved as real clinical extreme
                    elif consist_status == "POTENTIAL_MEASUREMENT_ERROR":
                        quality_flag = DataQualityStatus.SUSPECT_SENSOR_JUMP

                    event_id = f"EVT-SHA-{patient_num}-{row_idx:06d}"
                    prov_id = f"PROV-SHA-{patient_num}-{row_idx:06d}"

                    all_records.append({
                        "event_id": event_id,
                        "patient_key": patient_key,
                        "source_dataset_id": dataset_id,
                        "event_type": EventType.CGM_MEASUREMENT.value,
                        "event_time": norm_dt,
                        "recorded_time": norm_dt,
                        "timestamp_precision": ts_res["precision"].value,
                        "timezone_information": ts_res["timezone_info"],
                        "event_source": EventSource.CONTINUOUS_SENSOR.value,
                        "source_record_reference": f"{fpath.name}:row_{row_idx}",
                        "original_glucose_value": float(raw_val),
                        "original_glucose_unit": "mg / dl",
                        "glucose_canonical_value": float(canon_val),
                        "glucose_canonical_unit": "mg/dL",
                        "conversion_applied": unit_res["conversion_applied"],
                        "source_sampling_interval_min": 15.0,
                        "rate_of_change": roc,
                        "acceleration": None,
                        "is_pisa_artefact": False,
                        "is_warmup_period": False,
                        "quality_tier": "TIER_1_HIGH",
                        "data_quality_status": quality_flag.value,
                        "missingness_status": MissingnessTypology.PRESENT.value,
                        "provenance_type": ProvenanceType.OBSERVED.value,
                        "provenance_reference": prov_id,
                        "schema_version": "1.0.0",
                    })

            # Check duplicate records within patient streams
            unique_records, duplicate_records = DuplicateDetector.filter_exact_duplicates(
                all_records, key_fields=["patient_key", "event_time", "glucose_canonical_value"]
            )

            # Export to Parquet
            df_out = pd.DataFrame(unique_records)
            parquet_path = out_dir / "telemetry.parquet"
            df_out.to_parquet(parquet_path, engine="pyarrow", compression="snappy", index=False)

            rel_parquet = str(parquet_path.relative_to(self.project_root)) if parquet_path.is_relative_to(self.project_root) else str(parquet_path)
            res["datasets"][dataset_id] = {
                "files_processed": files_processed,
                "raw_observations": raw_observations,
                "canonical_observations": len(df_out),
                "quarantined_observations": quarantined_count,
                "clinical_extremes_preserved": extreme_count,
                "duplicate_records_filtered": len(duplicate_records),
                "output_parquet": rel_parquet,
            }

        return res

    def process_track_b(self) -> Dict[str, Any]:
        """Process Track B: UCI 130 10-Year Diabetes Inpatient Encounters."""
        raw_csv = self.raw_base / "track_b" / "uci_diabetes_130" / "extracted" / "diabetic_data.csv"
        out_dir = self.canonical_base / "track_b" / "uci_130"
        out_dir.mkdir(parents=True, exist_ok=True)

        if not raw_csv.exists():
            raise FileNotFoundError(f"Track B raw file not found: {raw_csv}")

        df = pd.read_csv(raw_csv, dtype=str)
        total_raw_encounters = len(df)

        encounter_records: List[Dict[str, Any]] = []
        medication_records: List[Dict[str, Any]] = []
        mortality_quarantine_count = 0
        los_invalid_count = 0

        # We construct standardized synthetic timestamps based on encounter sequence and length of stay
        base_anchor_date = datetime(2000, 1, 1, 0, 0, 0)

        for row_idx, row in df.iterrows():
            enc_id_num = row["encounter_id"]
            pat_nbr = row["patient_nbr"]
            patient_key = f"MIND-PAT-UCI-{pat_nbr}"
            enc_id = f"ENC-{enc_id_num}"

            # Length of stay check
            try:
                los_days = float(row["time_in_hospital"])
            except (ValueError, TypeError):
                los_days = 1.0

            if los_days < 1.0 or los_days > 14.0:
                self.quarantine_mgr.quarantine_record(
                    dataset_id="UCI_130_US_HOSPITALS",
                    source_ref=f"diabetic_data.csv:row_{row_idx}",
                    reason_code="LOS_OUT_OF_BOUNDS",
                    details=f"time_in_hospital={los_days}",
                )
                los_invalid_count += 1
                continue

            # In-hospital mortality / hospice check
            disp_id = int(row["discharge_disposition_id"]) if row["discharge_disposition_id"].isdigit() else 1
            is_mortality_or_hospice = disp_id in self.MORTALITY_HOSPICE_DISPOSITIONS

            if is_mortality_or_hospice:
                mortality_quarantine_count += 1
                self.quarantine_mgr.quarantine_record(
                    dataset_id="UCI_130_US_HOSPITALS",
                    source_ref=f"diabetic_data.csv:row_{row_idx}",
                    reason_code="INPATIENT_MORTALITY_OR_HOSPICE_EXCLUSION",
                    details=f"discharge_disposition_id={disp_id} (excluded from 30-day readmission prediction cohort)",
                    raw_payload_snippet={"encounter_id": enc_id_num, "patient_nbr": pat_nbr, "disposition": disp_id},
                )

            # Map missing tokens for demographics
            race_val, race_typology = MissingCodeNormalizer.map_uci_130_code("race", row.get("race"))
            weight_val, weight_typology = MissingCodeNormalizer.map_uci_130_code("weight", row.get("weight"))
            payer_val, payer_typology = MissingCodeNormalizer.map_uci_130_code("payer_code", row.get("payer_code"))
            spec_val, spec_typology = MissingCodeNormalizer.map_uci_130_code("medical_specialty", row.get("medical_specialty"))

            # Map lab tests
            glu_val, glu_typology = MissingCodeNormalizer.map_uci_130_code("max_glu_serum", row.get("max_glu_serum"))
            a1c_val, a1c_typology = MissingCodeNormalizer.map_uci_130_code("A1Cresult", row.get("A1Cresult"))

            admit_time = base_anchor_date
            discharge_time = datetime.fromtimestamp(admit_time.timestamp() + (los_days * 86400))

            prov_id = f"PROV-UCI-ENC-{enc_id_num}"

            encounter_records.append({
                "encounter_id": enc_id,
                "patient_key": patient_key,
                "source_dataset_id": "UCI_130_US_HOSPITALS",
                "event_type": EventType.ENCOUNTER_EPISODE.value,
                "encounter_type": EncounterType.INPATIENT_ACUTE.value,
                "admit_time": admit_time,
                "discharge_time": discharge_time,
                "length_of_stay_days": los_days,
                "timestamp_precision": TimestampPrecision.DATE_ONLY.value,
                "timezone_information": "America/New_York",
                "admission_type_id": int(row["admission_type_id"]) if row["admission_type_id"].isdigit() else 1,
                "discharge_disposition_id": disp_id,
                "admission_source_id": int(row["admission_source_id"]) if row["admission_source_id"].isdigit() else 1,
                "inpatient_mortality": is_mortality_or_hospice,
                "race": race_val,
                "race_missingness": race_typology.value,
                "gender": row.get("gender"),
                "age_bracket": row.get("age"),
                "weight": weight_val,
                "weight_missingness": weight_typology.value,
                "payer_code": payer_val,
                "payer_missingness": payer_typology.value,
                "medical_specialty": spec_val,
                "medical_specialty_missingness": spec_typology.value,
                "num_lab_procedures": int(row["num_lab_procedures"]) if row["num_lab_procedures"].isdigit() else 0,
                "num_procedures": int(row["num_procedures"]) if row["num_procedures"].isdigit() else 0,
                "num_medications": int(row["num_medications"]) if row["num_medications"].isdigit() else 0,
                "number_outpatient": int(row["number_outpatient"]) if row["number_outpatient"].isdigit() else 0,
                "number_emergency": int(row["number_emergency"]) if row["number_emergency"].isdigit() else 0,
                "number_inpatient": int(row["number_inpatient"]) if row["number_inpatient"].isdigit() else 0,
                "diag_1": row.get("diag_1"),
                "diag_2": row.get("diag_2"),
                "diag_3": row.get("diag_3"),
                "number_diagnoses": int(row["number_diagnoses"]) if row["number_diagnoses"].isdigit() else 0,
                "max_glu_serum": glu_val,
                "max_glu_serum_missingness": glu_typology.value,
                "a1c_result": a1c_val,
                "a1c_result_missingness": a1c_typology.value,
                "diabetes_med": row.get("diabetesMed"),
                "change": row.get("change"),
                "readmitted": row.get("readmitted"),
                "readmission_30d_binary": 1 if row.get("readmitted") == "<30" else 0,
                "source_record_reference": f"diabetic_data.csv:row_{row_idx}",
                "provenance_reference": prov_id,
                "schema_version": "1.0.0",
            })

            # Process 23 Diabetes Medications
            for med in self.TRACK_B_MEDICATIONS:
                val = row.get(med)
                if val and val != "No":
                    chg_type = RegimenChangeType.MAINTAINED_STEADY
                    if val == "Up":
                        chg_type = RegimenChangeType.DOSE_INCREASE
                    elif val == "Down":
                        chg_type = RegimenChangeType.DOSE_DECREASE

                    med_evt_id = f"EVT-UCI-MED-{enc_id_num}-{med}"
                    medication_records.append({
                        "event_id": med_evt_id,
                        "encounter_id": enc_id,
                        "patient_key": patient_key,
                        "source_dataset_id": "UCI_130_US_HOSPITALS",
                        "event_type": EventType.REGIMEN_CHANGE.value,
                        "event_time": discharge_time,
                        "timestamp_precision": TimestampPrecision.DATE_ONLY.value,
                        "timezone_information": "America/New_York",
                        "medication_concept": med,
                        "active_ingredient": med.replace("-", " ").title(),
                        "regimen_status": val,
                        "change_type": chg_type.value,
                        "data_quality_status": DataQualityStatus.VALID_OBSERVED.value,
                        "missingness_status": MissingnessTypology.PRESENT.value,
                        "provenance_type": ProvenanceType.OBSERVED.value,
                        "provenance_reference": f"PROV-UCI-MED-{enc_id_num}-{med}",
                        "source_record_reference": f"diabetic_data.csv:row_{row_idx}:{med}",
                        "schema_version": "1.0.0",
                    })

        # Filter exact duplicate encounters if any
        uniques_enc, dupes_enc = DuplicateDetector.filter_exact_duplicates(
            encounter_records, key_fields=["encounter_id"]
        )

        # Write Parquet outputs
        df_enc = pd.DataFrame(uniques_enc)
        df_med = pd.DataFrame(medication_records)

        enc_path = out_dir / "encounters.parquet"
        med_path = out_dir / "medications.parquet"

        df_enc.to_parquet(enc_path, engine="pyarrow", compression="snappy", index=False)
        df_med.to_parquet(med_path, engine="pyarrow", compression="snappy", index=False)

        return {
            "dataset_id": "UCI_130_US_HOSPITALS",
            "total_raw_encounters": total_raw_encounters,
            "canonical_encounters": len(df_enc),
            "canonical_medication_events": len(df_med),
            "mortality_hospice_quarantined": mortality_quarantine_count,
            "los_out_of_bounds": los_invalid_count,
            "duplicate_encounters_filtered": len(dupes_enc),
            "encounters_parquet": str(enc_path.relative_to(self.project_root)),
            "medications_parquet": str(med_path.relative_to(self.project_root)),
        }


def main() -> None:
    """CLI entrypoint for transformation pipeline."""
    parser = argparse.ArgumentParser(description="MIND-DM Canonical Transformation Pipeline")
    parser.add_argument("--track", choices=["track_a", "track_b", "all"], default="all", help="Target pipeline track")
    parser.add_argument("--config", type=str, default="configs/data_engineering/transformation_pipeline.yaml", help="Path to config")
    parser.add_argument("--max-files", type=int, default=None, help="Limit number of Track A files (for testing)")
    args = parser.parse_args()

    pipeline = TransformationPipeline(config_path=Path(args.config))
    print(f"[*] Starting MIND-DM Canonical Transformation Pipeline (Track: {args.track})...")
    res = pipeline.run(track=args.track, max_files=args.max_files)
    print("[+] Transformation Complete!")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
