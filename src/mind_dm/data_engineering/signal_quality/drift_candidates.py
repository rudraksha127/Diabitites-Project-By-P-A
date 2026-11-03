"""MIND-DM: Sensor Baseline Drift Screener.

Monitors multi-day baseline shifts across continuous wear sessions
without conflating genuine metabolic trends with sensor deterioration.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord


class SensorDriftDetector:
    """Evaluates multi-day baseline trends across extended monitoring sessions."""

    def __init__(
        self,
        min_monitoring_hours: float = 48.0,
        daily_baseline_shift_mg_dl: float = 25.0,
    ) -> None:
        self.min_hours = min_monitoring_hours
        self.daily_shift_threshold = daily_baseline_shift_mg_dl

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> List[ArtefactEvidenceRecord]:
        """Screen long multi-day sessions for monotonic baseline drift."""
        n = len(values)
        records: List[ArtefactEvidenceRecord] = []
        if n < 96:  # Less than 24 hours of 15-min points
            return records

        dt_series = pd.Series(pd.to_datetime(timestamps))
        total_hours = (dt_series.iloc[-1] - dt_series.iloc[0]).total_seconds() / 3600.0

        if total_hours < self.min_hours:
            return records

        # Group by 24-hour day blocks
        df_temp = pd.DataFrame({"t": dt_series, "v": values})
        df_temp["day_idx"] = (df_temp["t"] - df_temp["t"].iloc[0]).dt.total_seconds() // 86400

        daily_medians = df_temp.groupby("day_idx")["v"].median()
        if len(daily_medians) < 3:
            return records

        days = np.array(daily_medians.index, dtype=np.float64)
        meds = np.array(daily_medians.values, dtype=np.float64)

        # Linear regression on daily medians
        slope, intercept = np.polyfit(days, meds, deg=1)

        # Monotonic shift per day
        if abs(slope) >= self.daily_shift_threshold:
            confidence = min(1.0, abs(slope) / (self.daily_shift_threshold * 1.5))
            total_shift = slope * (days[-1] - days[0])

            record = ArtefactEvidenceRecord(
                record_id=f"DRIFT-{patient_key}-0001",
                patient_key=patient_key,
                dataset_id=dataset_id,
                track_id=track_id,
                start_timestamp=dt_series.iloc[0].isoformat(),
                end_timestamp=dt_series.iloc[-1].isoformat(),
                artefact_category=ArtefactCategory.CATEGORY_F_SENSOR_DRIFT,
                detection_method="SensorDriftDetector",
                confidence_score=round(confidence, 4),
                severity_magnitude=round(slope, 2),
                unit="mg/dL/day",
                validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                flag_reason=(
                    f"Monotonic baseline drift of {slope:+.1f} mg/dL/day detected over "
                    f"{total_hours:.1f} hours (cumulative estimated shift: {total_shift:+.1f} mg/dL). "
                    f"Threshold: {self.daily_shift_threshold:.1f} mg/dL/day."
                ),
                supporting_evidence={
                    "slope_mg_dl_per_day": float(slope),
                    "total_monitoring_hours": float(total_hours),
                    "days_evaluated": int(len(days)),
                    "daily_medians": [float(m) for m in meds],
                },
                requires_clinical_review=True,
                is_true_extreme_protected=True,
            )
            records.append(record)

        return records
