"""Unit tests for model-ready data adapters."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.adapters.tabular_ml import TabularMLAdapter
from mind_dm.data_engineering.adapters.lstm_gru import LSTMMUSequenceAdapter, LSTMGRUSequenceAdapter
from mind_dm.data_engineering.adapters.missingness_aware import MissingnessAwareAdapter
from mind_dm.data_engineering.adapters.transformer import TransformerSequenceAdapter
from mind_dm.data_engineering.adapters.event_based import EventBasedModelAdapter
from mind_dm.data_engineering.adapters.fixed_grid import FixedGridModelAdapter


class TestModelAdapters:
    def test_tabular_ml_adapter(self):
        values = np.array([100.0, 110.0, 120.0, 130.0, 140.0, np.nan, 180.0])
        deltas = np.array([5.0, 5.0, 5.0, 5.0, 5.0, 10.0, 5.0])
        quality = np.array([1.0, 1.0, 0.9, 0.9, 1.0, 0.0, 0.8])
        stats = TabularMLAdapter.extract_cgm_tabular_features(values, deltas, quality)

        assert "mean_glucose" in stats
        assert "tir_70_180" in stats
        assert "tar_gt_180" in stats
        assert "tbr_lt_70" in stats
        assert "missingness_ratio" in stats
        assert np.isclose(stats["min_glucose"], 100.0)
        assert np.isclose(stats["max_glucose"], 180.0)

    def test_lstm_gru_adapter(self):
        seq1 = {
            "glucose_scaled": [0.5, 0.6, 0.7],
            "delta_minutes": [5.0, 5.0, 5.0],
            "sequence_length": 3,
        }
        seq2 = {
            "glucose_scaled": [-0.2, -0.1],
            "delta_minutes": [5.0, 5.0],
            "sequence_length": 2,
        }

        batch = LSTMMUSequenceAdapter.format_batch(
            [seq1, seq2],
            max_length=4,
            feature_keys=["glucose_scaled", "delta_minutes"],
            pad_value=0.0,
        )

        assert batch["X"].shape == (2, 4, 2)
        assert batch["pad_mask"].shape == (2, 4)
        assert batch["seq_mask"].shape == (2, 4)
        assert np.array_equal(batch["lengths"], [3, 2])
        assert batch["seq_mask"][0, 2] == 1.0
        assert batch["seq_mask"][0, 3] == 0.0  # padded
        assert batch["pad_mask"][0, 3] is True or batch["pad_mask"][0, 3] == 1

    def test_missingness_aware_adapter(self):
        seq = {
            "glucose_values": [100.0, 110.0, 0.0],
            "observation_masks": [1.0, 1.0, 0.0],
            "delta_minutes": [0.0, 5.0, 10.0],
            "variable_deltas": [0.0, 5.0, 10.0],
            "quality_scores": [1.0, 0.95, 0.0],
            "sequence_length": 3,
        }

        grud = MissingnessAwareAdapter.format_grud_batch([seq], max_length=4)
        assert grud["X"].shape == (1, 4, 1)
        assert grud["M"].shape == (1, 4, 1)
        assert grud["Delta"].shape == (1, 4, 1)
        assert grud["S"].shape == (1, 4, 1)
        assert grud["Q"].shape == (1, 4, 1)

    def test_transformer_sequence_adapter(self):
        seq = {
            "glucose_scaled": [0.2, 0.4, 0.6],
            "sin_time_of_day": [0.0, 0.1, 0.2],
            "cos_time_of_day": [1.0, 0.9, 0.8],
            "sequence_length": 3,
        }

        trans = TransformerSequenceAdapter.format_batch(
            [seq],
            max_length=4,
            temporal_keys=["sin_time_of_day", "cos_time_of_day"],
        )
        assert trans["values"].shape == (1, 4, 1)
        assert trans["temporal_embeddings"].shape == (1, 4, 2)
        assert trans["attention_mask"].shape == (1, 4)

    def test_event_based_adapter(self):
        events = [
            {"event_token": "LAB_A1C", "numeric_value": 7.5, "delta_days": -30.0},
            {"event_token": "MED_INSULIN", "numeric_value": 12.0, "delta_days": -10.0},
        ]
        vocab = {"<PAD>": 0, "LAB_A1C": 1, "MED_INSULIN": 2}
        encoded = EventBasedModelAdapter.format_encounter_tokens(events, vocab_map=vocab, max_tokens=4)
        assert "input_ids" in encoded
        assert "relative_days" in encoded
        assert "attention_mask" in encoded
        assert encoded["input_ids"][0] == 1
        assert encoded["attention_mask"][0] == 1

    def test_fixed_grid_adapter(self):
        adapter = FixedGridModelAdapter(grid_step_minutes=15.0)
        df_seq = pd.DataFrame({
            "event_time": pd.to_datetime(["2026-01-01 00:00:00", "2026-01-01 00:15:00", "2026-01-01 00:45:00"]),
            "glucose_canonical_value": [100.0, 110.0, 120.0],
        })
        res = adapter.discretize_sequence(
            df_sequence=df_seq,
            start_time=pd.Timestamp("2026-01-01 00:00:00"),
            end_time=pd.Timestamp("2026-01-01 00:45:00"),
        )
        assert len(res["grid_timestamps"]) == 4
        assert len(res["X_grid"]) == 4
        assert np.isclose(res["X_grid"][0], 100.0)
        assert np.isclose(res["X_grid"][1], 110.0)
        assert np.isnan(res["X_grid"][2])  # unobserved 00:30 slot
        assert res["M_grid"][2] == 0.0
