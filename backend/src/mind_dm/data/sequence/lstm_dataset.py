"""MIND-DM: PyTorch Dataset Adapters for Longitudinal Sequences.
Prompt 19/54: Datasets for Track A CGM sequences and Track B inpatient encounter sequences.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset


class CGMSequenceDataset(Dataset):
    """PyTorch Dataset wrapping Track A continuous glucose monitoring sequences."""

    def __init__(
        self,
        tensors_npz_path: Union[str, Path],
        labels_parquet_path: Union[str, Path],
        target_column: str = "target_glucose_30m",
        channel_indices: Optional[List[int]] = None,
        lookback_steps: Optional[int] = None,
    ):
        self.tensors_path = Path(tensors_npz_path)
        self.labels_path = Path(labels_parquet_path)
        self.target_column = target_column
        self.channel_indices = channel_indices
        self.lookback_steps = lookback_steps

        if not self.tensors_path.exists():
            raise FileNotFoundError(f"Missing sequence tensors: {self.tensors_path}")
        if not self.labels_path.exists():
            raise FileNotFoundError(f"Missing labels parquet: {self.labels_path}")

        # Load tensors
        npz = np.load(self.tensors_path)
        raw_x = npz["lstm_X"]  # Shape [N, seq_len, num_features]
        raw_lengths = npz["lstm_lengths"]  # Shape [N]

        # Load labels
        df_labels = pd.read_parquet(self.labels_path)
        if target_column not in df_labels.columns:
            raise KeyError(f"Target column '{target_column}' not found in labels: {df_labels.columns.tolist()[:10]}")

        # Filter valid target rows
        targets = df_labels[target_column].to_numpy()
        valid_mask = ~pd.isna(targets)
        # Also check validation flag if present for horizons
        if "is_valid_" in target_column:
            pass
        elif target_column.startswith("target_glucose_"):
            h = target_column.split("_")[-1]
            valid_flag_col = f"is_valid_{h}"
            if valid_flag_col in df_labels.columns:
                valid_mask = valid_mask & (df_labels[valid_flag_col].to_numpy() == True)

        self.valid_indices = np.where(valid_mask)[0]
        self.x = raw_x[self.valid_indices]
        self.lengths = raw_lengths[self.valid_indices]
        self.targets = targets[self.valid_indices].astype(np.float32)
        self.patient_keys = (
            df_labels["patient_key"].iloc[self.valid_indices].tolist()
            if "patient_key" in df_labels.columns
            else ["UNKNOWN"] * len(self.valid_indices)
        )

        # Apply channel selection if requested
        if channel_indices is not None:
            self.x = self.x[:, :, channel_indices]

        # Apply lookback window truncation if requested
        if lookback_steps is not None:
            seq_len = self.x.shape[1]
            if lookback_steps < seq_len:
                # Truncate to the most recent lookback_steps timesteps
                self.x = self.x[:, -lookback_steps:, :]
                self.lengths = np.clip(self.lengths, 1, lookback_steps)

    def __len__(self) -> int:
        return len(self.valid_indices)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return {
            "sequence": self.x[idx],
            "label": float(self.targets[idx]),
            "patient_key": self.patient_keys[idx],
            "length": int(self.lengths[idx]),
        }

    @property
    def feature_dim(self) -> int:
        return self.x.shape[-1]

    @property
    def seq_len(self) -> int:
        return self.x.shape[1]


class ClinicalSequenceDataset(Dataset):
    """PyTorch Dataset for Track B clinical sequences."""

    def __init__(
        self,
        features_parquet_path: Union[str, Path],
        labels_parquet_path: Union[str, Path],
        target_column: str = "readmission_30d_target",
        feature_columns: Optional[List[str]] = None,
        seq_len: int = 1,
    ):
        self.features_path = Path(features_parquet_path)
        self.labels_path = Path(labels_parquet_path)
        self.target_column = target_column

        if not self.features_path.exists():
            raise FileNotFoundError(f"Missing features file: {self.features_path}")
        if not self.labels_path.exists():
            raise FileNotFoundError(f"Missing labels file: {self.labels_path}")

        df_feat = pd.read_parquet(self.features_path)
        df_labels = pd.read_parquet(self.labels_path)

        if target_column not in df_labels.columns:
            raise KeyError(f"Target column '{target_column}' not found in labels: {df_labels.columns.tolist()[:10]}")

        # Align rows
        y_raw = df_labels[target_column].to_numpy()
        valid_mask = ~pd.isna(y_raw)
        self.valid_indices = np.where(valid_mask)[0]

        if feature_columns is not None:
            available_cols = [c for c in feature_columns if c in df_feat.columns]
            df_feat = df_feat[available_cols]

        feat_arr = df_feat.to_numpy(dtype=np.float32)
        # Format as 3D sequence [N, seq_len=1, num_features]
        self.x = feat_arr[self.valid_indices][:, np.newaxis, :]
        self.targets = y_raw[self.valid_indices].astype(np.float32)
        self.patient_keys = (
            df_labels["patient_key"].iloc[self.valid_indices].tolist()
            if "patient_key" in df_labels.columns
            else ["UNKNOWN"] * len(self.valid_indices)
        )
        self.lengths = np.ones(len(self.valid_indices), dtype=np.int32)

    def __len__(self) -> int:
        return len(self.valid_indices)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return {
            "sequence": self.x[idx],
            "label": float(self.targets[idx]),
            "patient_key": self.patient_keys[idx],
            "length": 1,
        }

    @property
    def feature_dim(self) -> int:
        return self.x.shape[-1]
