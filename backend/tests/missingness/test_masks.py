"""Unit tests for Missingness Mask generation.

Verifies binary indicator masks M(i, t, d) and fine-grained state representations S(i, t, d).
"""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.canonical_schemas import MissingnessTypology
from mind_dm.data_engineering.missingness.masks import MissingnessMaskGenerator


class TestMissingnessMaskGenerator:
    """Test suite for MissingnessMaskGenerator."""

    def test_cgm_mask_valid_and_missing(self):
        vals = [120.0, np.nan, 135.5, None, 140.0]
        m, s = MissingnessMaskGenerator.generate_cgm_mask(vals)
        np.testing.assert_array_equal(m, [1, 0, 1, 0, 1])
        assert s[0] == MissingnessTypology.PRESENT.value
        assert s[1] == MissingnessTypology.SENSOR_GAP.value
        assert s[3] == MissingnessTypology.SENSOR_GAP.value

    def test_cgm_zero_glucose_handling(self):
        # By default, zero glucose in CGM is unphysiological (sensor failure/disconnect)
        vals = [100.0, 0.0, 110.0]
        m, s = MissingnessMaskGenerator.generate_cgm_mask(vals, allow_zero=False)
        np.testing.assert_array_equal(m, [1, 0, 1])
        assert s[1] == MissingnessTypology.SOURCE_FAILURE.value

        # When allow_zero is True (e.g. ketone levels), zero is a valid observation
        m_zero, s_zero = MissingnessMaskGenerator.generate_cgm_mask(vals, allow_zero=True)
        np.testing.assert_array_equal(m_zero, [1, 1, 1])
        assert s_zero[1] == MissingnessTypology.PRESENT.value

    def test_multivariate_masks_uci_semantics(self):
        df = pd.DataFrame({
            "a1c_result": [">8", "None", "Norm"],
            "weight": ["?", "?", "[75-100)"],
            "race": ["Caucasian", "?", "AfricanAmerican"],
        })
        masks = MissingnessMaskGenerator.generate_multivariate_masks(
            df, variable_cols=["a1c_result", "weight", "race", "unavailable_feature"]
        )

        # a1c_result: 'None' -> M=0, NOT_MEASURED
        np.testing.assert_array_equal(masks["a1c_result"]["mask"], [1, 0, 1])
        assert masks["a1c_result"]["state"][1] == MissingnessTypology.NOT_MEASURED.value

        # weight: '?' -> M=0, UNKNOWN
        np.testing.assert_array_equal(masks["weight"]["mask"], [0, 0, 1])
        assert masks["weight"]["state"][0] == MissingnessTypology.UNKNOWN.value

        # unavailable_feature -> M=0, STRUCTURALLY_UNAVAILABLE
        np.testing.assert_array_equal(masks["unavailable_feature"]["mask"], [0, 0, 0])
        assert masks["unavailable_feature"]["state"][0] == MissingnessTypology.STRUCTURALLY_UNAVAILABLE.value
