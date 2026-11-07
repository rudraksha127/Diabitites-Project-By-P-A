"""MIND-DM: Continuous Glucose Monitoring (CGM) Ingestion Adapter.

Converts Track A CGM raw sensor telemetry (e.g. Shanghai T2DM dataset, Abbott FreeStyle Libre,
Dexcom G6/G7) into standardized RawRecord payloads ready for the Canonical Event Pipeline.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from mind_dm.data.ingestion.models import RawRecord


class CGMAdapter:
    """Adapter for ingesting CGM telemetry streams and epoch tables."""

    def __init__(self, source_system: str = "SHANGHAI_CGM_TELEMETRY") -> None:
        self.source_system = source_system

    def parse_dataframe(
        self,
        df: pd.DataFrame,
        source_file: str,
        patient_id_col: str = "patient_id",
        time_col: str = "timestamp",
        glucose_col: str = "glucose",
        unit: str = "mmol/L",
    ) -> List[RawRecord]:
        """Converts a pandas DataFrame of CGM readings into RawRecord objects."""
        raw_records: List[RawRecord] = []

        for idx, row in df.iterrows():
            pat_id = str(row.get(patient_id_col, f"PAT_{idx}"))
            ts_val = row.get(time_col)
            ts_str = str(ts_val) if ts_val is not None and not pd.isna(ts_val) else ""
            glu_val = row.get(glucose_col)

            payload: Dict[str, Any] = {
                "type": "OBSERVATION",
                "observation_type": "CGM_GLUCOSE",
                "timestamp": ts_str,
                "value": glu_val if not pd.isna(glu_val) else None,
                "unit": unit,
            }

            # Capture optional discrete meal or insulin bolus metadata if present
            if "bolus" in row and not pd.isna(row["bolus"]):
                payload["bolus_dose"] = float(row["bolus"])
            if "meal" in row and not pd.isna(row["meal"]):
                payload["meal_event"] = str(row["meal"])

            record = RawRecord(
                source_system=self.source_system,
                source_file=source_file,
                source_row_index=int(idx),
                patient_identifier=pat_id,
                raw_payload=payload,
            )
            raw_records.append(record)

        return raw_records

    def parse_csv(
        self,
        file_path: Path,
        patient_id_col: str = "patient_id",
        time_col: str = "timestamp",
        glucose_col: str = "glucose",
        unit: str = "mmol/L",
    ) -> List[RawRecord]:
        """Reads CSV file and parses to RawRecord stream."""
        df = pd.read_csv(file_path)
        return self.parse_dataframe(
            df=df,
            source_file=file_path.name,
            patient_id_col=patient_id_col,
            time_col=time_col,
            glucose_col=glucose_col,
            unit=unit,
        )
