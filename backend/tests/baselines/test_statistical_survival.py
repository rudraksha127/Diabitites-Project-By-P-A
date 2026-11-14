"""Unit tests for statistical survival baseline models in MIND-DM."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.models.baselines import (
    KaplanMeierBaseline,
    CoxProportionalHazardsBaseline,
)


def test_kaplan_meier_baseline():
    durations = np.array([5.0, 10.0, 15.0, 20.0, 25.0])
    events = np.array([1, 0, 1, 1, 0])

    km = KaplanMeierBaseline()
    km.fit(durations, events)

    # At t=0, survival must be 1.0
    assert km.predict_survival_at(0.0) == 1.0
    # Survival should be non-increasing
    s5 = km.predict_survival_at(5.0)
    s15 = km.predict_survival_at(15.0)
    s20 = km.predict_survival_at(20.0)
    assert 0.0 <= s20 <= s15 <= s5 <= 1.0


def test_cox_proportional_hazards():
    rng = np.random.RandomState(42)
    n = 60
    X = pd.DataFrame({
        "age": rng.normal(55, 10, size=n),
        "risk_marker": rng.normal(0, 1, size=n),
    })
    # Higher risk marker -> shorter survival time
    durations = np.exp(3.0 - 0.5 * X["risk_marker"] + rng.normal(0, 0.2, size=n))
    events = np.ones(n, dtype=int)

    cox = CoxProportionalHazardsBaseline(alpha=0.1)
    cox.fit(X, durations, events)
    risk_scores = cox.predict_risk_score(X)

    assert len(risk_scores) == n
    c_index = CoxProportionalHazardsBaseline.calculate_c_index(risk_scores, durations.values, events)
    # Since higher risk marker -> shorter survival time, C-index should be significantly > 0.5
    assert c_index > 0.55
