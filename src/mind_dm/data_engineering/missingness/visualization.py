"""MIND-DM: Missingness Visualization Module.

Generates publication-quality charts and heatmaps characterizing missingness
topologies, elapsed times, and observation processes without exposing patient PHI.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import matplotlib
matplotlib.use("Agg")  # Non-interactive headless backend
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


class MissingnessVisualizer:
    """Generates publication-standard exploratory and methodological missingness figures."""

    def __init__(self, output_dir: Path = Path("reports/figures/missingness")) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        # Apply standard clean styling
        plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
        plt.rcParams.update({
            "font.size": 10,
            "axes.labelsize": 11,
            "axes.titlesize": 12,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "figure.titlesize": 14,
        })

    def plot_variable_missingness_rates(
        self,
        rates_dict: Dict[str, float],
        filename: str = "fig1_variable_missingness_rates.png",
    ) -> Path:
        """Plot variable-wise missingness rates."""
        fig, ax = plt.subplots(figsize=(10, 5))
        vars_sorted = sorted(rates_dict.items(), key=lambda x: x[1], reverse=True)
        names = [x[0] for x in vars_sorted]
        pcts = [x[1] * 100 for x in vars_sorted]

        bars = ax.barh(names, pcts, color="#2b5c8f", edgecolor="black", alpha=0.85)
        ax.set_xlim(0, 105)
        ax.set_xlabel("Missingness Rate (%)")
        ax.set_title("MIND-DM: Variable-Wise Missingness Profile")

        for bar in bars:
            w = bar.get_width()
            ax.text(w + 1.0, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=9)

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_consecutive_run_distribution(
        self,
        run_lengths: List[int],
        filename: str = "fig2_consecutive_missing_run_lengths.png",
    ) -> Path:
        """Plot distribution of consecutive missing run lengths."""
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if not run_lengths:
            run_lengths = [0]

        filtered_runs = [r for r in run_lengths if r > 0]
        if not filtered_runs:
            filtered_runs = [1]

        ax.hist(filtered_runs, bins=range(1, max(filtered_runs) + 2), color="#d95f02", edgecolor="black", align="left", alpha=0.8)
        ax.set_xlabel("Consecutive Missing Run Length (Samples)")
        ax.set_ylabel("Frequency (Episodes)")
        ax.set_title("MIND-DM: Distribution of Consecutive Sensor Missing Runs")
        ax.set_yscale("log")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_comissingness_heatmap(
        self,
        phi_matrix: pd.DataFrame,
        filename: str = "fig3_comissingness_correlation_heatmap.png",
    ) -> Path:
        """Plot pairwise co-missingness correlation heatmap."""
        fig, ax = plt.subplots(figsize=(8, 6.5))
        sns.heatmap(
            phi_matrix,
            annot=True,
            fmt=".2f",
            cmap="vlag",
            vmin=-1.0,
            vmax=1.0,
            center=0.0,
            square=True,
            cbar_kws={"label": "Phi Correlation Coefficient (φ)"},
            ax=ax,
        )
        ax.set_title("MIND-DM: Multivariate Co-Missingness Correlation Matrix")
        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_elapsed_time_distribution(
        self,
        deltas: np.ndarray,
        time_unit: str = "minutes",
        filename: str = "fig4_elapsed_time_distribution.png",
    ) -> Path:
        """Plot distribution of elapsed time Delta since prior observation."""
        fig, ax = plt.subplots(figsize=(9, 4.5))
        valid_deltas = deltas[~np.isnan(deltas) & (deltas > 0)]

        if len(valid_deltas) == 0:
            valid_deltas = np.array([15.0])

        ax.hist(valid_deltas, bins=40, color="#7570b3", edgecolor="black", alpha=0.85)
        ax.set_xlabel(f"Elapsed Time Δ since Prior Observation ({time_unit})")
        ax.set_ylabel("Observation Count")
        ax.set_title(f"MIND-DM: Empirical Distribution of Elapsed Time (Δ)")
        ax.set_yscale("log")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_patient_observation_mask(
        self,
        mask_matrix: np.ndarray,
        patient_labels: List[str],
        filename: str = "fig5_patient_by_time_observation_mask.png",
    ) -> Path:
        """Plot patient-by-time observation grid for a cohort sample."""
        fig, ax = plt.subplots(figsize=(11, 6))
        cmap = matplotlib.colors.ListedColormap(["#f0f0f0", "#1b9e77"])
        sns.heatmap(
            mask_matrix,
            cmap=cmap,
            cbar=False,
            yticklabels=patient_labels,
            xticklabels=False,
            ax=ax,
        )
        ax.set_xlabel("Longitudinal Time Progression (Chronological Steps)")
        ax.set_ylabel("Pseudonymous Research Participant")
        ax.set_title("MIND-DM: Patient-by-Time Observation Mask Grid (Green=Observed, Grey=Missing)")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path

    def plot_time_of_day_missingness(
        self,
        hourly_missingness: pd.Series,
        filename: str = "fig6_missingness_by_time_of_day.png",
    ) -> Path:
        """Plot missingness rate by hour of the day."""
        fig, ax = plt.subplots(figsize=(10, 4.5))
        hours = hourly_missingness.index
        rates = hourly_missingness.values * 100

        ax.plot(hours, rates, marker="o", color="#e7298a", linewidth=2.0)
        ax.fill_between(hours, rates, color="#e7298a", alpha=0.15)
        ax.set_xticks(range(0, 24))
        ax.set_xlabel("Hour of Day (24-Hour Local Hospital Time)")
        ax.set_ylabel("Missingness Rate (%)")
        ax.set_title("MIND-DM: Diurnal Sensor Missingness Pattern (Circadian Profile)")

        plt.tight_layout()
        out_path = self.output_dir / filename
        plt.savefig(out_path, dpi=300)
        plt.close(fig)
        return out_path
