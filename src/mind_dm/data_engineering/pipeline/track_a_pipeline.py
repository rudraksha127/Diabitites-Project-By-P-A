"""MIND-DM: Track A (CGM) Integrated Preprocessing Pipeline.

Executes end-to-end preprocessing for high-frequency continuous glucose monitoring cohorts
with strict disjoint-patient split isolation and multi-adapter tensor generation.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.data_engineering.temporal.sequence_builder import HistoricalSequenceBuilder
from mind_dm.data_engineering.temporal.temporal_encoding import TemporalEncoder
from mind_dm.data_engineering.signal_quality.quality_assessment import SignalQualityAssessor
from mind_dm.data_engineering.normalization.fitted_transformers import TrackAFittedTransformers
from mind_dm.data_engineering.adapters.tabular_ml import TabularMLAdapter
from mind_dm.data_engineering.adapters.lstm_gru import LSTMMUSequenceAdapter
from mind_dm.data_engineering.adapters.missingness_aware import MissingnessAwareAdapter
from mind_dm.data_engineering.adapters.transformer import TransformerSequenceAdapter


class TrackAPreprocessingPipeline:
    """Orchestrates end-to-end preprocessing for continuous glucose monitoring datasets."""

    def __init__(
        self,
        lookback_hours: float = 24.0,
        stride_steps: int = 4,
        min_steps_required: int = 16,
        max_sequence_length: int = 96,
    ) -> None:
        self.lookback_hours = lookback_hours
        self.stride_steps = stride_steps
        self.min_steps = min_steps_required
        self.max_len = max_sequence_length
        self.quality_assessor = SignalQualityAssessor()

    def partition_patients(
        self,
        df: pd.DataFrame,
        patient_col: str = "patient_key",
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        random_seed: int = 42,
    ) -> Dict[str, List[str]]:
        """Assign unique patients to mutually disjoint train, validation, and test sets."""
        unique_pats = sorted(df[patient_col].unique().tolist())
        rng = np.random.RandomState(random_seed)
        shuffled = unique_pats.copy()
        rng.shuffle(shuffled)

        n = len(shuffled)
        n_train = max(1, int(round(n * train_ratio)))
        n_val = max(1, int(round(n * val_ratio))) if n >= 3 else 0
        n_test = max(1, n - n_train - n_val) if n >= 3 else 0

        # Boundary adjustment
        if n_train + n_val + n_test > n:
            n_train = n - n_val - n_test

        train_pats = shuffled[:n_train]
        val_pats = shuffled[n_train : n_train + n_val]
        test_pats = shuffled[n_train + n_val :]

        return {
            "train": train_pats,
            "validation": val_pats,
            "test": test_pats,
        }

    def process_cohort(
        self,
        df_canonical: pd.DataFrame,
        dataset_id: str = "SHANGHAI_T1DM",
        patient_col: str = "patient_key",
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        max_windows_per_patient: int = 25,
    ) -> Dict[str, Any]:
        """Execute complete split-aware preprocessing on a continuous glucose cohort.
        
        Returns:
            Dictionary containing:
                - 'partitions': Data by split ('train', 'validation', 'test')
                - 'fitted_transformers': Fitted scaler parameters (fit on train only)
                - 'patient_splits': Patient ID assignments
                - 'reconciliation_stats': Audit counts
        """
        # 1. Partition patients
        splits = self.partition_patients(
            df_canonical,
            patient_col=patient_col,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
        )

        # 2. Fit scalers STRICTLY on training partition
        df_train = df_canonical[df_canonical[patient_col].isin(splits["train"])]
        transformers = TrackAFittedTransformers(glucose_method="ROBUST")
        transformers.fit_train_data(df_train, glucose_col=value_col)

        # 3. Process each split independently using frozen transformers
        partitions_data = {}
        total_extracted_windows = 0

        for split_name in ["train", "validation", "test"]:
            pats_in_split = splits[split_name]
            split_windows: List[Dict[str, Any]] = []

            for pat_id in pats_in_split:
                df_pat = df_canonical[df_canonical[patient_col] == pat_id].sort_values(time_col).reset_index(drop=True)
                if len(df_pat) < self.min_steps:
                    continue

                # Run quality assessment
                obs_quality, evidence = self.quality_assessor.assess_cgm_series(
                    df_pat,
                    value_col=value_col,
                    time_col=time_col,
                    patient_col=patient_col,
                    dataset_id=dataset_id,
                )
                quality_map = {r.timestamp: r.composite_quality_score for r in obs_quality}

                # Extract sliding windows
                windows = HistoricalSequenceBuilder.extract_sliding_windows_for_patient(
                    df_patient=df_pat,
                    lookback_hours=self.lookback_hours,
                    stride_steps=self.stride_steps,
                    min_steps_required=self.min_steps,
                    time_col=time_col,
                )

                # Cap per patient to prevent imbalanced representation in demo
                if max_windows_per_patient and len(windows) > max_windows_per_patient:
                    windows = windows[:max_windows_per_patient]

                # Enrich windows with normalized features & quality scores
                for win in windows:
                    raw_vals = win["values"]
                    win_times = win["timestamps"]
                    t0 = pd.to_datetime(win["prediction_index_timestamp"])

                    # Scale glucose using train-fitted scaler
                    scaled_vals = transformers.glucose_scaler.transform(raw_vals)

                    # Compute temporal features
                    dt_series = pd.Series(pd.to_datetime(win_times))
                    deltas_min = (dt_series.diff().dt.total_seconds().fillna(0.0) / 60.0).to_numpy(copy=True)
                    deltas_min[0] = 0.0
                    temp_feats = TemporalEncoder.generate_full_temporal_feature_matrix(
                        win_times, deltas_min, t0
                    )

                    # Match quality scores
                    quals = np.array([
                        quality_map.get(t.isoformat() if hasattr(t, "isoformat") else str(t), 1.0)
                        for t in win_times
                    ], dtype=np.float32)

                    enriched_win = {
                        "patient_key": pat_id,
                        "dataset_id": dataset_id,
                        "split": split_name,
                        "prediction_index_timestamp": win["prediction_index_timestamp"],
                        "sequence_length": len(raw_vals),
                        "glucose_raw": raw_vals,
                        "glucose_scaled": scaled_vals,
                        "delta_minutes": deltas_min,
                        "log_delta_minutes": temp_feats["log_delta_minutes"].to_numpy(),
                        "relative_time_to_index": temp_feats["relative_time_to_index_minutes"].to_numpy(),
                        "sin_time_of_day": temp_feats["sin_time_of_day"].to_numpy(),
                        "cos_time_of_day": temp_feats["cos_time_of_day"].to_numpy(),
                        "sin_day_of_week": temp_feats["sin_day_of_week"].to_numpy(),
                        "cos_day_of_week": temp_feats["cos_day_of_week"].to_numpy(),
                        "quality_scores": quals,
                        "observation_masks": np.ones(len(raw_vals), dtype=np.float32),
                    }
                    split_windows.append(enriched_win)

            # Assemble model adapters for this partition
            tabular_summary = [
                TabularMLAdapter.extract_cgm_tabular_features(
                    w["glucose_raw"], w["delta_minutes"], w["quality_scores"]
                )
                for w in split_windows
            ]
            lstm_batch = LSTMMUSequenceAdapter.format_batch(
                split_windows, max_length=self.max_len
            )
            grud_batch = MissingnessAwareAdapter.format_grud_batch(
                split_windows, max_length=self.max_len, value_key="glucose_scaled"
            )
            transformer_batch = TransformerSequenceAdapter.format_batch(
                split_windows, max_length=self.max_len, value_key="glucose_scaled"
            )

            partitions_data[split_name] = {
                "sequences_count": len(split_windows),
                "patients_count": len(pats_in_split),
                "tabular_features": tabular_summary,
                "lstm_batch": lstm_batch,
                "grud_batch": grud_batch,
                "transformer_batch": transformer_batch,
                "sample_sequences": split_windows[:3],
            }
            total_extracted_windows += len(split_windows)

        return {
            "dataset_id": dataset_id,
            "track_id": "track_a",
            "patient_splits": splits,
            "fitted_transformers": transformers.to_dict(),
            "partitions": partitions_data,
            "reconciliation_stats": {
                "total_source_observations": len(df_canonical),
                "unique_patients": len(df_canonical[patient_col].unique()),
                "total_extracted_windows": total_extracted_windows,
                "train_windows": partitions_data["train"]["sequences_count"],
                "validation_windows": partitions_data["validation"]["sequences_count"],
                "test_windows": partitions_data["test"]["sequences_count"],
            },
        }
