"""MIND-DM: Rate-of-Change & Physiological Velocity Screener.

Quantifies glucose velocity, enforces physiological rate limits,
and distinguishes isolated spikes/drops from genuine rapid physiological trends.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord
from mind_dm.data_engineering.signal_quality.signal_descriptors import SignalDescriptorExtractor


class RateOfChangeDetector:
    """Detects isolated spikes, isolated drops, and non-physiological rate anomalies."""

    def __init__(
        self,
        warning_rate_mg_dl_per_min: float = 3.5,
        artefact_rate_mg_dl_per_min: float = 4.5,
        min_delta_seconds: float = 60.0,
    ) -> None:
        self.warning_rate = warning_rate_mg_dl_per_min
        self.artefact_rate = artefact_rate_mg_dl_per_min
        self.min_delta_sec = min_delta_seconds

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> Tuple[np.ndarray, List[ArtefactEvidenceRecord]]:
        """Screen observations for rate-of-change violations.
        
        Returns:
            Tuple of:
                - roc_array: Time-normalized rate of change (mg/dL/min)
                - evidence_records: List of ArtefactEvidenceRecord for flagged candidates
        """
        n = len(values)
        if n == 0:
            return np.array([]), []

        dt_series = pd.Series(pd.to_datetime(timestamps))
        roc = SignalDescriptorExtractor.calculate_time_normalized_rate_of_change(
            values, dt_series, time_unit="minutes"
        )
        records: List[ArtefactEvidenceRecord] = []

        for i in range(1, n):
            rate = roc[i]
            abs_rate = abs(rate)
            t_curr = dt_series.iloc[i]
            t_prev = dt_series.iloc[i - 1]
            elapsed_min = (t_curr - t_prev).total_seconds() / 60.0

            if elapsed_min <= 0:
                continue

            # Check if exceeds threshold
            if abs_rate >= self.warning_rate:
                # Investigate whether it is an isolated spike/drop or sustained physiological trend
                is_isolated = False
                category = ArtefactCategory.CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE

                if i < n - 1:
                    rate_next = roc[i + 1]
                    # Check reversal (opposite sign of comparable magnitude)
                    if (rate > 0 and rate_next < -self.warning_rate * 0.7) or (rate < 0 and rate_next > self.warning_rate * 0.7):
                        is_isolated = True

                if is_isolated:
                    if rate > 0:
                        category = ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE
                    else:
                        category = ArtefactCategory.CATEGORY_C_ISOLATED_DROP
                elif abs_rate >= self.artefact_rate:
                    # Very high rate without confirmed reversal: flag as unknown anomaly or potential artefact
                    category = (
                        ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE
                        if rate > 0
                        else ArtefactCategory.CATEGORY_C_ISOLATED_DROP
                    )
                else:
                    # Elevated rate but sustained: likely genuine physiological rapid excursion (e.g. meal or bolus)
                    category = ArtefactCategory.CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE

                confidence = min(1.0, abs_rate / (self.artefact_rate * 1.5))
                val_status = (
                    ValidationStatus.REJECTED_AS_PHYSIOLOGICAL
                    if category == ArtefactCategory.CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE
                    else ValidationStatus.UNVERIFIED_SUSPICION
                )

                record = ArtefactEvidenceRecord(
                    record_id=f"ROC-{patient_key}-{i:06d}",
                    patient_key=patient_key,
                    dataset_id=dataset_id,
                    track_id=track_id,
                    start_timestamp=t_prev.isoformat(),
                    end_timestamp=t_curr.isoformat(),
                    artefact_category=category,
                    detection_method="RateOfChangeDetector",
                    confidence_score=round(confidence, 4),
                    severity_magnitude=round(rate, 2),
                    unit="mg/dL/min",
                    validation_status=val_status,
                    flag_reason=(
                        f"Rate of change {rate:.2f} mg/dL/min exceeds physiological warning limit "
                        f"(threshold: {self.warning_rate:.1f} mg/dL/min) across {elapsed_min:.1f} minutes"
                    ),
                    supporting_evidence={
                        "glucose_prev": float(values[i - 1]),
                        "glucose_curr": float(values[i]),
                        "delta_glucose": float(values[i] - values[i - 1]),
                        "elapsed_minutes": float(elapsed_min),
                        "rate_of_change": float(rate),
                        "is_isolated_reversal": is_isolated,
                    },
                    requires_clinical_review=(val_status != ValidationStatus.REJECTED_AS_PHYSIOLOGICAL),
                    is_true_extreme_protected=True,
                )
                records.append(record)

        return roc, records
