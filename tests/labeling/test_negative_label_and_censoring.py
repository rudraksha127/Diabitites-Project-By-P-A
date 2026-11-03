"""Unit tests for negative label integrity, censoring, and episode grouping."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.negative_label_validation import NegativeLabelValidator
from mind_dm.labeling.censoring import CensoringHandler
from mind_dm.labeling.event_grouping import ClinicalEpisodeGrouper
from mind_dm.labeling.task_contract import LabelStatus


class TestNegativeLabelAndCensoring:
    def test_negative_validity_determination(self):
        # Case 1: Event occurred -> VALID_POSITIVE
        st1 = NegativeLabelValidator.audit_cgm_negative_validity(
            has_event=True, coverage_pct=50.0, is_censored=True
        )
        assert st1 == LabelStatus.VALID_POSITIVE

        # Case 2: No event, but session censored -> CENSORED
        st2 = NegativeLabelValidator.audit_cgm_negative_validity(
            has_event=False, coverage_pct=90.0, is_censored=True
        )
        assert st2 == LabelStatus.CENSORED

        # Case 3: No event, not censored, but sparse coverage (< 67%) -> INSUFFICIENT_OBSERVATION
        st3 = NegativeLabelValidator.audit_cgm_negative_validity(
            has_event=False, coverage_pct=50.0, is_censored=False
        )
        assert st3 == LabelStatus.INSUFFICIENT_OBSERVATION

        # Case 4: No event, not censored, good coverage -> VALID_NEGATIVE
        st4 = NegativeLabelValidator.audit_cgm_negative_validity(
            has_event=False, coverage_pct=85.0, is_censored=False
        )
        assert st4 == LabelStatus.VALID_NEGATIVE

    def test_negative_label_dataframe_audit(self):
        df_clean = pd.DataFrame({
            "status": [LabelStatus.VALID_POSITIVE.value, LabelStatus.VALID_NEGATIVE.value, LabelStatus.CENSORED.value],
            "target": [1, 0, np.nan],
        })
        res_clean = NegativeLabelValidator.audit_label_dataframe(df_clean, "status", "target")
        assert res_clean["is_valid"] is True
        assert res_clean["false_negative_violations"] == 0

        # Inject false negative: CENSORED record given target = 0
        df_contaminated = pd.DataFrame({
            "status": [LabelStatus.CENSORED.value],
            "target": [0],
        })
        res_bad = NegativeLabelValidator.audit_label_dataframe(df_contaminated, "status", "target")
        assert res_bad["is_valid"] is False
        assert res_bad["false_negative_violations"] == 1

    def test_clinical_episode_grouping(self):
        times = pd.date_range("2026-01-01 00:00:00", periods=6, freq="15min")
        values = np.array([65.0, 60.0, 62.0, 95.0, 50.0, 48.0])
        mask = values < 70.0  # Episode 1: steps 0,1,2; Step 3: normal; Episode 2: steps 4,5

        episodes = ClinicalEpisodeGrouper.identify_episodes(times.tolist(), values, mask)
        assert len(episodes) == 2

        # Episode 1
        ep1 = episodes[0]
        assert ep1["reading_count"] == 3
        assert ep1["duration_minutes"] == 30.0
        assert np.isclose(ep1["min_glucose"], 60.0)

        # Episode 2
        ep2 = episodes[1]
        assert ep2["reading_count"] == 2
        assert ep2["duration_minutes"] == 15.0
        assert np.isclose(ep2["min_glucose"], 48.0)
