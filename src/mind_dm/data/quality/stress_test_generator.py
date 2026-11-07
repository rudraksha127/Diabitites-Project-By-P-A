"""MIND-DM: Synthetic Stress-Test & Missingness Simulation Generator.

Enables reproducible benchmarking by simulating controlled clinical missingness,
sensor telemetry dropouts, nocturnal compression artifacts, and measurement noise
without corrupting authentic baseline datasets.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


class StressTestGenerator:
    """Generates synthetic missingness and telemetry noise scenarios for stress testing."""

    @staticmethod
    def simulate_mcar_dropout(
        df: pd.DataFrame,
        target_col: str,
        dropout_prob: float = 0.15,
        seed: int = 42,
    ) -> pd.DataFrame:
        """Simulates Missing Completely At Random (MCAR) by dropping readings with uniform probability."""
        rng = np.random.default_rng(seed)
        df_out = df.copy()
        mask = rng.random(len(df_out)) < dropout_prob
        df_out.loc[mask, target_col] = np.nan
        df_out["synthetic_mcar_mask"] = mask.astype(int)
        return df_out

    @staticmethod
    def simulate_mar_state_dependent(
        df: pd.DataFrame,
        target_col: str,
        covariate_col: str,
        threshold: float,
        prob_high: float = 0.30,
        prob_low: float = 0.05,
        seed: int = 42,
    ) -> pd.DataFrame:
        """Simulates Missing At Random (MAR) where missingness probability depends on an observed covariate."""
        rng = np.random.default_rng(seed)
        df_out = df.copy()
        cov_vals = df_out[covariate_col].values

        probs = np.where(cov_vals >= threshold, prob_high, prob_low)
        mask = rng.random(len(df_out)) < probs
        df_out.loc[mask, target_col] = np.nan
        df_out["synthetic_mar_mask"] = mask.astype(int)
        return df_out

    @staticmethod
    def simulate_cgm_burst_dropout(
        df: pd.DataFrame,
        burst_duration_epochs: int = 16,  # 16 epochs of 15-min = 4 hours
        num_bursts: int = 2,
        target_col: str = "glucose",
        seed: int = 42,
    ) -> pd.DataFrame:
        """Simulates realistic continuous sensor loss (e.g. sensor detachment, warmup, shower)."""
        rng = np.random.default_rng(seed)
        df_out = df.copy()
        n = len(df_out)
        burst_mask = np.zeros(n, dtype=int)

        if n > burst_duration_epochs * 2:
            start_candidates = rng.choice(
                range(0, n - burst_duration_epochs),
                size=min(num_bursts, n // burst_duration_epochs),
                replace=False,
            )
            for start in start_candidates:
                burst_mask[start : start + burst_duration_epochs] = 1

        df_out.loc[burst_mask == 1, target_col] = np.nan
        df_out["synthetic_burst_dropout_mask"] = burst_mask
        return df_out

    @staticmethod
    def inject_sensor_noise(
        df: pd.DataFrame,
        target_col: str = "glucose",
        noise_std: float = 5.0,
        seed: int = 42,
    ) -> pd.DataFrame:
        """Adds zero-mean Gaussian electronic/interstitial sensor noise to continuous readings."""
        rng = np.random.default_rng(seed)
        df_out = df.copy()
        noise = rng.normal(0.0, noise_std, size=len(df_out))
        df_out[target_col] = np.where(df_out[target_col].notna(), df_out[target_col] + noise, np.nan)
        df_out["synthetic_noise_std"] = noise_std
        return df_out

    @staticmethod
    def inject_pisa_compression(
        df: pd.DataFrame,
        start_idx: int,
        duration_epochs: int = 4,
        depression_factor: float = 0.5,
        target_col: str = "glucose",
    ) -> pd.DataFrame:
        """Injects a transient nocturnal pressure-induced sensor attenuation (PISA) trough."""
        df_out = df.copy()
        end_idx = min(start_idx + duration_epochs, len(df_out))
        for idx in range(start_idx, end_idx):
            if not np.isnan(df_out.loc[idx, target_col]):
                df_out.loc[idx, target_col] = round(df_out.loc[idx, target_col] * depression_factor, 1)
        df_out["synthetic_pisa_injected"] = 0
        df_out.loc[start_idx:end_idx-1, "synthetic_pisa_injected"] = 1
        return df_out
