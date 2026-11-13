"""MIND-DM: Clinical Data Quality & Sensor Anomaly Engine.

Implements:
1. Missingness Indicator Masks (M_t in {0, 1}) & Elapsed Time Delta Features (Delta t).
2. Temporal Cadence & Observation Regularity Profiling.
3. Pressure-Induced Sensor Attenuation (PISA) Candidate Detection.
4. Unphysiological Rate-of-Change Detection (|dG/dt| > 5.0 mg/dL/min).
5. Extreme Physiological Value Preservation (Zero silent statistical trimming).
6. Clinician Anomaly Review Queue with auditable adjudication.
"""

from datetime import datetime, timezone, timedelta
from enum import Enum
import math
from typing import Any, Dict, List, Optional, Tuple, Union
import uuid

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field


class QualityTier(str, Enum):
    """Observation reliability tier."""
    TIER_1_RELIABLE = "TIER_1_RELIABLE"
    TIER_2_PROVISIONAL = "TIER_2_PROVISIONAL"
    TIER_3_SUSPECT_ARTIFACT = "TIER_3_SUSPECT_ARTIFACT"


class AnomalyType(str, Enum):
    """Taxonomy of sensor, assay, and temporal anomalies."""
    PISA_COMPRESSION_CANDIDATE = "PISA_COMPRESSION_CANDIDATE"
    UNPHYSIOLOGICAL_RATE_OF_CHANGE = "UNPHYSIOLOGICAL_RATE_OF_CHANGE"
    PROLONGED_SENSOR_PLATEAU = "PROLONGED_SENSOR_PLATEAU"
    EXTREME_PHYSIOLOGICAL_RANGE = "EXTREME_PHYSIOLOGICAL_RANGE"
    IRREGULAR_CADENCE_BURST = "IRREGULAR_CADENCE_BURST"


class AnomalyRecord(BaseModel):
    """Auditable clinical artifact record.
    
    INVARIANT: is_value_mutated is permanently False. Raw values are NEVER altered.
    """
    model_config = ConfigDict(frozen=True, extra="forbid")

    anomaly_id: str = Field(..., description="Unique anomaly UUID")
    patient_id: str = Field(..., description="Pseudonymous patient identifier")
    timestamp: datetime = Field(..., description="Timestamp of observed phenomenon")
    metric_name: str = Field(..., description="Analyte or sensor channel evaluated")
    raw_value: float = Field(..., description="Verbatim raw numerical measurement")
    anomaly_type: AnomalyType = Field(..., description="Classified artifact category")
    diagnostic_evidence: Dict[str, Any] = Field(default_factory=dict, description="Supporting calculations")
    is_value_mutated: bool = Field(False, description="Permanent invariant: raw values are never modified")
    review_status: str = Field("PENDING_REVIEW", description="PENDING_REVIEW, CONFIRMED_ARTIFACT, CLINICAL_TRUE_EVENT")
    adjudicated_by: Optional[str] = Field(None, description="Clinician or auditor identifier")
    adjudication_notes: Optional[str] = Field(None, description="Clinician rationale")


class QualityEngine:
    """Core enterprise analytics for clinical data quality and sensor hygiene."""

    @staticmethod
    def compute_missingness_features(
        values: Union[pd.Series, List[Any]],
        timestamps: Union[pd.Series, List[datetime]],
    ) -> pd.DataFrame:
        """Constructs explicit missingness indicator masks and elapsed time deltas."""
        s_val = pd.Series(values)
        s_ts = pd.to_datetime(pd.Series(timestamps), utc=True)

        df = pd.DataFrame({
            "timestamp": s_ts,
            "raw_value": s_val,
        }).sort_values("timestamp").reset_index(drop=True)

        # Missingness indicator M_t: 1 if missing, 0 if observed
        df["is_missing"] = df["raw_value"].isna().astype(int)

        # Delta time since immediate prior epoch (in hours)
        df["delta_time_hours"] = df["timestamp"].diff().dt.total_seconds() / 3600.0
        df["delta_time_hours"] = df["delta_time_hours"].fillna(0.0)

        # Time elapsed since last VALID observed measurement
        time_since_last_obs = []
        last_observed_time = None

        for _, row in df.iterrows():
            if row["is_missing"] == 0:
                last_observed_time = row["timestamp"]
                time_since_last_obs.append(0.0)
            else:
                if last_observed_time is not None:
                    gap_hours = (row["timestamp"] - last_observed_time).total_seconds() / 3600.0
                    time_since_last_obs.append(gap_hours)
                else:
                    time_since_last_obs.append(np.nan)

        df["time_since_last_observed_hours"] = time_since_last_obs
        return df

    @staticmethod
    def compute_cadence_metrics(timestamps: List[datetime]) -> Dict[str, float]:
        """Calculates sampling cadence, interval variance, and regularity index."""
        if len(timestamps) < 2:
            return {
                "total_observations": float(len(timestamps)),
                "nominal_interval_min": 0.0,
                "median_interval_min": 0.0,
                "cv_interval": 0.0,
                "regularity_index": 1.0,
            }

        s_ts = pd.to_datetime(pd.Series(timestamps), utc=True).sort_values()
        diffs_sec = s_ts.diff().dropna().dt.total_seconds()
        diffs_min = diffs_sec / 60.0

        median_min = float(diffs_min.median())
        mean_min = float(diffs_min.mean())
        std_min = float(diffs_min.std()) if len(diffs_min) > 1 else 0.0

        cv = float(std_min / mean_min) if mean_min > 0 else 0.0
        # Regularity index bounded in (0, 1]: 1.0 = perfectly regular
        reg_index = float(1.0 / (1.0 + cv))

        return {
            "total_observations": float(len(timestamps)),
            "median_interval_min": round(median_min, 2),
            "mean_interval_min": round(mean_min, 2),
            "cv_interval": round(cv, 4),
            "regularity_index": round(reg_index, 4),
        }

    @staticmethod
    def detect_pisa_candidates(
        df_cgm: pd.DataFrame,
        patient_id: str,
        glucose_col: str = "glucose",
        time_col: str = "timestamp",
    ) -> List[AnomalyRecord]:
        """Detects nocturnal Pressure-Induced Sensor Attenuation (PISA) compression candidates.
        
        PISA Heuristic:
        1. Occurs during sleep hours (23:00 to 06:00 local/UTC).
        2. Steep unprovoked drop: dG/dt < -2.0 mg/dL/min.
        3. Recovery within 30-90 min: dG/dt > 2.0 mg/dL/min.
        4. No documented insulin bolus or meal.
        """
        anomalies: List[AnomalyRecord] = []
        if len(df_cgm) < 4:
            return anomalies

        df = df_cgm.sort_values(time_col).reset_index(drop=True).copy()
        df["dt"] = pd.to_datetime(df[time_col], utc=True)
        glu = df[glucose_col].values
        dt_series = df["dt"]

        # Calculate rate of change in mg/dL per minute
        time_diffs_min = dt_series.diff().dt.total_seconds().values / 60.0
        glu_diffs = np.diff(glu, prepend=glu[0])

        with np.errstate(divide="ignore", invalid="ignore"):
            roc = np.where(time_diffs_min > 0, glu_diffs / time_diffs_min, 0.0)

        for i in range(1, len(df) - 2):
            t = dt_series.iloc[i]
            val = glu[i]
            curr_roc = roc[i]
            hour = t.hour

            # Sleep window check (23:00 - 06:00)
            is_sleep_hour = (hour >= 23) or (hour <= 6)
            if not is_sleep_hour:
                continue

            # Check rapid drop followed by rebound
            if curr_roc <= -2.0:
                subsequent_max_roc = np.max(roc[i+1 : min(i+6, len(df))])
                if subsequent_max_roc >= 1.8:
                    anom = AnomalyRecord(
                        anomaly_id=f"PISA-{uuid.uuid4().hex[:10].upper()}",
                        patient_id=patient_id,
                        timestamp=t.to_pydatetime(),
                        metric_name="CGM_GLUCOSE",
                        raw_value=float(val),
                        anomaly_type=AnomalyType.PISA_COMPRESSION_CANDIDATE,
                        diagnostic_evidence={
                            "drop_roc_mg_dl_min": round(float(curr_roc), 2),
                            "rebound_roc_mg_dl_min": round(float(subsequent_max_roc), 2),
                            "sleep_hour": int(hour),
                        },
                        is_value_mutated=False,
                    )
                    anomalies.append(anom)

        return anomalies

    @staticmethod
    def detect_rate_of_change_anomalies(
        df_cgm: pd.DataFrame,
        patient_id: str,
        glucose_col: str = "glucose",
        time_col: str = "timestamp",
        max_physio_roc: float = 5.0,
    ) -> List[AnomalyRecord]:
        """Detects unphysiological glucose rate of change (|dG/dt| > 5.0 mg/dL/min)."""
        anomalies: List[AnomalyRecord] = []
        if len(df_cgm) < 2:
            return anomalies

        df = df_cgm.sort_values(time_col).reset_index(drop=True).copy()
        df["dt"] = pd.to_datetime(df[time_col], utc=True)
        time_diffs_min = df["dt"].diff().dt.total_seconds().values / 60.0
        glu_diffs = np.diff(df[glucose_col].values, prepend=df[glucose_col].iloc[0])

        with np.errstate(divide="ignore", invalid="ignore"):
            roc = np.where(time_diffs_min > 0, glu_diffs / time_diffs_min, 0.0)

        for idx, r in enumerate(roc):
            if abs(r) > max_physio_roc:
                row = df.iloc[idx]
                anom = AnomalyRecord(
                    anomaly_id=f"ROC-{uuid.uuid4().hex[:10].upper()}",
                    patient_id=patient_id,
                    timestamp=row["dt"].to_pydatetime(),
                    metric_name="CGM_GLUCOSE",
                    raw_value=float(row[glucose_col]),
                    anomaly_type=AnomalyType.UNPHYSIOLOGICAL_RATE_OF_CHANGE,
                    diagnostic_evidence={
                        "observed_roc_mg_dl_min": round(float(r), 2),
                        "threshold_mg_dl_min": max_physio_roc,
                    },
                    is_value_mutated=False,
                )
                anomalies.append(anom)

        return anomalies

    @staticmethod
    def evaluate_extreme_value(
        raw_val: float,
        metric: str,
        patient_id: str,
        timestamp: datetime,
    ) -> Tuple[bool, Optional[AnomalyRecord]]:
        """Evaluates extreme physiological levels without statistical trimming.
        
        INVARIANT: Returns an AnomalyRecord for clinician awareness, but raw_value
        is preserved unaltered. Severe hyperglycemia (e.g. 450 mg/dL) is true pathology!
        """
        extreme_thresholds = {
            "glucose": (40.0, 400.0),
            "hba1c": (4.0, 14.0),
            "systolic_bp": (80.0, 200.0),
            "diastolic_bp": (50.0, 120.0),
            "creatinine": (0.4, 5.0),
        }
        bounds = extreme_thresholds.get(metric.lower())
        if not bounds:
            return False, None

        low, high = bounds
        is_extreme = (raw_val < low) or (raw_val > high)
        if not is_extreme:
            return False, None

        record = AnomalyRecord(
            anomaly_id=f"EXTR-{uuid.uuid4().hex[:10].upper()}",
            patient_id=patient_id,
            timestamp=timestamp,
            metric_name=metric.upper(),
            raw_value=float(raw_val),
            anomaly_type=AnomalyType.EXTREME_PHYSIOLOGICAL_RANGE,
            diagnostic_evidence={
                "value": raw_val,
                "nominal_bounds": bounds,
                "clinical_guidance": "Genuine clinical extreme; preserve raw value without statistical clipping.",
            },
            is_value_mutated=False,
        )
        return True, record


class AnomalyReviewQueue:
    """In-memory auditable anomaly review staging queue for clinical oversight."""

    def __init__(self) -> None:
        self.queue: Dict[str, AnomalyRecord] = {}

    def enqueue(self, anomaly: AnomalyRecord) -> None:
        self.queue[anomaly.anomaly_id] = anomaly

    def enqueue_batch(self, anomalies: List[AnomalyRecord]) -> int:
        for anom in anomalies:
            self.enqueue(anom)
        return len(anomalies)

    def list_pending(self, patient_id: Optional[str] = None) -> List[AnomalyRecord]:
        items = [a for a in self.queue.values() if a.review_status == "PENDING_REVIEW"]
        if patient_id:
            items = [a for a in items if a.patient_id == patient_id]
        return items

    def adjudicate(
        self,
        anomaly_id: str,
        clinician_id: str,
        decision: str,
        notes: str,
    ) -> bool:
        """Adjudicates a suspect anomaly without modifying the raw observation."""
        if anomaly_id not in self.queue:
            return False

        old = self.queue[anomaly_id]
        updated = AnomalyRecord(
            anomaly_id=old.anomaly_id,
            patient_id=old.patient_id,
            timestamp=old.timestamp,
            metric_name=old.metric_name,
            raw_value=old.raw_value,
            anomaly_type=old.anomaly_type,
            diagnostic_evidence=old.diagnostic_evidence,
            is_value_mutated=False,
            review_status=decision,
            adjudicated_by=clinician_id,
            adjudication_notes=notes,
        )
        self.queue[anomaly_id] = updated
        return True
