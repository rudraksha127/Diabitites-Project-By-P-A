"""Unit tests for MIND-DM Reproducibility and Determinism Utilities."""

import random
import numpy as np
from mind_dm.utils.reproducibility import (
    get_environment_metadata,
    get_nondeterministic_operations_disclosure,
    set_seed,
)


def test_set_seed_repeatability():
    """Verify that setting the same seed produces identical pseudo-random sequences."""
    # First sequence
    set_seed(12345)
    r1 = [random.random() for _ in range(5)]
    np1 = np.random.rand(5).tolist()

    # Reset seed to different value
    set_seed(99999)
    r_diff = [random.random() for _ in range(5)]
    assert r1 != r_diff

    # Re-apply original seed
    set_seed(12345)
    r2 = [random.random() for _ in range(5)]
    np2 = np.random.rand(5).tolist()

    assert r1 == r2
    assert np1 == np2


def test_reproducibility_metadata_capture():
    """Verify that metadata captured by set_seed contains required audit fields."""
    meta = set_seed(42, deterministic=True)
    assert meta["seed"] == 42
    assert meta["requested_deterministic"] is True
    assert meta["python_hash_seed_set"] is True
    assert meta["numpy_seed_set"] is True
    assert "platform" in meta
    assert "timestamp_utc" in meta


def test_nondeterministic_operations_disclosure():
    """Verify that the disclosure list of known non-deterministic operations is accessible."""
    disclosures = get_nondeterministic_operations_disclosure()
    assert len(disclosures) >= 4
    operation_names = [d["operation"] for d in disclosures]
    assert any("atomicAdd" in op for op in operation_names)
    assert any("DataLoader" in op for op in operation_names)


def test_environment_metadata():
    """Verify environment introspection returns platform and python version."""
    env = get_environment_metadata()
    assert "python_version" in env
    assert "platform" in env
    assert "nondeterministic_operations" in env
