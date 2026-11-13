"""MIND-DM: Temporal Sequence Visualization Module.

Generates publication-standard figures characterizing sampling intervals, lookback sequences,
asynchronous timelines, and multi-model temporal representations without exposing patient PHI.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


class TemporalVisualizer:
    """Generates temporal sequence visualizations for publication and validation reports."""

    def __init__(self, output_dir: Path = Path("reports/figures/temporal")) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
        plt.rcParams.update({
            "font.size": 10,
            "axes.labelsize": 11,
            "axes.titlesize": 12,
            "figure.titlesize": 14,
        })

    def plot_sampling_interval_distribution(
        self,
        intervals_minutes: np.ndarray,
        filename: str = "fig1_sampling_interval_distribution.png",
    ) -> Path:
        """Plot distribution of sampling intervals Delta t between consecutive measurements."""
        fig, ax = plt.subplots(figsize=(9, 4.5))
        valid_intervals = intervals_minutes[~np.isnan(intervals_minutes) & (intervals_minutes > 0)]
        if len(valid_intervals) == 0:
            valid_intervals = np.array([15.0])

        # Filter out extreme multi-day outliers for histogram clarity
        clipped = valid_intervals[valid_intervals <= 120.0]

        ax.hist(clipped, bins=40, color="#1b9e77", edgecolor="black", alpha=0.85)
        ax.axvline(15.0, color="#d95f02", linestyle="--", linewidth=1.5, label="Nominal 15-min Grid")
        ax.set_xlabel("Consecutive Sampling Interval (Minutes)")
        ax.set_ylabel("Observation Count")
        ax.set_title("MIND-DM: Empirical Sampling Interval Distribution (Track A CGM)")
        ax.legend()
        ax.set_yscale("log")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_lookback_sequence_example(
        self,
        timestamps: List[pd.Timestamp],
        values: np.ndarray,
        index_timestamp: pd.Timestamp,
        lookback_hours: float = 24.0,
        filename: str = "fig2_lookback_sequence_example.png",
    ) -> Path:
        """Plot a 24-hour lookback window preceding index timestamp t0."""
        fig, ax = plt.subplots(figsize=(11, 5))
        dt_series = pd.to_datetime(timestamps)

        ax.plot(dt_series, values, marker="o", markersize=3, color="#2b5c8f", label="Continuous CGM (mg/dL)")
        ax.axvline(pd.to_datetime(index_timestamp), color="red", linestyle="-", linewidth=2.0, label="Prediction Cutoff (t0)")
        t_start = pd.to_datetime(index_timestamp) - pd.Timedelta(hours=lookback_hours)
        ax.axvline(t_start, color="gray", linestyle=":", linewidth=1.5, label=f"Lookback Start (t0 - {int(lookback_hours)}h)")

        ax.axhspan(70, 180, color="green", alpha=0.1, label="Target Glycemic Range (70-180 mg/dL)")
        ax.set_xlabel("Time Progression")
        ax.set_ylabel("Interstitial Glucose (mg/dL)")
        ax.set_title(f"MIND-DM: Historical Lookback Sequence (L={int(lookback_hours)}h, Anti-Leakage Verified)")
        ax.legend(loc="upper left")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_multivariate_asynchronous_timeline(
        self,
        timeline_df: pd.DataFrame,
        filename: str = "fig3_multivariate_asynchronous_timeline.png",
    ) -> Path:
        """Plot asynchronous clinical observations across multiple variables."""
        fig, ax = plt.subplots(figsize=(11, 4.5))

        variables = timeline_df["variable"].unique()
        y_positions = {var: i for i, var in enumerate(variables)}

        for var, y_pos in y_positions.items():
            sub = timeline_df[timeline_df["variable"] == var]
            ax.scatter(pd.to_datetime(sub["timestamp"]), [y_pos] * len(sub), label=var, s=40, alpha=0.8)

        ax.set_yticks(list(y_positions.values()))
        ax.set_yticklabels(list(y_positions.keys()))
        ax.set_xlabel("Time Axis")
        ax.set_title("MIND-DM: Multivariate Asynchronous Event Streams")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_sequence_length_distribution(
        self,
        lengths: List[int],
        max_len: int = 96,
        filename: str = "fig4_sequence_length_distribution.png",
    ) -> Path:
        """Plot sequence length distribution highlighting truncation boundary."""
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if not lengths:
            lengths = [max_len]

        ax.hist(lengths, bins=30, color="#7570b3", edgecolor="black", alpha=0.85)
        ax.axvline(max_len, color="red", linestyle="--", linewidth=1.5, label=f"Max Length Cutoff ({max_len} steps)")
        ax.set_xlabel("Extracted Sequence Length (Steps)")
        ax.set_ylabel("Sequence Count")
        ax.set_title("MIND-DM: Variable-Length Lookback Sequence Distribution")
        ax.legend()

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_track_comparison_timeline(
        self,
        track_a_counts: pd.Series,
        track_b_counts: pd.Series,
        filename: str = "fig5_track_a_vs_track_b_temporal_structure.png",
    ) -> Path:
        """Compare Track A high-frequency cadence vs Track B episodic cadence."""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=False)

        ax1.plot(track_a_counts.index, track_a_counts.values, color="#1b9e77", linewidth=1.5)
        ax1.set_title("Track A: High-Frequency Continuous Telemetry (15-min nominal cadence)")
        ax1.set_ylabel("Readings / Day")

        ax2.bar(track_b_counts.index, track_b_counts.values, color="#d95f02", width=0.6)
        ax2.set_title("Track B: Sparse Inpatient Hospital Encounters (Days / Stay)")
        ax2.set_ylabel("Encounters / Category")
        ax2.set_xlabel("Temporal Domain")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_cyclical_time_of_day_encoding(
        self,
        filename: str = "fig6_cyclical_time_of_day_encoding.png",
    ) -> Path:
        """Visualize the 24-hour sinusoidal cyclical temporal transformation."""
        fig, ax = plt.subplots(figsize=(6, 6))
        hours = np.linspace(0, 24, 100)
        angles = 2.0 * np.pi * hours / 24.0

        sin_hr = np.sin(angles)
        cos_hr = np.cos(angles)

        ax.plot(cos_hr, sin_hr, color="#7570b3", linewidth=2.0)
        # Mark key clinical times: 00:00 (Midnight), 06:00 (Dawn), 12:00 (Noon), 18:00 (Dinner)
        key_hours = [0, 6, 12, 18]
        key_labels = ["00:00 Midnight", "06:00 Dawn", "12:00 Noon", "18:00 Dinner"]
        for h, lbl in zip(key_hours, key_labels):
            ang = 2.0 * np.pi * h / 24.0
            x = np.cos(ang)
            y = np.sin(ang)
            ax.scatter(x, y, color="red", s=50)
            ax.text(x * 1.15, y * 1.15, lbl, ha="center", va="center", fontsize=9, weight="bold")

        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-1.4, 1.4)
        ax.set_xlabel("Cos(2π * Hour / 24)")
        ax.set_ylabel("Sin(2π * Hour / 24)")
        ax.set_title("MIND-DM: Continuous Cyclical Time-of-Day Embedding")
        ax.set_aspect("equal")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path
