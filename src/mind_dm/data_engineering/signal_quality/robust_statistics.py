"""MIND-DM: Robust Rolling Statistics & Hampel Screener.

Implements non-parametric median and MAD estimators robust to irregular spacing
and extreme physiological excursions.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord


class RobustStatisticsDetector:
    """Hampel identifier and rolling MAD screener for irregular biosignals."""

    def __init__(
        self,
        window_points: int = 7,
        sigma_threshold: float = 3.5,
        mad_scale_factor: float = 1.4826,
        min_absolute_deviation_mg_dl: float = 15.0,
    ) -> None:
        self.window_points = window_points
        self.sigma_threshold = sigma_threshold
        self.mad_scale_factor = mad_scale_factor
        self.min_abs_deviation = min_absolute_deviation_mg_dl

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> Tuple[np.ndarray, np.ndarray, List[ArtefactEvidenceRecord]]:
        """Screen observations using rolling Hampel identifier.
        
        Returns:
            Tuple of:
                - rolling_medians: Array of rolling median estimates
                - rolling_mads: Array of rolling MAD estimates
                - evidence_records: List of ArtefactEvidenceRecord for flagged candidates
        """
        n = len(values)
        medians = np.full(n, np.nan, dtype=np.float64)
        mads = np.full(n, np.nan, dtype=np.float64)
        records: List[ArtefactEvidenceRecord] = []

        if n < 3:
            return medians, mads, records

        dt_series = pd.Series(pd.to_datetime(timestamps))
        half_win = self.window_points // 2

        for i in range(n):
            start_idx = max(0, i - half_win)
            end_idx = min(n, i + half_win + 1)
            window_vals = values[start_idx:end_idx]
            valid_vals = window_vals[~np.isnan(window_vals)]

            if len(valid_vals) < 3:
                continue

            med = float(np.median(valid_vals))
            mad = float(np.median(np.abs(valid_vals - med)))
            medians[i] = med
            mads[i] = mad

            scale = self.mad_scale_factor * mad
            if scale < 1e-4:
                # Virtually zero variance in window: avoid division by zero
                scale = 1.0

            deviation = abs(values[i] - med)
            z_robust = deviation / scale

            if z_robust >= self.sigma_threshold and deviation >= self.min_abs_deviation:
                t_curr = dt_series.iloc[i]
                confidence = min(1.0, z_robust / (self.sigma_threshold * 2.0))
                category = (
                    ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE
                    if values[i] > med
                    else ArtefactCategory.CATEGORY_C_ISOLATED_DROP
                )

                record = ArtefactEvidenceRecord(
                    record_id=f"HAMPEL-{patient_key}-{i:06d}",
                    patient_key=patient_key,
                    dataset_id=dataset_id,
                    track_id=track_id,
                    start_timestamp=t_curr.isoformat(),
                    end_timestamp=t_curr.isoformat(),
                    artefact_category=category,
                    detection_method="RobustHampelDetector",
                    confidence_score=round(confidence, 4),
                    severity_magnitude=round(z_robust, 2),
                    unit="robust_z_score",
                    validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                    flag_reason=(
                        f"Observation {values[i]:.1f} mg/dL deviates by {z_robust:.2f} robust sigma "
                        f"from local median {med:.1f} mg/dL (threshold: {self.sigma_threshold:.1f})"
                    ),
                    supporting_evidence={
                        "raw_value": float(values[i]),
                        "local_median": float(med),
                        "local_mad": float(mad),
                        "robust_scale": float(scale),
                        "robust_z_score": float(z_robust),
                    },
                    requires_clinical_review=True,
                    is_true_extreme_protected=True,
                )
                records.append(record)

        return medians, mads, records
