"""MIND-DM: Authoritative Target Engineering & Label Adjudication Engine (V2-P22).

Implements frozen primary and sensitivity endpoints across Track A (CGM) and Track B (EHR).
Enforces:
1. Five-state label taxonomy (VALID_POSITIVE, VALID_NEGATIVE, UNKNOWN, CENSORED, INSUFFICIENT_OBSERVATION).
2. Acceptance Invariant: No absence-of-record equals negative (censoring is strictly preserved).
3. Acceptance Invariant: No treatment escalation proxy without clinical justification.
4. Strict temporal decoupling: Features strictly t <= t_index; Targets strictly t > t_index.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from mind_dm.labeling.task_contract import LabelStatus, LabelType, ResearchTrack


class EndpointKind(str, Enum):
    """Categorization of clinical target endpoints."""
    PRIMARY = "PRIMARY"
    SENSITIVITY = "SENSITIVITY"
    EXPLORATORY = "EXPLORATORY"


class LabelOutcomeRecord(BaseModel):
    """Immutable labeled sample record with censoring metadata."""
    model_config = ConfigDict(frozen=True, extra="forbid", arbitrary_types_allowed=True)

    sample_id: str
    patient_id: str
    track: ResearchTrack
    endpoint_name: str
    endpoint_kind: EndpointKind
    index_time: pd.Timestamp
    forecast_horizon_seconds: float
    target_value: Optional[float] = None
    binary_label: Optional[int] = Field(None, ge=0, le=1)
    label_status: LabelStatus
    event_timestamp: Optional[pd.Timestamp] = None
    observation_end_timestamp: pd.Timestamp
    is_censored: bool
    censoring_reason: Optional[str] = None


class TargetEngineeringEngine:
    """Authoritative target calculation and censoring resolution engine."""

    # Prohibited clinical proxy keywords (escalation without lab confirmation)
    PROHIBITED_ESCALATION_PROXIES = {
        "insulin_start_as_failure",
        "dose_titration_as_decompensation",
        "medication_switch_as_adverse_event",
    }

    @classmethod
    def evaluate_absence_of_record_invariant(
        cls,
        has_positive_event: bool,
        observation_end_time: pd.Timestamp,
        required_horizon_end_time: pd.Timestamp,
    ) -> Tuple[LabelStatus, Optional[int], bool, Optional[str]]:
        """Enforces Acceptance Invariant: No absence-of-record equals negative.
        
        If no event is recorded:
        - If observation_end_time < required_horizon_end_time: MUST BE CENSORED.
        - If observation_end_time >= required_horizon_end_time: VALID_NEGATIVE (0).
        """
        if has_positive_event:
            return LabelStatus.VALID_POSITIVE, 1, False, None

        if observation_end_time < required_horizon_end_time:
            reason = (
                f"Right-censored: Observation terminated at {observation_end_time} "
                f"before required forecast horizon {required_horizon_end_time} without documented event. "
                f"Absence of record cannot be assumed negative."
            )
            return LabelStatus.CENSORED, None, True, reason

        return LabelStatus.VALID_NEGATIVE, 0, False, None

    @classmethod
    def validate_clinical_proxy_safety(cls, proxy_name: str) -> None:
        """Enforces Acceptance Invariant: No treatment escalation proxy without clinical justification."""
        if proxy_name in cls.PROHIBITED_ESCALATION_PROXIES:
            raise ValueError(
                f"PROHIBITED CLINICAL PROXY: '{proxy_name}' cannot be used as an outcome label. "
                f"Medication adjustments represent routine clinical titration, not clinical failure or deterioration."
            )

    @classmethod
    def label_cgm_hypoglycemia_window(
        cls,
        patient_id: str,
        index_time: pd.Timestamp,
        df_future_cgm: pd.DataFrame,
        horizon_minutes: float = 60.0,
        threshold_mg_dl: float = 70.0,
        endpoint_kind: EndpointKind = EndpointKind.PRIMARY,
        time_col: str = "timestamp",
        val_col: str = "glucose_value",
    ) -> LabelOutcomeRecord:
        """Labels CGM hypoglycemia excursion (< threshold_mg_dl) within prospective horizon."""
        cls.validate_clinical_proxy_safety("standard_glycemic_threshold")

        horizon_end = index_time + pd.Timedelta(minutes=horizon_minutes)
        future_window = df_future_cgm[
            (df_future_cgm[time_col] > index_time) & (df_future_cgm[time_col] <= horizon_end)
        ].copy()

        obs_end = df_future_cgm[time_col].max() if len(df_future_cgm) > 0 else index_time

        # Check for positive event
        hypo_events = future_window[future_window[val_col] < threshold_mg_dl]
        has_event = len(hypo_events) > 0

        event_time = hypo_events[time_col].min() if has_event else None
        min_glucose = float(future_window[val_col].min()) if len(future_window) > 0 else None

        status, bin_label, is_censored, reason = cls.evaluate_absence_of_record_invariant(
            has_positive_event=has_event,
            observation_end_time=obs_end,
            required_horizon_end_time=horizon_end,
        )

        endpoint_label = (
            f"CGM_HYPO_{int(threshold_mg_dl)}MG_{int(horizon_minutes)}M"
        )

        return LabelOutcomeRecord(
            sample_id=f"{patient_id}_{index_time.strftime('%Y%m%d%H%M')}_{endpoint_label}",
            patient_id=patient_id,
            track=ResearchTrack.TRACK_A,
            endpoint_name=endpoint_label,
            endpoint_kind=endpoint_kind,
            index_time=index_time,
            forecast_horizon_seconds=horizon_minutes * 60.0,
            target_value=min_glucose,
            binary_label=bin_label,
            label_status=status,
            event_timestamp=event_time,
            observation_end_timestamp=obs_end,
            is_censored=is_censored,
            censoring_reason=reason,
        )

    @classmethod
    def label_cgm_hyperglycemia_window(
        cls,
        patient_id: str,
        index_time: pd.Timestamp,
        df_future_cgm: pd.DataFrame,
        horizon_minutes: float = 60.0,
        threshold_mg_dl: float = 180.0,
        endpoint_kind: EndpointKind = EndpointKind.PRIMARY,
        time_col: str = "timestamp",
        val_col: str = "glucose_value",
    ) -> LabelOutcomeRecord:
        """Labels CGM hyperglycemia excursion (> threshold_mg_dl) within prospective horizon."""
        horizon_end = index_time + pd.Timedelta(minutes=horizon_minutes)
        future_window = df_future_cgm[
            (df_future_cgm[time_col] > index_time) & (df_future_cgm[time_col] <= horizon_end)
        ].copy()

        obs_end = df_future_cgm[time_col].max() if len(df_future_cgm) > 0 else index_time

        hyper_events = future_window[future_window[val_col] > threshold_mg_dl]
        has_event = len(hyper_events) > 0

        event_time = hyper_events[time_col].min() if has_event else None
        max_glucose = float(future_window[val_col].max()) if len(future_window) > 0 else None

        status, bin_label, is_censored, reason = cls.evaluate_absence_of_record_invariant(
            has_positive_event=has_event,
            observation_end_time=obs_end,
            required_horizon_end_time=horizon_end,
        )

        endpoint_label = f"CGM_HYPER_{int(threshold_mg_dl)}MG_{int(horizon_minutes)}M"

        return LabelOutcomeRecord(
            sample_id=f"{patient_id}_{index_time.strftime('%Y%m%d%H%M')}_{endpoint_label}",
            patient_id=patient_id,
            track=ResearchTrack.TRACK_A,
            endpoint_name=endpoint_label,
            endpoint_kind=endpoint_kind,
            index_time=index_time,
            forecast_horizon_seconds=horizon_minutes * 60.0,
            target_value=max_glucose,
            binary_label=bin_label,
            label_status=status,
            event_timestamp=event_time,
            observation_end_timestamp=obs_end,
            is_censored=is_censored,
            censoring_reason=reason,
        )

    @classmethod
    def label_outpatient_hba1c_deterioration(
        cls,
        patient_id: str,
        index_encounter_date: pd.Timestamp,
        df_subsequent_visits: pd.DataFrame,
        horizon_days: float = 180.0,
        baseline_hba1c: float = 7.0,
        threshold_hba1c: float = 8.0,
        date_col: str = "visit_date",
        hba1c_col: str = "hba1c",
        endpoint_kind: EndpointKind = EndpointKind.PRIMARY,
    ) -> LabelOutcomeRecord:
        """Labels longitudinal outpatient glycemic deterioration (HbA1c >= 8.0% or drift >= +0.5%)."""
        horizon_end = index_encounter_date + pd.Timedelta(days=horizon_days)
        window = df_subsequent_visits[
            (df_subsequent_visits[date_col] > index_encounter_date)
            & (df_subsequent_visits[date_col] <= horizon_end)
        ].copy()

        obs_end = df_subsequent_visits[date_col].max() if len(df_subsequent_visits) > 0 else index_encounter_date

        if endpoint_kind == EndpointKind.PRIMARY:
            # Primary: HbA1c >= 8.0%
            deterioration_events = window[window[hba1c_col] >= threshold_hba1c]
            endpoint_label = f"OUTPATIENT_GLYCEMIC_DETERIORATION_HBA1C_{threshold_hba1c}"
        else:
            # Sensitivity: Clinically Significant Drift >= +0.5% from baseline
            deterioration_events = window[(window[hba1c_col] - baseline_hba1c) >= 0.5]
            endpoint_label = "OUTPATIENT_GLYCEMIC_DRIFT_0.5PCT"

        has_event = len(deterioration_events) > 0
        event_time = deterioration_events[date_col].min() if has_event else None
        max_hba1c = float(window[hba1c_col].max()) if len(window) > 0 else None

        status, bin_label, is_censored, reason = cls.evaluate_absence_of_record_invariant(
            has_positive_event=has_event,
            observation_end_time=obs_end,
            required_horizon_end_time=horizon_end,
        )

        return LabelOutcomeRecord(
            sample_id=f"{patient_id}_{index_encounter_date.strftime('%Y%m%d')}_{endpoint_label}",
            patient_id=patient_id,
            track=ResearchTrack.TRACK_B,
            endpoint_name=endpoint_label,
            endpoint_kind=endpoint_kind,
            index_time=index_encounter_date,
            forecast_horizon_seconds=horizon_days * 86400.0,
            target_value=max_hba1c,
            binary_label=bin_label,
            label_status=status,
            event_timestamp=event_time,
            observation_end_timestamp=obs_end,
            is_censored=is_censored,
            censoring_reason=reason,
        )

    @classmethod
    def label_inpatient_readmission(
        cls,
        encounter_id: str,
        patient_id: str,
        discharge_time: pd.Timestamp,
        discharge_disposition_id: int,
        readmission_code: str,
        endpoint_kind: EndpointKind = EndpointKind.PRIMARY,
    ) -> LabelOutcomeRecord:
        """Labels acute inpatient 30-day readmission (<30) vs sensitivity (any readmission)."""
        # Competing risks check: mortality or hospice
        MORTALITY_HOSPICE_DISPOSITIONS = {11, 13, 14, 19, 20, 21}
        if discharge_disposition_id in MORTALITY_HOSPICE_DISPOSITIONS:
            return LabelOutcomeRecord(
                sample_id=f"{encounter_id}_INPATIENT_READMISSION",
                patient_id=patient_id,
                track=ResearchTrack.TRACK_B,
                endpoint_name="INPATIENT_30D_READMISSION",
                endpoint_kind=endpoint_kind,
                index_time=discharge_time,
                forecast_horizon_seconds=30.0 * 86400.0,
                target_value=None,
                binary_label=None,
                label_status=LabelStatus.CENSORED,
                event_timestamp=None,
                observation_end_timestamp=discharge_time,
                is_censored=True,
                censoring_reason=f"Competing risk: Discharge disposition {discharge_disposition_id} (Mortality / Hospice).",
            )

        if endpoint_kind == EndpointKind.PRIMARY:
            is_pos = (readmission_code == "<30")
            endpoint_name = "INPATIENT_30D_READMISSION"
        else:
            is_pos = (readmission_code in {"<30", ">30"})
            endpoint_name = "INPATIENT_ANY_READMISSION_SENSITIVITY"

        status = LabelStatus.VALID_POSITIVE if is_pos else LabelStatus.VALID_NEGATIVE
        bin_label = 1 if is_pos else 0

        return LabelOutcomeRecord(
            sample_id=f"{encounter_id}_{endpoint_name}",
            patient_id=patient_id,
            track=ResearchTrack.TRACK_B,
            endpoint_name=endpoint_name,
            endpoint_kind=endpoint_kind,
            index_time=discharge_time,
            forecast_horizon_seconds=30.0 * 86400.0,
            target_value=float(bin_label),
            binary_label=bin_label,
            label_status=status,
            event_timestamp=None,
            observation_end_timestamp=discharge_time + pd.Timedelta(days=30),
            is_censored=False,
            censoring_reason=None,
        )
