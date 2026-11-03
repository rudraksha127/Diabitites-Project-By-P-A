"""Unit tests for Missingness Representation Engine.

Verifies dense tensor layouts, irregular event stream representations,
and strict non-zero-as-missing preservation.
"""

from datetime import datetime
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.missingness.representations import MissingnessRepresentationEngine


class TestMissingnessRepresentations:
    """Test suite for MissingnessRepresentationEngine."""

    def test_dense_tensor_representation_alignment(self):
        df = pd.DataFrame({
            "timestamp": [
                datetime(2021, 7, 30, 10, 0),
                datetime(2021, 7, 30, 10, 15),
                datetime(2021, 7, 30, 10, 30),
                datetime(2021, 7, 30, 10, 45),
            ],
            "glucose": [115.0, np.nan, 130.0, 125.0],
        })

        rep = MissingnessRepresentationEngine.build_dense_tensor_representation(
            patient_series=df, value_col="glucose", time_col="timestamp"
        )

        assert rep["n_timesteps"] == 4
        # Verify alignment of dimensions
        assert len(rep["X"]) == 4
        assert len(rep["M"]) == 4
        assert len(rep["Delta"]) == 4
        assert len(rep["S"]) == 4

        # Verify missing point at index 1 is NaN in X, NOT 0.0
        assert np.isnan(rep["X"][1])
        assert rep["M"][1] == 0
        assert rep["S"][1] == 8  # SENSOR_GAP
        assert rep["Delta"][1] == 15.0

        # Point at index 2 is observed
        assert rep["X"][2] == 130.0
        assert rep["M"][2] == 1
        assert rep["S"][2] == 1  # PRESENT
        assert rep["Delta"][2] == 30.0  # Elapsed from 10:00 to 10:30 is 30 min

    def test_irregular_event_representation_track_b(self):
        df_enc = pd.DataFrame({
            "encounter_id": ["ENC_01", "ENC_02"],
            "patient_key": ["PAT_A", "PAT_B"],
            "a1c_result": ["None", ">8"],
            "weight": ["?", "[75-100)"],
        })

        events = MissingnessRepresentationEngine.build_irregular_event_representation(
            encounters_df=df_enc,
            patient_col="patient_key",
            encounter_id_col="encounter_id",
            feature_cols=["a1c_result", "weight"],
        )

        assert len(events) == 2
        # ENC_01: a1c_result is 'None' -> mask=0, state=NOT_MEASURED
        assert events[0]["features"]["a1c_result"]["mask"] == 0
        assert events[0]["features"]["a1c_result"]["state"] == "NOT_MEASURED"
        assert events[0]["features"]["a1c_result"]["value"] is None

        # ENC_02: a1c_result is '>8' -> mask=1, state=PRESENT
        assert events[1]["features"]["a1c_result"]["mask"] == 1
        assert events[1]["features"]["a1c_result"]["state"] == "PRESENT"
        assert events[1]["features"]["a1c_result"]["value"] == ">8"
