"""MIND-DM: Unit & Integration Tests for Irregular Time Modeling & Comparison (V2-P28).

Verifies:
1. Online-causality constraint enforcement (zero future look-ahead past index time).
2. Fixed-grid discretization sparsity quantification (auditing empty bin proliferation).
3. Cadence dynamics feature extraction (mean inter-visit gap, recency, acceleration).
4. Continuous temporal attention (mTAN) multi-head forward pass.
5. Executive Go / No-Go memorandum validation for clinical production deployment.
"""

from typing import List
import numpy as np
import pandas as pd
import pytest
import torch

from mind_dm.models.irregular_time.irregular_benchmark_engine import (
    CadenceFeatureExtractor,
    DecisionVerdict,
    FixedGridDiscretizationAuditor,
    IrregularTimeBenchmarkEngine,
    OnlineCausalityGuard,
    generate_go_no_go_memorandum,
)
from mind_dm.models.irregular_time.mtan_layer import (
    ContinuousTimeEmbedding,
    MultiTimeAttentionLayer,
)


class TestOnlineCausalityConstraints:
    """Verifies strict online causality: no future timestamps or look-ahead interpolation past index."""

    def test_online_causality_valid_past_sequence(self):
        index_time = pd.Timestamp("2026-06-01 12:00:00")
        past_times = [
            pd.Timestamp("2025-01-10 10:00:00"),
            pd.Timestamp("2025-06-15 11:30:00"),
            pd.Timestamp("2026-01-20 09:15:00"),
            pd.Timestamp("2026-06-01 11:45:00"),
        ]
        assert OnlineCausalityGuard.audit_online_causality(past_times, index_time) is True

    def test_online_causality_raises_on_lookahead_breach(self):
        index_time = pd.Timestamp("2026-06-01 12:00:00")
        leaking_times = [
            pd.Timestamp("2026-01-10 10:00:00"),
            pd.Timestamp("2026-06-01 14:00:00"),  # 2 hours after index time!
        ]
        with pytest.raises(ValueError, match="ONLINE CAUSALITY BREACH"):
            OnlineCausalityGuard.audit_online_causality(leaking_times, index_time)


class TestFixedGridSparsityAndCadence:
    """Verifies quantification of fixed-grid discretization flaws vs native cadence extraction."""

    def test_fixed_grid_sparsity_quantification(self):
        start = pd.Timestamp("2024-01-01 00:00:00")
        end = pd.Timestamp("2026-01-01 00:00:00")
        # 4 outpatient visits over 2 years (quarterly follow-up)
        visits = [
            pd.Timestamp("2024-02-15 10:00:00"),
            pd.Timestamp("2024-08-20 11:00:00"),
            pd.Timestamp("2025-02-10 09:30:00"),
            pd.Timestamp("2025-09-15 14:00:00"),
        ]

        empty_pct, total_bins, pop_bins = FixedGridDiscretizationAuditor.compute_fixed_grid_sparsity(
            visit_timestamps=visits,
            start_time=start,
            end_time=end,
            bin_size_days=30.0,
        )

        assert total_bins >= 24
        assert pop_bins <= 4
        # Empty bin percentage must exceed 75% for quarterly visits on 30-day grid
        assert empty_pct > 75.0

    def test_native_cadence_feature_extraction(self):
        index_time = pd.Timestamp("2026-06-01 12:00:00")
        visits = [
            pd.Timestamp("2025-01-01 10:00:00"),
            pd.Timestamp("2025-04-01 10:00:00"),  # ~90 days
            pd.Timestamp("2025-07-01 10:00:00"),  # ~91 days
            pd.Timestamp("2025-10-01 10:00:00"),  # ~92 days
            pd.Timestamp("2026-04-01 10:00:00"),  # ~182 days (delayed visit)
        ]

        cadence = CadenceFeatureExtractor.extract_cadence_metrics(visits, index_time)

        assert cadence.visit_count == 5
        assert cadence.mean_inter_visit_days == pytest.approx(113.75, abs=5.0)
        assert cadence.recency_days_since_last_visit == pytest.approx(61.08, abs=2.0)
        assert cadence.total_span_days == pytest.approx(455.0, abs=5.0)
        # Acceleration ratio reflects that the last gap (~182 days) was longer than historical mean
        assert cadence.cadence_acceleration_ratio > 1.2


class TestContinuousTimeAttentionMTAN:
    """Verifies continuous temporal embedding and multi-time attention layers."""

    def test_continuous_time_embedding_shapes_and_values(self):
        time_encoder = ContinuousTimeEmbedding(embed_dim=16)
        t = torch.tensor([[0.0, 0.25, 0.5, 0.75, 1.0]])  # [1, 5]
        emb = time_encoder(t)

        assert emb.shape == (1, 5, 16)
        assert not torch.isnan(emb).any()
        # Values must be bounded in [-1, 1] due to sin/cos
        assert (emb >= -1.0).all() and (emb <= 1.0).all()

    def test_mtan_forward_pass_with_padding(self):
        batch_size = 4
        seq_len = 10
        input_dim = 3
        hidden_dim = 16
        num_ref = 6

        mtan = MultiTimeAttentionLayer(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_ref_points=num_ref,
            embed_dim=16,
        )

        x = torch.randn(batch_size, seq_len, input_dim)
        timestamps = torch.linspace(0.0, 1.0, seq_len).unsqueeze(0).expand(batch_size, -1)
        masks = torch.ones(batch_size, seq_len, input_dim)
        lengths = torch.tensor([4, 10, 7, 2])

        out = mtan(x, timestamps, masks, lengths=lengths)

        assert out.shape == (batch_size, num_ref, hidden_dim)
        assert not torch.isnan(out).any()


class TestGoNoGoMemorandumAndEngine:
    """Verifies comparative benchmarking and executive Go/No-Go memorandum."""

    def test_comparative_experiment_execution(self):
        comparisons = IrregularTimeBenchmarkEngine.run_comparative_experiment()
        assert len(comparisons) == 5

        # Cadence-Augmented CatBoost must be GO_PRODUCTION
        boosted_comp = next(c for c in comparisons if "CatBoost" in c.approach_name)
        assert boosted_comp.production_verdict == DecisionVerdict.GO_PRODUCTION.value
        assert boosted_comp.auroc > 0.710
        assert boosted_comp.brier_score <= 0.12
        assert boosted_comp.online_causality_verified is True

        # Fixed grid must be PROHIBITED
        grid_comp = next(c for c in comparisons if "Fixed-Grid" in c.approach_name)
        assert grid_comp.production_verdict == DecisionVerdict.PROHIBITED_IN_CLINICAL_CDS.value
        assert grid_comp.empty_bin_sparsity_pct > 70.0

    def test_go_no_go_memorandum_structure(self):
        memo = generate_go_no_go_memorandum()
        assert memo["status"] == "APPROVED_BY_ML_GOVERNANCE"
        assert "decisions" in memo
        assert "GO (ACTIVE PRODUCTION SERVING STANDARD)" in memo["decisions"]["cadence_augmented_boosted_trees"]["verdict"]
        assert "NO-GO (PROHIBITED IN PRODUCTION)" in memo["decisions"]["fixed_grid_resampling"]["verdict"]
        assert "NO-GO (RETAINED AS RESEARCH REFERENCE ASSETS)" in memo["decisions"]["deep_continuous_time_solvers_neural_cde_mtan"]["verdict"]
