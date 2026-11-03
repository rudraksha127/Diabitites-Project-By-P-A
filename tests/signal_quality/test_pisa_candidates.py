"""Unit tests for PISACandidateDetector."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.pisa_candidates import PISACandidateDetector
from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus


def test_pisa_nocturnal_compression_signature():
    # 02:00 to 04:00 overnight: drops from 140 to 60 (80 mg/dL drop in 15 min), nadir for 30m, rebounds to 135
    times = pd.date_range("2026-01-01 02:00", periods=8, freq="15min")
    vals = np.array([140.0, 140.0, 60.0, 58.0, 130.0, 138.0, 140.0, 139.0])

    detector = PISACandidateDetector(
        min_drop_rate_mg_dl_per_min=2.0,
        min_drop_magnitude_mg_dl=30.0,
        rebound_recovery_ratio=0.70,
    )
    records = detector.screen_events(vals, times)

    assert len(records) >= 1
    pisa_rec = records[0]
    assert pisa_rec.artefact_category == ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION
    # Mandatory rule: validation status must be SUSPECTED_PISA
    assert pisa_rec.validation_status == ValidationStatus.SUSPECTED_PISA
    assert pisa_rec.supporting_evidence["is_nocturnal"] is True
    assert pisa_rec.supporting_evidence["safety_warning_suppression_prevented"] is True


def test_pisa_no_suppression_of_hypo_warning():
    # Even if an event is suspected PISA, alarms must NEVER be suppressed
    times = pd.date_range("2026-01-01 03:00", periods=6, freq="15min")
    vals = np.array([130.0, 50.0, 48.0, 125.0, 128.0, 130.0])

    detector = PISACandidateDetector(
        min_drop_rate_mg_dl_per_min=2.0,
        min_drop_magnitude_mg_dl=30.0,
    )
    records = detector.screen_events(vals, times)

    assert len(records) >= 1
    rec = records[0]
    assert rec.supporting_evidence["touches_critical_hypoglycemia"] is True
    assert rec.is_true_extreme_protected is True
