"""MIND-DM: Data Quality, Extreme Value Preservation & Stress Testing Tests.

Stage: V2-P20 — Data Quality Missingness Noise Irregularity (Phase 4 Closure Gate)
Verifies:
1. Missingness indicator masks (M_t) and elapsed time delta features (Delta t).
2. Observation cadence and regularity metrics.
3. Strict preservation of extreme physiological values (Zero silent trimming; is_value_mutated == False).
4. PISA (Pressure-Induced Sensor Attenuation) candidate detection heuristic.
5. Unphysiological rate-of-change detection (|dG/dt| > 5.0 mg/dL/min).
6. Clinician Anomaly Review Queue staging and adjudication.
7. Stress-test generator: MCAR dropout, MAR state-dependent, burst dropout, noise injection.
"""

from datetime import datetime, timezone, timedelta
import math
import numpy as np
import pandas as pd
import pytest

from mind_dm.data.quality.quality_engine import (
    AnomalyRecord,
    AnomalyReviewQueue,
    AnomalyType,
    QualityEngine,
    QualityTier,
)
from mind_dm.data.quality.stress_test_generator import StressTestGenerator


class TestQualityEngine:

    def test_missingness_features_and_delta_time(self):
        t0 = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)
        timestamps = [t0 + timedelta(hours=i) for i in range(5)]
        values = [120.0, np.nan, np.nan, 140.0, 135.0]

        df = QualityEngine.compute_missingness_features(values, timestamps)

        assert list(df["is_missing"].values) == [0, 1, 1, 0, 0]
        # Delta time hours between hourly steps should be 1.0 (after initial 0.0)
        assert df["delta_time_hours"].iloc[1] == 1.0
        # Time since last observed should accumulate during gaps
        assert df["time_since_last_observed_hours"].iloc[0] == 0.0
        assert df["time_since_last_observed_hours"].iloc[1] == 1.0
        assert df["time_since_last_observed_hours"].iloc[2] == 2.0
        assert df["time_since_last_observed_hours"].iloc[3] == 0.0

    def test_cadence_metrics_regular_vs_irregular(self):
        # 1. Perfectly regular 15-minute sequence
        t0 = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)
        reg_ts = [t0 + timedelta(minutes=15 * i) for i in range(10)]
        m_reg = QualityEngine.compute_cadence_metrics(reg_ts)
        assert m_reg["median_interval_min"] == 15.0
        assert m_reg["cv_interval"] == 0.0
        assert m_reg["regularity_index"] == 1.0

        # 2. Irregular sequence (intervals: 10, 60, 15, 120, 5)
        irreg_ts = [
            t0,
            t0 + timedelta(minutes=10),
            t0 + timedelta(minutes=70),
            t0 + timedelta(minutes=85),
            t0 + timedelta(minutes=205),
            t0 + timedelta(minutes=210),
        ]
        m_irreg = QualityEngine.compute_cadence_metrics(irreg_ts)
        assert m_irreg["cv_interval"] > 0.5
        assert m_irreg["regularity_index"] < 0.7

    def test_extreme_value_preservation_policy(self):
        """Clinical extreme (450 mg/dL) must be flagged for clinician review but NOT mutated or clipped."""
        ts = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
        
        # Test extreme value (450 mg/dL is severe hyperglycemia, but clinically real)
        is_extreme, record = QualityEngine.evaluate_extreme_value(
            raw_val=450.0,
            metric="glucose",
            patient_id="PAT-EXTREME-01",
            timestamp=ts,
        )
        assert is_extreme is True
        assert record is not None
        assert record.raw_value == 450.0
        assert record.is_value_mutated is False  # Inviolable Invariant
        assert record.anomaly_type == AnomalyType.EXTREME_PHYSIOLOGICAL_RANGE

        # Test normal physiological value (110 mg/dL)
        is_normal, norm_rec = QualityEngine.evaluate_extreme_value(
            raw_val=110.0,
            metric="glucose",
            patient_id="PAT-NORMAL-01",
            timestamp=ts,
        )
        assert is_normal is False
        assert norm_rec is None

    def test_pisa_candidate_detection(self):
        """Simulate nocturnal drop at 02:00 AM with rapid recovery."""
        # 02:00 to 03:00 AM (sleep window)
        t_base = datetime(2026, 11, 1, 2, 0, tzinfo=timezone.utc)
        records = [
            {"timestamp": t_base + timedelta(minutes=0), "glucose": 130.0},
            {"timestamp": t_base + timedelta(minutes=15), "glucose": 128.0},
            # Steep mechanical compression drop: -45 mg/dL in 15 min -> -3.0 mg/dL/min
            {"timestamp": t_base + timedelta(minutes=30), "glucose": 83.0},
            # Immediate roll-over rebound: +40 mg/dL in 15 min -> +2.67 mg/dL/min
            {"timestamp": t_base + timedelta(minutes=45), "glucose": 123.0},
            {"timestamp": t_base + timedelta(minutes=60), "glucose": 127.0},
        ]
        df_cgm = pd.DataFrame(records)
        anomalies = QualityEngine.detect_pisa_candidates(df_cgm, patient_id="PAT-PISA")
        assert len(anomalies) >= 1
        anom = anomalies[0]
        assert anom.anomaly_type == AnomalyType.PISA_COMPRESSION_CANDIDATE
        assert anom.is_value_mutated is False
        assert anom.diagnostic_evidence["sleep_hour"] == 2

    def test_unphysiological_rate_of_change_detection(self):
        """Detect impossible physiological jump (|dG/dt| > 5.0 mg/dL/min)."""
        t_base = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
        # Jumps from 100 to 250 in 15 minutes = 150/15 = 10.0 mg/dL/min
        records = [
            {"timestamp": t_base, "glucose": 100.0},
            {"timestamp": t_base + timedelta(minutes=15), "glucose": 250.0},
        ]
        df = pd.DataFrame(records)
        anomalies = QualityEngine.detect_rate_of_change_anomalies(df, patient_id="PAT-ROC")
        assert len(anomalies) == 1
        assert anomalies[0].anomaly_type == AnomalyType.UNPHYSIOLOGICAL_RATE_OF_CHANGE
        assert anomalies[0].diagnostic_evidence["observed_roc_mg_dl_min"] == 10.0

    def test_anomaly_review_queue_and_adjudication(self):
        queue = AnomalyReviewQueue()
        anom = AnomalyRecord(
            anomaly_id="ANOM-123",
            patient_id="PAT-99",
            timestamp=datetime.now(timezone.utc),
            metric_name="CGM_GLUCOSE",
            raw_value=45.0,
            anomaly_type=AnomalyType.PISA_COMPRESSION_CANDIDATE,
            diagnostic_evidence={"roc": -3.2},
            is_value_mutated=False,
        )
        queue.enqueue(anom)
        pending = queue.list_pending(patient_id="PAT-99")
        assert len(pending) == 1

        # Clinician adjudicates
        success = queue.adjudicate(
            anomaly_id="ANOM-123",
            clinician_id="DR-SHARMA-RMP",
            decision="CONFIRMED_ARTIFACT",
            notes="Nocturnal sleep pressure compression confirmed on arm sensor.",
        )
        assert success is True
        assert len(queue.list_pending(patient_id="PAT-99")) == 0
        adjudicated = queue.queue["ANOM-123"]
        assert adjudicated.review_status == "CONFIRMED_ARTIFACT"
        assert adjudicated.adjudicated_by == "DR-SHARMA-RMP"
        assert adjudicated.raw_value == 45.0
        assert adjudicated.is_value_mutated is False


class TestStressTestGenerator:

    @pytest.fixture
    def sample_cgm_df(self):
        n = 100
        t0 = datetime(2026, 11, 1, 0, 0, tzinfo=timezone.utc)
        times = [t0 + timedelta(minutes=15 * i) for i in range(n)]
        glu = np.sin(np.linspace(0, 4 * np.pi, n)) * 30 + 130  # Baseline oscillation
        return pd.DataFrame({"timestamp": times, "glucose": glu, "systolic_bp": np.random.normal(130, 10, n)})

    def test_mcar_dropout_simulation(self, sample_cgm_df):
        out = StressTestGenerator.simulate_mcar_dropout(
            sample_cgm_df,
            target_col="glucose",
            dropout_prob=0.20,
            seed=42,
        )
        nan_count = out["glucose"].isna().sum()
        assert 10 <= nan_count <= 30
        assert "synthetic_mcar_mask" in out.columns

    def test_mar_state_dependent_simulation(self, sample_cgm_df):
        out = StressTestGenerator.simulate_mar_state_dependent(
            sample_cgm_df,
            target_col="glucose",
            covariate_col="systolic_bp",
            threshold=135.0,
            prob_high=0.50,
            prob_low=0.05,
            seed=42,
        )
        high_bp_mask = sample_cgm_df["systolic_bp"] >= 135.0
        high_bp_drop_rate = out.loc[high_bp_mask, "glucose"].isna().mean()
        low_bp_drop_rate = out.loc[~high_bp_mask, "glucose"].isna().mean()
        assert high_bp_drop_rate > low_bp_drop_rate
        assert "synthetic_mar_mask" in out.columns

    def test_cgm_burst_dropout(self, sample_cgm_df):
        out = StressTestGenerator.simulate_cgm_burst_dropout(
            sample_cgm_df,
            burst_duration_epochs=8,  # 2 hours
            num_bursts=2,
            target_col="glucose",
            seed=42,
        )
        assert out["synthetic_burst_dropout_mask"].sum() == 16
        assert out["glucose"].isna().sum() >= 16

    def test_sensor_noise_injection(self):
        n = 1000
        t0 = datetime(2026, 11, 1, 0, 0, tzinfo=timezone.utc)
        df_large = pd.DataFrame({
            "timestamp": [t0 + timedelta(minutes=15 * i) for i in range(n)],
            "glucose": np.full(n, 120.0),
        })
        out = StressTestGenerator.inject_sensor_noise(
            df_large,
            target_col="glucose",
            noise_std=8.0,
            seed=42,
        )
        diff = out["glucose"] - df_large["glucose"]
        observed_std = diff.std()
        assert math.isclose(observed_std, 8.0, abs_tol=1.0)

    def test_pisa_compression_injection(self, sample_cgm_df):
        orig_val = sample_cgm_df.loc[10, "glucose"]
        out = StressTestGenerator.inject_pisa_compression(
            sample_cgm_df,
            start_idx=10,
            duration_epochs=4,
            depression_factor=0.5,
            target_col="glucose",
        )
        assert math.isclose(out.loc[10, "glucose"], orig_val * 0.5, abs_tol=0.2)
        assert out.loc[10, "synthetic_pisa_injected"] == 1
