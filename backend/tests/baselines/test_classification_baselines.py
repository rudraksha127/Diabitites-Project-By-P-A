"""Unit tests for classification baselines in MIND-DM."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.models.baselines import (
    RuleBasedEventClassifier,
    LogisticRegressionBaseline,
)


def test_rule_based_hypoglycemia():
    df = pd.DataFrame({"last_glucose": [65.0, 75.0, 110.0, 180.0]})
    clf = RuleBasedEventClassifier(event_type="hypoglycemia", threshold=80.0)
    clf.fit(df)
    preds = clf.predict(df)
    probs = clf.predict_proba(df)

    # 65 and 75 should be classified as high hypo risk (1)
    assert np.array_equal(preds, [1, 1, 0, 0])
    assert probs.shape == (4, 2)
    assert np.allclose(probs.sum(axis=1), 1.0)


def test_rule_based_hyperglycemia():
    df = pd.DataFrame({"last_glucose": [120.0, 160.0, 190.0, 260.0]})
    clf = RuleBasedEventClassifier(event_type="hyperglycemia", threshold=170.0)
    clf.fit(df)
    preds = clf.predict(df)
    assert np.array_equal(preds, [0, 0, 1, 1])


def test_logistic_regression_configurations():
    rng = np.random.RandomState(42)
    X = pd.DataFrame(rng.normal(0, 1, size=(100, 4)), columns=["a", "b", "c", "d"])
    # Imbalanced labels: 15% positive
    y = (X["a"] + X["b"] > 1.2).astype(int)

    # 1. Unweighted
    m1 = LogisticRegressionBaseline(penalty="l2", C=1.0)
    m1.fit(X, y)
    p1 = m1.predict_proba(X)
    assert p1.shape == (100, 2)
    assert np.allclose(p1.sum(axis=1), 1.0)

    # 2. Regularized L1
    m2 = LogisticRegressionBaseline(penalty="l1", C=0.5)
    m2.fit(X, y)
    p2 = m2.predict_proba(X)
    assert p2.shape == (100, 2)

    # 3. Class-weighted balanced
    m3 = LogisticRegressionBaseline(penalty="l2", class_weight="balanced")
    m3.fit(X, y)
    p3 = m3.predict_proba(X)
    assert p3.shape == (100, 2)


def test_logistic_regression_degenerate_single_class():
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0]})
    y = np.array([0, 0, 0])
    clf = LogisticRegressionBaseline()
    clf.fit(X, y)
    preds = clf.predict(X)
    probs = clf.predict_proba(X)
    assert np.array_equal(preds, [0, 0, 0])
    assert np.all(probs[:, 0] == 1.0)
