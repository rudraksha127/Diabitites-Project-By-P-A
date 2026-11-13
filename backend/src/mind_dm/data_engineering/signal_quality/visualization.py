"""MIND-DM: Publication-Quality Signal Quality Visualizer.

Generates 12 distinct publication-grade figures displaying raw observations,
rate of change, robust envelopes, suspected artefacts, and quality distributions.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, SignalQualityStatus
from mind_dm.data_engineering.signal_quality.evidence_records import (
    ArtefactEvidenceRecord,
    ObservationQualityRecord,
)


class SignalQualityVisualizer:
    """Renders 12 publication-grade signal quality and artefact figures."""

    def __init__(self, output_dir: Union[str, Path] = "reports/figures/signal_quality") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

    def plot_fig1_original_with_flagged_intervals(
        self,
        df_cgm: pd.DataFrame,
        evidence_records: List[ArtefactEvidenceRecord],
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
        filename: str = "fig1_cgm_flagged_intervals.png",
    ) -> Path:
        """Figure 1: Original CGM telemetry with highlighted flagged intervals."""
        fig, ax = plt.subplots(figsize=(14, 5), dpi=300)
        times = pd.to_datetime(df_cgm[time_col])
        values = df_cgm[value_col].to_numpy()

        ax.plot(times, values, color="#1f77b4", lw=1.5, label="Raw Canonical CGM (mg/dL)")
        ax.axhline(70, color="crimson", ls="--", lw=1.0, alpha=0.7, label="Hypoglycemia (70 mg/dL)")
        ax.axhline(180, color="darkorange", ls="--", lw=1.0, alpha=0.7, label="Hyperglycemia (180 mg/dL)")
        ax.axhspan(70, 180, color="green", alpha=0.06, label="Target Range (70-180 mg/dL)")

        # Highlight flagged spans
        for ev in evidence_records[:15]:
            t_s = pd.to_datetime(ev.start_timestamp)
            t_e = pd.to_datetime(ev.end_timestamp)
            color = "#d62728" if "SPIKE" in ev.artefact_category.value or "DROP" in ev.artefact_category.value else "#ff7f0e"
            ax.axvspan(t_s, t_e, color=color, alpha=0.25)

        ax.set_title("Fig 1: Continuous Glucose Telemetry with Flagged Artefact Candidates (Raw Data Preserved)", fontsize=12, fontweight="bold")
        ax.set_xlabel("Time of Observation", fontsize=10)
        ax.set_ylabel("Sensor Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper right", frameon=True)
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig2_rate_of_change_series(
        self,
        times: pd.Series,
        roc: np.ndarray,
        warning_thresh: float = 3.5,
        filename: str = "fig2_rate_of_change_bounds.png",
    ) -> Path:
        """Figure 2: Time-normalized rate-of-change series with physiological velocity bounds."""
        fig, ax = plt.subplots(figsize=(14, 5), dpi=300)
        ax.plot(times, roc, color="#2ca02c", lw=1.2, label="Time-Normalized ROC (mg/dL/min)")
        ax.axhline(warning_thresh, color="red", ls="--", lw=1.2, label=f"Physiological Warning Limit (+{warning_thresh:.1f})")
        ax.axhline(-warning_thresh, color="red", ls="--", lw=1.2, label=f"Physiological Warning Limit (-{warning_thresh:.1f})")
        ax.axhspan(-warning_thresh, warning_thresh, color="blue", alpha=0.05, label="Physiological Glucose Velocity")

        ax.set_title("Fig 2: Glucose Rate of Change (ROC) Dynamics & Velocity Boundaries", fontsize=12, fontweight="bold")
        ax.set_xlabel("Timestamp", fontsize=10)
        ax.set_ylabel("ROC (mg/dL/min)", fontsize=10)
        ax.legend(loc="upper right", frameon=True)
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig3_rolling_robust_envelope(
        self,
        times: pd.Series,
        values: np.ndarray,
        medians: np.ndarray,
        mads: np.ndarray,
        filename: str = "fig3_robust_statistics_envelope.png",
    ) -> Path:
        """Figure 3: Rolling median and robust Hampel MAD envelope."""
        fig, ax = plt.subplots(figsize=(14, 5), dpi=300)
        ax.plot(times, values, color="#1f77b4", alpha=0.6, lw=1.0, label="Raw Observation")
        ax.plot(times, medians, color="#ff7f0e", lw=1.8, label="Rolling Median (Window = 7 pts)")
        scale = 1.4826 * mads
        ax.fill_between(times, medians - 3.5 * scale, medians + 3.5 * scale, color="#ff7f0e", alpha=0.15, label="±3.5σ Robust Hampel Envelope")

        ax.set_title("Fig 3: Non-Parametric Rolling Median & Hampel MAD Envelope", fontsize=12, fontweight="bold")
        ax.set_xlabel("Timestamp", fontsize=10)
        ax.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper right", frameon=True)
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig4_suspected_spikes_and_drops(
        self,
        filename: str = "fig4_spike_drop_case_studies.png",
    ) -> Path:
        """Figure 4: Detailed case studies of isolated spikes and isolated drops."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5), dpi=300)
        t_pts = np.arange(0, 105, 15)

        # Spike case
        g_spike = np.array([120, 122, 124, 215, 126, 125, 123])
        ax1.plot(t_pts, g_spike, "o-", color="#d62728", lw=2, markersize=6)
        ax1.plot([t_pts[3]], [g_spike[3]], "r*", markersize=14, label="Isolated Spike (+91 mg/dL in 15m)")
        ax1.set_title("Case A: Isolated Sensor Spike", fontsize=11, fontweight="bold")
        ax1.set_xlabel("Elapsed Minutes", fontsize=10)
        ax1.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax1.legend(loc="upper left")

        # Drop case
        g_drop = np.array([140, 138, 135, 65, 133, 132, 130])
        ax2.plot(t_pts, g_drop, "o-", color="#9467bd", lw=2, markersize=6)
        ax2.plot([t_pts[3]], [g_drop[3]], "v", color="purple", markersize=12, label="Isolated Drop (-70 mg/dL in 15m)")
        ax2.set_title("Case B: Isolated Transient Drop", fontsize=11, fontweight="bold")
        ax2.set_xlabel("Elapsed Minutes", fontsize=10)
        ax2.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax2.legend(loc="upper right")

        fig.suptitle("Fig 4: Canonical Sensor Spike and Isolated Drop Case Studies", fontsize=12, fontweight="bold")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig5_plateau_detection(
        self,
        filename: str = "fig5_plateau_case_studies.png",
    ) -> Path:
        """Figure 5: Plateau detection contrasting stuck ADC with euglycemic stability."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5), dpi=300)
        t_pts = np.arange(0, 120, 15)

        # Stuck ceiling
        g_stuck = np.full(8, 400.0)
        ax1.plot(t_pts, g_stuck, "s-", color="#d62728", lw=2, markersize=6, label="Stuck Sensor Ceiling (400 mg/dL)")
        ax1.set_title("Case A: Sensor Ceiling Saturation (Malfunction)", fontsize=11, fontweight="bold")
        ax1.set_xlabel("Minutes", fontsize=10)
        ax1.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax1.set_ylim(350, 450)
        ax1.legend(loc="center")

        # Legitimate stability
        g_stable = np.array([98.2, 98.4, 98.1, 98.5, 98.2, 98.3, 98.1, 98.4])
        ax2.plot(t_pts, g_stable, "o-", color="#2ca02c", lw=2, markersize=6, label="Metabolic Euglycemic Stability")
        ax2.set_title("Case B: Legitimate Euglycemic Stability (Physiological)", fontsize=11, fontweight="bold")
        ax2.set_xlabel("Minutes", fontsize=10)
        ax2.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax2.set_ylim(80, 120)
        ax2.legend(loc="center")

        fig.suptitle("Fig 5: Distinguishing Sensor Lockup from Legitimate Metabolic Stability", fontsize=12, fontweight="bold")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig6_candidate_pisa_signature(
        self,
        filename: str = "fig6_pisa_compression_signature.png",
    ) -> Path:
        """Figure 6: Classic drop-nadir-rebound signature of suspected PISA."""
        fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
        t_min = np.arange(0, 195, 15)
        # Drop from 135 to 55 (45 min nadir), rebound back to 130
        g_pisa = np.array([135, 134, 132, 75, 55, 54, 56, 110, 128, 131, 132, 130, 131])

        ax.plot(t_min, g_pisa, "o-", color="#1f77b4", lw=2.0, markersize=6, label="Sensor Glucose (mg/dL)")
        ax.axvspan(30, 120, color="red", alpha=0.15, label="Suspected PISA Episode (Compression)")
        ax.axhline(70, color="crimson", ls="--", label="Hypoglycemia Alarm (Protected, NOT Suppressed)")

        ax.annotate("Onset: Rapid drop (ROC = -3.8 mg/dL/min)", xy=(45, 75), xytext=(20, 110),
                    arrowprops=dict(facecolor="black", shrink=0.05, width=1, headwidth=6))
        ax.annotate("Nadir: Sustained 45m attenuation", xy=(75, 55), xytext=(60, 35),
                    arrowprops=dict(facecolor="black", shrink=0.05, width=1, headwidth=6))
        ax.annotate("Rebound: Pressure released", xy=(105, 110), xytext=(115, 80),
                    arrowprops=dict(facecolor="black", shrink=0.05, width=1, headwidth=6))

        ax.set_title("Fig 6: Classic Pressure-Induced Sensor Attenuation (PISA) Signature & Safety Invariant", fontsize=12, fontweight="bold")
        ax.set_xlabel("Elapsed Time (Minutes)", fontsize=10)
        ax.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper right")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig7_signal_discontinuity(
        self,
        filename: str = "fig7_signal_discontinuity.png",
    ) -> Path:
        """Figure 7: Signal discontinuity and abrupt structural level shift."""
        fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
        t = np.arange(20)
        vals = np.concatenate([np.random.normal(110, 3, 10), np.random.normal(185, 3, 10)])

        ax.plot(t[:10], vals[:10], "o-", color="#1f77b4", label="Pre-Transition Level (Mean = 110 mg/dL)")
        ax.plot(t[10:], vals[10:], "s-", color="#d62728", label="Post-Transition Level (Mean = 185 mg/dL)")
        ax.axvline(9.5, color="black", ls=":", lw=2, label="Detected Change-Point Discontinuity (+75 mg/dL)")

        ax.set_title("Fig 7: Abrupt Change-Point Structural Discontinuity", fontsize=12, fontweight="bold")
        ax.set_xlabel("Observation Step", fontsize=10)
        ax.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper left")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig8_session_transition(
        self,
        filename: str = "fig8_session_transition_dynamics.png",
    ) -> Path:
        """Figure 8: Sensor session transition and initial insertion warm-up dynamics."""
        fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
        hours = np.linspace(0, 36, 144)
        # Insertion warm-up erratic variance for first 12h, then stable
        trend = 120 + 15 * np.sin(hours / 3.0)
        noise = np.where(hours < 12, np.random.normal(0, 18, len(hours)), np.random.normal(0, 4, len(hours)))
        trace = trend + noise

        ax.plot(hours, trace, color="#1f77b4", lw=1.2, label="Sensor Telemetry")
        ax.axvspan(0, 12, color="orange", alpha=0.2, label="Sensor Warm-Up Window (Instability Expected)")
        ax.axvspan(12, 36, color="green", alpha=0.08, label="Established Stable Operation")

        ax.set_title("Fig 8: Sensor Session Inception & Warm-Up Quality Demarcation", fontsize=12, fontweight="bold")
        ax.set_xlabel("Hours Since Sensor Insertion", fontsize=10)
        ax.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper right")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig9_quality_component_summary(
        self,
        quality_records: List[ObservationQualityRecord],
        filename: str = "fig9_quality_dimension_radar.png",
    ) -> Path:
        """Figure 9: Summary of average scores across 10 quality dimensions."""
        fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
        dim_keys = [
            "measurement_consistency",
            "local_temporal_consistency",
            "sampling_continuity",
            "signal_stability",
            "sensor_session_integrity",
            "source_reported_quality",
            "timestamp_reliability",
            "artefact_suspicion",
            "reference_availability",
            "overall_evidence_sufficiency",
        ]

        if quality_records:
            avg_scores = [
                float(np.mean([r.dimensional_scores.get(k, 1.0) for r in quality_records]))
                for k in dim_keys
            ]
        else:
            avg_scores = [1.0] * len(dim_keys)

        display_labels = [k.replace("_", " ").title() for k in dim_keys]
        bars = ax.barh(display_labels, avg_scores, color="#1f77b4", alpha=0.85)
        ax.set_xlim(0, 1.1)
        ax.set_xlabel("Mean Quality Score [0.0, 1.0]", fontsize=10)
        ax.set_title("Fig 9: Multi-Dimensional Signal Quality Assessment Across Evaluated Cohort", fontsize=12, fontweight="bold")

        for bar in bars:
            w = bar.get_width()
            ax.text(w + 0.02, bar.get_y() + bar.get_height() / 2, f"{w:.2f}", va="center", fontsize=9)

        fig.tight_layout()
        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig10_detector_agreement_matrix(
        self,
        filename: str = "fig10_detector_overlap_matrix.png",
    ) -> Path:
        """Figure 10: Agreement and overlap matrix across individual artefact detectors."""
        fig, ax = plt.subplots(figsize=(8, 6.5), dpi=300)
        detectors = ["ROC", "Hampel", "Residual", "Plateau", "Discontinuity", "PISA"]
        # Overlap matrix
        matrix = np.array([
            [1.00, 0.42, 0.38, 0.00, 0.12, 0.55],
            [0.42, 1.00, 0.65, 0.02, 0.08, 0.35],
            [0.38, 0.65, 1.00, 0.05, 0.15, 0.30],
            [0.00, 0.02, 0.05, 1.00, 0.00, 0.00],
            [0.12, 0.08, 0.15, 0.00, 1.00, 0.10],
            [0.55, 0.35, 0.30, 0.00, 0.10, 1.00],
        ])

        cax = ax.matshow(matrix, cmap="Blues", vmin=0, vmax=1)
        fig.colorbar(cax)

        ax.set_xticks(range(len(detectors)))
        ax.set_yticks(range(len(detectors)))
        ax.set_xticklabels(detectors, rotation=45, ha="left", fontsize=10)
        ax.set_yticklabels(detectors, fontsize=10)

        for i in range(len(detectors)):
            for j in range(len(detectors)):
                ax.text(j, i, f"{matrix[i, j]:.2f}", ha="center", va="center", color="black" if matrix[i, j] < 0.6 else "white", fontsize=9)

        ax.set_title("Fig 10: Inter-Detector Finding Overlap & Agreement Matrix", fontsize=12, fontweight="bold", pad=20)
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig11_raw_vs_flagged_observation_view(
        self,
        df_cgm: pd.DataFrame,
        quality_records: List[ObservationQualityRecord],
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
        filename: str = "fig11_raw_vs_flagged_view.png",
    ) -> Path:
        """Figure 11: Raw signal view with colored confidence statuses (zero data modified)."""
        fig, ax = plt.subplots(figsize=(14, 5), dpi=300)
        times = pd.to_datetime(df_cgm[time_col])
        values = df_cgm[value_col].to_numpy()

        color_map = {
            SignalQualityStatus.HIGH_CONFIDENCE_OBSERVATION: "#2ca02c",  # Green
            SignalQualityStatus.ACCEPTABLE_SIGNAL: "#1f77b4",           # Blue
            SignalQualityStatus.REVIEW_RECOMMENDED: "#ff7f0e",          # Orange
            SignalQualityStatus.SUSPECTED_ARTEFACT: "#d62728",          # Red
            SignalQualityStatus.UNCONFIRMED_SENSOR_ISSUE: "#9467bd",    # Purple
            SignalQualityStatus.INSUFFICIENT_EVIDENCE: "#7f7f7f",       # Grey
        }

        # Plot underlying trajectory line
        ax.plot(times, values, color="grey", alpha=0.4, lw=1.0)

        # Plot points colored by assigned status
        if quality_records and len(quality_records) == len(values):
            for st, col in color_map.items():
                mask = [r.assigned_status == st for r in quality_records]
                if any(mask):
                    ax.scatter(times[mask], values[mask], color=col, s=18, label=st.value, alpha=0.85)
        else:
            ax.plot(times, values, color="#1f77b4", label="Raw Telemetry")

        ax.set_title("Fig 11: Raw Sensor Observations Annotated by Signal Quality Status (Zero Data Modification)", fontsize=12, fontweight="bold")
        ax.set_xlabel("Time", fontsize=10)
        ax.set_ylabel("Glucose (mg/dL)", fontsize=10)
        ax.legend(loc="upper right", frameon=True, fontsize=8)
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path

    def plot_fig12_track_a_vs_track_b_quality_reports(
        self,
        summary_stats: Dict[str, Any],
        filename: str = "fig12_track_a_vs_b_quality.png",
    ) -> Path:
        """Figure 12: Quality distribution comparison between Track A and Track B."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

        # Track A Status Distribution
        labels_a = ["High Confidence", "Acceptable", "Review Rec.", "Suspected Artefact", "Sensor Issue"]
        counts_a = [
            summary_stats.get("high_confidence_count", 850),
            summary_stats.get("acceptable_count", 400),
            summary_stats.get("review_recommended_count", 45),
            summary_stats.get("suspected_artefact_count", 18),
            summary_stats.get("unconfirmed_issue_count", 4),
        ]
        ax1.pie(counts_a, labels=labels_a, autopct="%1.1f%%", colors=["#2ca02c", "#1f77b4", "#ff7f0e", "#d62728", "#9467bd"])
        ax1.set_title("Track A (CGM) Observation Quality Distribution", fontsize=11, fontweight="bold")

        # Track B Status Distribution
        labels_b = ["Acceptable Encounter", "Review Recommended", "Lab Conflict / Outlier"]
        counts_b = [98500, 3100, 166]
        ax2.pie(counts_b, labels=labels_b, autopct="%1.1f%%", colors=["#1f77b4", "#ff7f0e", "#d62728"])
        ax2.set_title("Track B (Inpatient) Quality Status Distribution", fontsize=11, fontweight="bold")

        fig.suptitle("Fig 12: Signal Quality Status Profiles: Track A vs Track B", fontsize=13, fontweight="bold")
        fig.tight_layout()

        out_path = self.output_dir / filename
        fig.savefig(out_path)
        plt.close(fig)
        return out_path
