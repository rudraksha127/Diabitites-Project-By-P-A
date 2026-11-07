"""MIND-DM: Unit & Integration Tests for Target Engineering & Adjudication (V2-P22).

Verifies:
1. 5-state label taxonomy (VALID_POSITIVE, VALID_NEGATIVE, UNKNOWN, CENSORED, INSUFFICIENT_OBSERVATION).
2. Acceptance Invariant: No absence-of-record equals negative.
3. Acceptance Invariant: Prohibition of treatment escalation proxies without clinical justification.
4. Primary and sensitivity endpoints across Track A and Track B.
5. Strict temporal anti-leakage boundary enforcement.
"""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.leakage_checks import LabelLeakageAuditor
from mind_dm.labeling.negative_label_validation import NegativeLabelValidator
from mind_dm.labeling.target_engine import (
    EndpointKind,
    LabelOutcomeRecord,
    TargetEngineeringEngine,
)
from mind_dm.labeling.task_contract import LabelStatus, ResearchTrack


class TestTargetEngineeringInvariants:
    """Verifies core regulatory and biostatistical invariants of V2-P22."""

    def test_absence_of_record_must_be_censored_not_negative(self):
        """Invariant: An observation ending before horizon without event MUST be CENSORED, never 0."""
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        required_horizon = pd.Timestamp("2026-01-01 13:00:00")  # 60m horizon

        # Case A: Observation ended early at 12:45 without event -> CENSORED
        early_obs_end = pd.Timestamp("2026-01-01 12:45:00")
        status_a, label_a, is_cens_a, reason_a = TargetEngineeringEngine.evaluate_absence_of_record_invariant(
            has_positive_event=False,
            observation_end_time=early_obs_end,
            required_horizon_end_time=required_horizon,
        )
        assert status_a == LabelStatus.CENSORED
        assert label_a is None  # Never assigned 0!
        assert is_cens_a is True
        assert "Right-censored" in reason_a

        # Case B: Observation continued through 13:15 without event -> VALID_NEGATIVE (0)
        full_obs_end = pd.Timestamp("2026-01-01 13:15:00")
        status_b, label_b, is_cens_b, reason_b = TargetEngineeringEngine.evaluate_absence_of_record_invariant(
            has_positive_event=False,
            observation_end_time=full_obs_end,
            required_horizon_end_time=required_horizon,
        )
        assert status_b == LabelStatus.VALID_NEGATIVE
        assert label_b == 0
        assert is_cens_b is False
        assert reason_b is None

        # Case C: Positive event occurred at 12:30 -> VALID_POSITIVE (1) regardless of early termination
        status_c, label_c, is_cens_c, _ = TargetEngineeringEngine.evaluate_absence_of_record_invariant(
            has_positive_event=True,
            observation_end_time=early_obs_end,
            required_horizon_end_time=required_horizon,
        )
        assert status_c == LabelStatus.VALID_POSITIVE
        assert label_c == 1
        assert is_cens_c is False

    def test_treatment_escalation_proxy_prohibition(self):
        """Invariant: Medication escalation proxies without lab confirmation are rejected."""
        with pytest.raises(ValueError, match="PROHIBITED CLINICAL PROXY"):
            TargetEngineeringEngine.validate_clinical_proxy_safety("insulin_start_as_failure")

        with pytest.raises(ValueError, match="PROHIBITED CLINICAL PROXY"):
            TargetEngineeringEngine.validate_clinical_proxy_safety("dose_titration_as_decompensation")

        # Allowed clinical endpoints do not raise
        TargetEngineeringEngine.validate_clinical_proxy_safety("verified_laboratory_hba1c")


class TestTrackALabeling:
    """Verifies Track A continuous glucose monitoring targets."""

    @pytest.fixture
    def cgm_telemetry_series(self) -> pd.DataFrame:
        times = pd.date_range("2026-01-01 08:00:00", periods=12, freq="15min")
        # Readings: 110, 105, 98, 85, 68 (<70), 52 (<54), 65, 80, 110, 195 (>180), 210, 175
        values = [110.0, 105.0, 98.0, 85.0, 68.0, 52.0, 65.0, 80.0, 110.0, 195.0, 210.0, 175.0]
        return pd.DataFrame({"timestamp": times, "glucose_value": values})

    def test_hypoglycemia_60m_primary_and_sensitivity_labeling(self, cgm_telemetry_series):
        # Index time at 08:30 (values[2] = 98.0). Horizon 60m is 08:30 to 09:30.
        # Window contains: 08:45 (85), 09:00 (68), 09:15 (52), 09:30 (65).
        idx_time = pd.Timestamp("2026-01-01 08:30:00")

        # 1. Primary Endpoint (<70 mg/dL)
        rec_primary = TargetEngineeringEngine.label_cgm_hypoglycemia_window(
            patient_id="PAT_001",
            index_time=idx_time,
            df_future_cgm=cgm_telemetry_series,
            horizon_minutes=60.0,
            threshold_mg_dl=70.0,
            endpoint_kind=EndpointKind.PRIMARY,
        )
        assert rec_primary.binary_label == 1
        assert rec_primary.label_status == LabelStatus.VALID_POSITIVE
        assert rec_primary.target_value == 52.0
        assert rec_primary.event_timestamp == pd.Timestamp("2026-01-01 09:00:00")
        assert rec_primary.endpoint_kind == EndpointKind.PRIMARY

        # 2. Sensitivity Endpoint (<54 mg/dL severe)
        rec_sens = TargetEngineeringEngine.label_cgm_hypoglycemia_window(
            patient_id="PAT_001",
            index_time=idx_time,
            df_future_cgm=cgm_telemetry_series,
            horizon_minutes=60.0,
            threshold_mg_dl=54.0,
            endpoint_kind=EndpointKind.SENSITIVITY,
        )
        assert rec_sens.binary_label == 1
        assert rec_sens.label_status == LabelStatus.VALID_POSITIVE
        assert rec_sens.event_timestamp == pd.Timestamp("2026-01-01 09:15:00")
        assert rec_sens.endpoint_kind == EndpointKind.SENSITIVITY

    def test_hyperglycemia_60m_labeling(self, cgm_telemetry_series):
        # Index time at 09:45 (values[7] = 80.0). Horizon 60m is 09:45 to 10:45.
        # Window contains: 10:00 (110), 10:15 (195 > 180), 10:30 (210 > 180), 10:45 (175).
        idx_time = pd.Timestamp("2026-01-01 09:45:00")

        rec = TargetEngineeringEngine.label_cgm_hyperglycemia_window(
            patient_id="PAT_001",
            index_time=idx_time,
            df_future_cgm=cgm_telemetry_series,
            horizon_minutes=60.0,
            threshold_mg_dl=180.0,
        )
        assert rec.binary_label == 1
        assert rec.label_status == LabelStatus.VALID_POSITIVE
        assert rec.target_value == 210.0
        assert rec.event_timestamp == pd.Timestamp("2026-01-01 10:15:00")


class TestTrackBLabeling:
    """Verifies Track B electronic health record targets."""

    def test_outpatient_hba1c_deterioration_primary_and_sensitivity(self):
        idx_date = pd.Timestamp("2026-01-15")
        future_visits = pd.DataFrame({
            "visit_date": [pd.Timestamp("2026-04-15"), pd.Timestamp("2026-07-15")],
            "hba1c": [7.6, 8.2],  # Visit 1: +0.6% drift; Visit 2: 8.2% (>=8.0)
        })

        # 1. Primary endpoint: HbA1c >= 8.0% within 180 days (Visit 1 at 90d is 7.6%, Visit 2 is at 181d so outside 180d)
        rec_primary_180d = TargetEngineeringEngine.label_outpatient_hba1c_deterioration(
            patient_id="IND_101",
            index_encounter_date=idx_date,
            df_subsequent_visits=future_visits,
            horizon_days=180.0,
            baseline_hba1c=7.0,
            threshold_hba1c=8.0,
            endpoint_kind=EndpointKind.PRIMARY,
        )
        # Inside 180 days, max HbA1c is 7.6% (< 8.0%), and observation continued to 181 days -> VALID_NEGATIVE (0)
        assert rec_primary_180d.binary_label == 0
        assert rec_primary_180d.label_status == LabelStatus.VALID_NEGATIVE

        # 2. Sensitivity endpoint: Drift >= +0.5% from baseline (7.0 -> 7.6 is +0.6% inside 180d) -> VALID_POSITIVE (1)
        rec_sens_drift = TargetEngineeringEngine.label_outpatient_hba1c_deterioration(
            patient_id="IND_101",
            index_encounter_date=idx_date,
            df_subsequent_visits=future_visits,
            horizon_days=180.0,
            baseline_hba1c=7.0,
            threshold_hba1c=8.0,
            endpoint_kind=EndpointKind.SENSITIVITY,
        )
        assert rec_sens_drift.binary_label == 1
        assert rec_sens_drift.label_status == LabelStatus.VALID_POSITIVE
        assert rec_sens_drift.event_timestamp == pd.Timestamp("2026-04-15")

    def test_inpatient_readmission_and_competing_risks(self):
        discharge_time = pd.Timestamp("2026-03-01")

        # Case 1: Standard Acute 30-day Readmission (<30)
        rec_acute = TargetEngineeringEngine.label_inpatient_readmission(
            encounter_id="ENC_101",
            patient_id="PAT_901",
            discharge_time=discharge_time,
            discharge_disposition_id=1,  # Routine home discharge
            readmission_code="<30",
            endpoint_kind=EndpointKind.PRIMARY,
        )
        assert rec_acute.binary_label == 1
        assert rec_acute.label_status == LabelStatus.VALID_POSITIVE

        # Case 2: Subacute Readmission (>30) under Primary (<30) -> Negative
        rec_subacute = TargetEngineeringEngine.label_inpatient_readmission(
            encounter_id="ENC_102",
            patient_id="PAT_902",
            discharge_time=discharge_time,
            discharge_disposition_id=1,
            readmission_code=">30",
            endpoint_kind=EndpointKind.PRIMARY,
        )
        assert rec_subacute.binary_label == 0
        assert rec_subacute.label_status == LabelStatus.VALID_NEGATIVE

        # Case 3: Subacute Readmission (>30) under Sensitivity (Any Readmission) -> Positive
        rec_sens = TargetEngineeringEngine.label_inpatient_readmission(
            encounter_id="ENC_102",
            patient_id="PAT_902",
            discharge_time=discharge_time,
            discharge_disposition_id=1,
            readmission_code=">30",
            endpoint_kind=EndpointKind.SENSITIVITY,
        )
        assert rec_sens.binary_label == 1
        assert rec_sens.label_status == LabelStatus.VALID_POSITIVE

        # Case 4: In-hospital mortality (disposition 11) -> Censored as Competing Risk
        rec_death = TargetEngineeringEngine.label_inpatient_readmission(
            encounter_id="ENC_103",
            patient_id="PAT_903",
            discharge_time=discharge_time,
            discharge_disposition_id=11,  # Expired
            readmission_code="NO",
            endpoint_kind=EndpointKind.PRIMARY,
        )
        assert rec_death.label_status == LabelStatus.CENSORED
        assert rec_death.binary_label is None
        assert rec_death.is_censored is True
        assert "Competing risk" in rec_death.censoring_reason


class TestTemporalAntiLeakage:
    """Verifies that future observations cannot leak into predictor features."""

    def test_strict_temporal_boundary_audit(self):
        index_time = pd.Timestamp("2026-05-01 10:00:00")

        # Valid lookback (all <= index_time) and valid targets (all > index_time)
        valid_lookback = pd.Series([
            pd.Timestamp("2026-05-01 07:00:00"),
            pd.Timestamp("2026-05-01 08:30:00"),
            pd.Timestamp("2026-05-01 10:00:00"),
        ])
        valid_targets = pd.Series([
            pd.Timestamp("2026-05-01 10:15:00"),
            pd.Timestamp("2026-05-01 11:00:00"),
        ])

        is_valid, errors = LabelLeakageAuditor.audit_temporal_boundary(
            lookback_timestamps=valid_lookback,
            index_time=index_time,
            target_timestamps=valid_targets,
        )
        assert is_valid is True
        assert len(errors) == 0

        # Inject leakage: lookback contains timestamp > index_time
        leaked_lookback = pd.concat([valid_lookback, pd.Series([pd.Timestamp("2026-05-01 10:01:00")])])
        is_bad, errors_bad = LabelLeakageAuditor.audit_temporal_boundary(
            lookback_timestamps=leaked_lookback,
            index_time=index_time,
            target_timestamps=valid_targets,
        )
        assert is_bad is False
        assert any("LEAKAGE DETECTED" in err for err in errors_bad)
