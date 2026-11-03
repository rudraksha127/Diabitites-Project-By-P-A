"""MIND-DM: Raw Event Stream & Asynchronous Clinical Token Representation Module.

Builds Representation A (Raw Continuous Event Streams) and Representation D
(Asynchronous Sparse EHR Tokens) preserving exact clinical action boundaries.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd

from mind_dm.data_engineering.canonical_schemas import EventType


class EventStreamBuilder:
    """Constructs auditable event streams and asynchronous clinical token sequences."""

    @staticmethod
    def build_representation_a_raw_stream(
        df_events: pd.DataFrame,
        time_col: str = "event_time",
        variable_col: str = "source_dataset_id",
        value_col: str = "glucose_canonical_value",
        quality_col: str = "data_quality_status",
    ) -> List[Dict[str, Any]]:
        """Construct Representation A: Raw event stream preserving exact observed metadata."""
        stream: List[Dict[str, Any]] = []
        for idx, row in df_events.iterrows():
            stream.append({
                "stream_index": idx,
                "event_id": row.get("event_id", f"EVT-{idx}"),
                "patient_key": row.get("patient_key"),
                "event_time": pd.to_datetime(row[time_col]).isoformat(),
                "variable_name": row.get(variable_col, "glucose"),
                "observed_value": row.get(value_col),
                "quality_status": row.get(quality_col, "VALID_OBSERVED"),
                "provenance_ref": row.get("provenance_reference"),
            })
        return stream

    @staticmethod
    def build_representation_d_clinical_tokens(
        encounters_df: pd.DataFrame,
        medications_df: Optional[pd.DataFrame] = None,
        patient_key: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Construct Representation D: Chronological token sequence for longitudinal EHR and medications.
        
        Strictly differentiates:
            - Encounter episodes (admit, discharge, length of stay)
            - Laboratory observations (A1C, glucose serum)
            - Regimen change events (titration status: Up, Down, Steady)
        """
        tokens: List[Dict[str, Any]] = []

        enc_sub = encounters_df if patient_key is None else encounters_df[encounters_df["patient_key"] == patient_key]

        for _, enc in enc_sub.iterrows():
            enc_id = enc["encounter_id"]
            pat = enc["patient_key"]
            admit_t = pd.to_datetime(enc["admit_time"])
            discharge_t = pd.to_datetime(enc["discharge_time"])

            # Token 1: Encounter Admission Token
            tokens.append({
                "token_type": "ENCOUNTER_ADMISSION",
                "patient_key": pat,
                "encounter_id": enc_id,
                "timestamp": admit_t.isoformat(),
                "event_concept": "HOSPITAL_ADMISSION",
                "admission_type_id": enc.get("admission_type_id"),
                "admission_source_id": enc.get("admission_source_id"),
            })

            # Token 2: Laboratory Result Tokens (if observed)
            a1c = enc.get("a1c_result")
            if a1c is not None and not pd.isna(a1c) and str(a1c).lower() not in ["none", "nan", ""]:
                tokens.append({
                    "token_type": "LABORATORY_OBSERVATION",
                    "patient_key": pat,
                    "encounter_id": enc_id,
                    "timestamp": discharge_t.isoformat(),
                    "event_concept": "GLYCATED_HEMOGLOBIN_A1C",
                    "result_value": str(a1c),
                })

            glu = enc.get("max_glu_serum")
            if glu is not None and not pd.isna(glu) and str(glu).lower() not in ["none", "nan", ""]:
                tokens.append({
                    "token_type": "LABORATORY_OBSERVATION",
                    "patient_key": pat,
                    "encounter_id": enc_id,
                    "timestamp": discharge_t.isoformat(),
                    "event_concept": "MAX_GLUCOSE_SERUM",
                    "result_value": str(glu),
                })

            # Token 3: Encounter Discharge Token
            tokens.append({
                "token_type": "ENCOUNTER_DISCHARGE",
                "patient_key": pat,
                "encounter_id": enc_id,
                "timestamp": discharge_t.isoformat(),
                "event_concept": "HOSPITAL_DISCHARGE",
                "length_of_stay_days": float(enc.get("length_of_stay_days", 1.0)),
                "discharge_disposition_id": enc.get("discharge_disposition_id"),
                "readmitted_30d": enc.get("readmission_30d_binary", 0),
            })

        # Append Medication Regimen Change Tokens if provided
        if medications_df is not None:
            med_sub = medications_df if patient_key is None else medications_df[medications_df["patient_key"] == patient_key]
            for _, med in med_sub.iterrows():
                tokens.append({
                    "token_type": "REGIMEN_CHANGE_EVENT",
                    "patient_key": med["patient_key"],
                    "encounter_id": med["encounter_id"],
                    "timestamp": pd.to_datetime(med["event_time"]).isoformat(),
                    "event_concept": med["medication_concept"],
                    "change_type": med["change_type"],
                    "regimen_status": med["regimen_status"],
                })

        # Deterministic chronological sort
        def token_sort_key(item: Dict[str, Any]) -> Tuple[datetime, str]:
            return pd.to_datetime(item["timestamp"]), item.get("encounter_id", "")

        return sorted(tokens, key=token_sort_key)
