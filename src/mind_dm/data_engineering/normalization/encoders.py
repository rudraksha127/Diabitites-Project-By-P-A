"""MIND-DM: Categorical Encoding Module.

Implements split-aware categorical feature encoders that assign unknown tokens
to out-of-vocabulary levels occurring in validation or test partitions.
"""

from typing import Any, Dict, List, Optional, Union
import numpy as np
import pandas as pd


class SplitAwareCategoricalEncoder:
    """Categorical encoder fitted strictly on training data."""

    def __init__(self, unknown_token: str = "<UNKNOWN>", mode: str = "ONE_HOT") -> None:
        self.unknown_token = unknown_token
        self.mode = mode.upper()  # 'ONE_HOT' or 'ORDINAL'
        self.is_fitted = False
        self.category_to_idx: Dict[str, int] = {}
        self.idx_to_category: Dict[int, str] = {}

    def fit(self, categories: Union[List[str], pd.Series, np.ndarray]) -> "SplitAwareCategoricalEncoder":
        """Fit vocabulary on training categories."""
        unique_cats = sorted(list({str(c) for c in categories if pd.notna(c) and str(c) != ""}))

        # Reserve 0 for unknown token
        self.category_to_idx = {self.unknown_token: 0}
        self.idx_to_category = {0: self.unknown_token}

        for i, cat in enumerate(unique_cats, start=1):
            self.category_to_idx[cat] = i
            self.idx_to_category[i] = cat

        self.is_fitted = True
        return self

    def transform(self, categories: Union[List[str], pd.Series, np.ndarray]) -> np.ndarray:
        """Encode categories into integers or one-hot vectors."""
        if not self.is_fitted:
            raise RuntimeError("SplitAwareCategoricalEncoder must be fitted before transforming.")

        indices = [
            self.category_to_idx.get(str(c), 0) if pd.notna(c) else 0
            for c in categories
        ]
        idx_arr = np.array(indices, dtype=np.int32)

        if self.mode == "ORDINAL":
            return idx_arr

        # One-hot encoding
        n = len(idx_arr)
        num_classes = len(self.category_to_idx)
        one_hot = np.zeros((n, num_classes), dtype=np.float32)
        one_hot[np.arange(n), idx_arr] = 1.0
        return one_hot

    def to_dict(self) -> Dict[str, Any]:
        """Serialize vocabulary."""
        return {
            "mode": self.mode,
            "unknown_token": self.unknown_token,
            "vocab_size": len(self.category_to_idx),
            "category_to_idx": self.category_to_idx,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SplitAwareCategoricalEncoder":
        """Reconstruct encoder from serialized dict."""
        encoder = cls(unknown_token=data["unknown_token"], mode=data["mode"])
        encoder.category_to_idx = data["category_to_idx"]
        encoder.idx_to_category = {int(v): k for k, v in data["category_to_idx"].items()}
        encoder.is_fitted = True
        return encoder
