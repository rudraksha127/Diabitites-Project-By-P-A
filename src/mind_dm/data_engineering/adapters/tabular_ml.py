"""MIND-DM: Adapter 1 — Statistical & Traditional ML Adapter.

Flattens longitudinal sequences or formats clinical encounters into tabular matrices
with explicit missingness indicators, scaled continuous variables, and encoded categoricals.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class TabularMLAdapter:
    """Transforms clinical records and CGM sequences into tabular feature matrices."""

    @staticmethod
    def extract_cgm_tabular_features(
        sequence_values: np.ndarray,
        time_deltas: np.ndarray,
        quality_scores: np.ndarray,
    ) -> Dict[str, float]:
        """Compute summary statistical features across a lookback window."""
        valid_vals = sequence_values[~np.isnan(sequence_values)]
        if len(valid_vals) == 0:
            return {
                "mean_glucose": np.nan,
                "median_glucose": np.nan,
                "std_glucose": np.nan,
                "cv_glucose": np.nan,
                "min_glucose": np.nan,
                "max_glucose": np.nan,
                "last_glucose": np.nan,
                "tir_70_180": np.nan,
                "tbr_lt_70": np.nan,
                "tar_gt_180": np.nan,
                "missingness_ratio": 1.0,
                "mean_quality_score": np.nan,
            }

        mean_g = float(np.mean(valid_vals))
        std_g = float(np.std(valid_vals))
        cv_g = (std_g / mean_g * 100.0) if mean_g > 1e-4 else 0.0

        tir = float(np.mean((valid_vals >= 70.0) & (valid_vals <= 180.0)))
        tbr = float(np.mean(valid_vals < 70.0))
        tar = float(np.mean(valid_vals > 180.0))
        miss_ratio = float(np.mean(np.isnan(sequence_values)))
        mean_qual = float(np.mean(quality_scores)) if len(quality_scores) > 0 else 1.0

        return {
            "mean_glucose": mean_g,
            "median_glucose": float(np.median(valid_vals)),
            "std_glucose": std_g,
            "cv_glucose": cv_g,
            "min_glucose": float(np.min(valid_vals)),
            "max_glucose": float(np.max(valid_vals)),
            "last_glucose": float(valid_vals[-1]),
            "tir_70_180": tir,
            "tbr_lt_70": tbr,
            "tar_gt_180": tar,
            "missingness_ratio": miss_ratio,
            "mean_quality_score": mean_qual,
        }

    @staticmethod
    def transform_track_b_tabular(
        df_encounters: pd.DataFrame,
        numeric_cols: List[str],
        categorical_cols: List[str],
        fitted_scalers: Optional[Dict[str, Any]] = None,
        fitted_encoders: Optional[Dict[str, Any]] = None,
    ) -> Tuple[np.ndarray, List[str]]:
        """Assemble scaled numeric and one-hot categorical features into a 2D matrix."""
        feature_names: List[str] = []
        feature_arrays: List[np.ndarray] = []

        # Process numerics
        for col in numeric_cols:
            if col in df_encounters.columns:
                raw_col = df_encounters[col].to_numpy(dtype=np.float64)
                if fitted_scalers and col in fitted_scalers:
                    scaled_col = fitted_scalers[col].transform(raw_col)
                else:
                    scaled_col = raw_col
                feature_arrays.append(scaled_col.reshape(-1, 1))
                feature_names.append(col)

                # Add missingness indicator
                nan_mask = np.isnan(raw_col).astype(np.float32).reshape(-1, 1)
                feature_arrays.append(nan_mask)
                feature_names.append(f"{col}_is_missing")

        # Process categoricals
        for col in categorical_cols:
            if col in df_encounters.columns:
                raw_cats = df_encounters[col].values
                if fitted_encoders and col in fitted_encoders:
                    enc_matrix = fitted_encoders[col].transform(raw_cats)
                    vocab = fitted_encoders[col].category_to_idx
                    inv_vocab = {v: k for k, v in vocab.items()}
                    for k in range(enc_matrix.shape[1]):
                        feature_names.append(f"{col}_{inv_vocab.get(k, k)}")
                else:
                    # Fallback simple one-hot
                    dummies = pd.get_dummies(df_encounters[col], prefix=col)
                    enc_matrix = dummies.to_numpy(dtype=np.float32)
                    feature_names.extend(dummies.columns.tolist())

                feature_arrays.append(enc_matrix)

        if len(feature_arrays) == 0:
            return np.empty((len(df_encounters), 0)), []

        X_matrix = np.hstack(feature_arrays)
        return X_matrix, feature_names
