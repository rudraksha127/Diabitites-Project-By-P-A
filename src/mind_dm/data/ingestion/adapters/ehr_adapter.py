"""MIND-DM: Electronic Health Record (EHR) & Outpatient Ingestion Adapter.

Converts Track B hospital encounters (UCI 130) and Indian outpatient clinical files (e.g.
SYNTH_INDIA_T2D, partner clinic CSVs) into standardized RawRecord payloads for the Canonical
Event Pipeline. Strictly classifies medication orders as Tier 1 (Prescription) or Tier 2 (Dispense).
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from mind_dm.data.ingestion.models import MedicationTier, RawRecord


class EHRAdapter:
    """Adapter for ingesting structured outpatient and inpatient EHR encounters."""

    RXNORM_MAP = {
        "metformin": "6809",
        "glimepiride": "25789",
        "glipizide": "4821",
        "glyburide": "4815",
        "pioglitazone": "33738",
        "rosiglitazone": "84108",
        "acarbose": "161",
        "insulin": "274783",
        "sitagliptin": "593411",
        "vildagliptin": "407428",
        "dapagliflozin": "1488564",
        "empagliflozin": "1545653",
    }

    def __init__(self, source_system: str = "INDIAN_OUTPATIENT_EHR") -> None:
        self.source_system = source_system

    def parse_outpatient_row(
        self,
        row: Dict[str, Any],
        source_file: str,
        row_idx: int,
    ) -> List[RawRecord]:
        """Expands a single wide clinical row into granular RawRecord events."""
        records: List[RawRecord] = []
        pat_id = str(row.get("patient_id") or row.get("patient_key") or f"PAT_{row_idx}")
        ts_str = str(row.get("visit_date") or row.get("encounter_date") or row.get("timestamp") or datetime.now(timezone.utc).isoformat())

        # 1. Laboratory Observations: HbA1c
        if "hba1c" in row and row["hba1c"] is not None and not pd.isna(row["hba1c"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "LAB_HBA1C",
                        "timestamp": ts_str,
                        "value": row["hba1c"],
                        "unit": "%",
                    },
                )
            )

        # 2. Fasting Blood Glucose
        if "fpg" in row and row["fpg"] is not None and not pd.isna(row["fpg"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "LAB_FPG",
                        "timestamp": ts_str,
                        "value": row["fpg"],
                        "unit": "mg/dL",
                    },
                )
            )

        # 3. Post-Prandial Glucose
        if "ppg" in row and row["ppg"] is not None and not pd.isna(row["ppg"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "LAB_PPG",
                        "timestamp": ts_str,
                        "value": row["ppg"],
                        "unit": "mg/dL",
                    },
                )
            )

        # 4. Serum Creatinine
        if "creatinine" in row and row["creatinine"] is not None and not pd.isna(row["creatinine"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "LAB_CREATININE",
                        "timestamp": ts_str,
                        "value": row["creatinine"],
                        "unit": "mg/dL",
                    },
                )
            )

        # 5. Blood Pressure (Systolic / Diastolic)
        if "systolic_bp" in row and row["systolic_bp"] is not None and not pd.isna(row["systolic_bp"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "BP_SYSTOLIC",
                        "timestamp": ts_str,
                        "value": row["systolic_bp"],
                        "unit": "mmHg",
                    },
                )
            )

        if "diastolic_bp" in row and row["diastolic_bp"] is not None and not pd.isna(row["diastolic_bp"]):
            records.append(
                RawRecord(
                    source_system=self.source_system,
                    source_file=source_file,
                    source_row_index=row_idx,
                    patient_identifier=pat_id,
                    raw_payload={
                        "type": "OBSERVATION",
                        "observation_type": "BP_DIASTOLIC",
                        "timestamp": ts_str,
                        "value": row["diastolic_bp"],
                        "unit": "mmHg",
                    },
                )
            )

        # 6. Medication Prescriptions (Enforces Tier 1: Prescription)
        meds = row.get("prescribed_medications") or row.get("medications")
        if isinstance(meds, list):
            for med in meds:
                med_name = str(med.get("name", "")).lower().strip()
                cui = self.RXNORM_MAP.get(med_name)
                records.append(
                    RawRecord(
                        source_system=self.source_system,
                        source_file=source_file,
                        source_row_index=row_idx,
                        patient_identifier=pat_id,
                        raw_payload={
                            "type": "MEDICATION",
                            "medication_name": med_name.capitalize(),
                            "rxnorm_cui": cui,
                            "medication_tier": MedicationTier.TIER_1_PRESCRIPTION.value,
                            "timestamp": ts_str,
                            "dose": med.get("dose", "500"),
                            "dose_unit": med.get("unit", "mg"),
                            "frequency": med.get("frequency", "BID"),
                        },
                    )
                )
        elif isinstance(meds, str) and meds:
            # Handle comma or semicolon separated list
            for med_str in meds.replace(";", ",").split(","):
                m_clean = med_str.strip().lower()
                if not m_clean:
                    continue
                cui = self.RXNORM_MAP.get(m_clean)
                records.append(
                    RawRecord(
                        source_system=self.source_system,
                        source_file=source_file,
                        source_row_index=row_idx,
                        patient_identifier=pat_id,
                        raw_payload={
                            "type": "MEDICATION",
                            "medication_name": m_clean.capitalize(),
                            "rxnorm_cui": cui,
                            "medication_tier": MedicationTier.TIER_1_PRESCRIPTION.value,
                            "timestamp": ts_str,
                            "dose": "500",
                            "dose_unit": "mg",
                            "frequency": "QD",
                        },
                    )
                )

        return records

    def parse_dataframe(
        self,
        df: pd.DataFrame,
        source_file: str,
    ) -> List[RawRecord]:
        """Converts an EHR DataFrame into a flattened stream of RawRecord objects."""
        all_records: List[RawRecord] = []
        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            all_records.extend(self.parse_outpatient_row(row_dict, source_file, int(idx)))
        return all_records
