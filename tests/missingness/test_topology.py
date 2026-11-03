"""Unit tests for Missingness Topology & Co-Missingness.

Verifies run-length extraction, isolated/consecutive/block classification,
and pairwise contingency/correlation modeling.
"""

import numpy as np
import pytest

from mind_dm.data_engineering.missingness.co_missingness import CoMissingnessAnalyzer
from mind_dm.data_engineering.missingness.gap_detection import GapDetector
from mind_dm.data_engineering.missingness.topology import MissingnessTopologyAnalyzer


class TestTopologyAndCoMissingness:
    """Test suite for topology and co-missingness analyzers."""

    def test_run_length_extraction(self):
        # 1 observed, 1 missing, 2 observed, 3 missing, 1 observed
        mask = np.array([1, 0, 1, 1, 0, 0, 0, 1])
        runs = MissingnessTopologyAnalyzer.extract_missing_runs(mask)

        assert len(runs) == 2
        assert runs[0]["run_length"] == 1
        assert runs[0]["start_idx"] == 1
        assert runs[0]["end_idx"] == 1

        assert runs[1]["run_length"] == 3
        assert runs[1]["start_idx"] == 4
        assert runs[1]["end_idx"] == 6

    def test_topology_classification_isolated_consecutive_block(self):
        # 1 isolated (run=1), 1 consecutive (run=3), 1 block (run=8)
        mask = np.array([
            1, 0, 1,             # isolated
            0, 0, 0, 1,          # consecutive (3)
            0, 0, 0, 0, 0, 0, 0, 0, 1  # block (8)
        ])
        res = MissingnessTopologyAnalyzer.classify_topology(mask, block_threshold=8)

        assert res["isolated"]["episode_count"] == 1
        assert res["isolated"]["total_points"] == 1

        assert res["consecutive"]["episode_count"] == 1
        assert res["consecutive"]["total_points"] == 3

        assert res["block"]["episode_count"] == 1
        assert res["block"]["total_points"] == 8
        assert res["block"]["max_run_length"] == 8

    def test_pairwise_comissingness_perfect_and_independent(self):
        # Perfectly correlated missingness
        m_a = np.array([1, 0, 1, 0, 1])
        m_b = np.array([1, 0, 1, 0, 1])
        res_perf = CoMissingnessAnalyzer.compute_pairwise_comissingness(m_a, m_b)

        assert res_perf["phi_correlation"] == 1.0
        assert res_perf["jaccard_similarity"] == 1.0
        assert res_perf["both_missing_n11"] == 2

        # Completely orthogonal/independent missingness
        m_c = np.array([1, 0, 1, 1])
        m_d = np.array([1, 1, 0, 1])
        res_orth = CoMissingnessAnalyzer.compute_pairwise_comissingness(m_c, m_d)
        assert res_orth["both_missing_n11"] == 0
        assert res_orth["jaccard_similarity"] == 0.0

    def test_gap_detector_classification(self):
        times = [
            "2021-07-30 10:00:00",
            "2021-07-30 10:15:00",  # Normal 15 min
            "2021-07-30 10:45:00",  # Gap of 30 min (moderate)
            "2021-07-30 15:00:00",  # Gap of 255 min (major outage)
        ]
        gaps = GapDetector.detect_cgm_gaps(times, expected_interval_minutes=15.0, gap_threshold_minutes=20.0)

        assert len(gaps) == 2
        assert gaps[0]["duration_minutes"] == 30.0
        assert gaps[0]["classification"] == "MODERATE_SENSOR_GAP"

        assert gaps[1]["duration_minutes"] == 255.0
        assert gaps[1]["classification"] == "MAJOR_SENSOR_OUTAGE"
