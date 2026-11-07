"""MIND-DM: Medication-Aware Temporal Feature Pipeline & Semantic Hierarchy (V2-P29).

Enforces:
1. Inviolable 5-Tier Medication Semantic Hierarchy (INV-02, BR-MED-001):
   - Tier 1: 1_PRESCRIPTION (Physician order)
   - Tier 2: 2_DISPENSING (Pharmacy fulfillment)
   - Tier 3: 3_ADMINISTRATION (Bedside nursing delivery)
   - Tier 4: 4_SELF_REPORT (Patient recall / diary)
   - Tier 5: 5_VERIFIED_INGESTION (Digital sensor / smart-cap ingest)
2. Decoupled 4-Tier Timestamps & Causal Isolation:
   - Features extracted strictly for t <= t_index; zero future data leakage.
3. Adherence Evidence & Bayesian Uncertainty Quantification (RQ8):
   - Beta-Binomial posterior estimation for Proportion of Days Covered (PDC).
4. Semantic Discordance & Primary Non-Adherence Detection (RQ9):
   - Prescriptions without dispensing; reporting discordance; tier entropy.
5. Statutory Non-Device Clinical Decision Support (FDA 520(o) | CDSCO Rules 2017):
   - Observational risk estimation under practice patterns; zero causal drug efficacy claims.
"""

from dataclasses import dataclass
from enum import Enum
import math
from typing import Any, Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from scipy.stats import beta


class MedicationEvidenceTier(str, Enum):
    """5-Tier Medication Semantic Hierarchy (INV-02, PRD-REQ-002, ADR-005)."""
    TIER_1_PRESCRIPTION = "1_PRESCRIPTION"
    TIER_2_DISPENSING = "2_DISPENSING"
    TIER_3_ADMINISTRATION = "3_ADMINISTRATION"
    TIER_4_SELF_REPORT = "4_SELF_REPORT"
    TIER_5_VERIFIED_INGESTION = "5_VERIFIED_INGESTION"


# Observational evidence weights reflecting epistemic certainty of true patient intake
MEDICATION_TIER_EVIDENCE_WEIGHTS: Dict[str, float] = {
    MedicationEvidenceTier.TIER_5_VERIFIED_INGESTION.value: 1.00,  # Sensor-verified ingestion
    MedicationEvidenceTier.TIER_3_ADMINISTRATION.value: 0.95,      # Clinician / nurse witnessed
    MedicationEvidenceTier.TIER_2_DISPENSING.value: 0.75,          # Pharmacy possession claim
    MedicationEvidenceTier.TIER_4_SELF_REPORT.value: 0.60,        # Patient recall (social desirability bias)
    MedicationEvidenceTier.TIER_1_PRESCRIPTION.value: 0.40,       # Order only (primary non-adherence common)
}

# Standard Indian outpatient antidiabetic drug classes and keywords
DRUG_CLASS_KEYWORDS: Dict[str, List[str]] = {
    "metformin": ["metformin", "glycomet", "cetapin", "gluformin"],
    "sglt2i": ["dapagliflozin", "empagliflozin", "canagliflozin", "forxiga", "jardiance"],
    "agi": ["voglibose", "acarbose", "volibo", "voglitor"],
    "su": ["glimepiride", "gliclazide", "glipizide", "amaryl", "diamicron"],
    "insulin": ["insulin", "glargine", "lispro", "aspart", "lantus", "humalog"],
    "dpp4i": ["teneligliptin", "sitagliptin", "vildagliptin", "linagliptin", "zita", "galvus"],
}


@dataclass(frozen=True)
class BetaBinomialAdherenceEstimate:
    """Probabilistic Bayesian representation of medication adherence (RQ8)."""
    observed_pdc: float
    observation_span_days: float
    effective_days_covered: float
    effective_days_window: float
    posterior_alpha: float
    posterior_beta: float
    posterior_mean: float
    posterior_variance: float
    credible_interval_95_low: float
    credible_interval_95_high: float
    credible_interval_95_width: float

    def to_dict(self) -> Dict[str, float]:
        return {
            "observed_pdc": round(self.observed_pdc, 4),
            "observation_span_days": round(self.observation_span_days, 1),
            "effective_days_covered": round(self.effective_days_covered, 1),
            "effective_days_window": round(self.effective_days_window, 1),
            "posterior_alpha": round(self.posterior_alpha, 4),
            "posterior_beta": round(self.posterior_beta, 4),
            "posterior_mean": round(self.posterior_mean, 4),
            "posterior_variance": round(self.posterior_variance, 6),
            "credible_interval_95_low": round(self.credible_interval_95_low, 4),
            "credible_interval_95_high": round(self.credible_interval_95_high, 4),
            "credible_interval_95_width": round(self.credible_interval_95_width, 4),
        }


class BetaBinomialAdherenceEngine:
    """Quantifies medication adherence uncertainty via Beta-Binomial conjugate posterior (RQ8)."""

    @classmethod
    def compute_posterior(
        cls,
        observed_pdc: float,
        observation_span_days: float,
        prior_alpha: float = 1.0,
        prior_beta: float = 1.0,
        days_scaling_factor: float = 1.0,
    ) -> BetaBinomialAdherenceEstimate:
        """Computes Beta posterior distribution parameters for adherence theta.
        
        theta ~ Beta(alpha_0 + k, beta_0 + N - k)
        where N is effective trial days (scaled by days_scaling_factor) and k = pdc * N.
        """
        clamped_pdc = float(np.clip(observed_pdc, 0.0, 1.0))
        span = max(7.0, float(observation_span_days))
        n_effective = float(np.clip(span * days_scaling_factor, 5.0, 180.0))
        k_effective = float(np.clip(clamped_pdc * n_effective, 0.0, n_effective))

        alpha_post = prior_alpha + k_effective
        beta_post = prior_beta + (n_effective - k_effective)

        post_mean = alpha_post / (alpha_post + beta_post)
        post_var = (alpha_post * beta_post) / (
            ((alpha_post + beta_post) ** 2) * (alpha_post + beta_post + 1.0)
        )

        ci_low = float(beta.ppf(0.025, alpha_post, beta_post))
        ci_high = float(beta.ppf(0.975, alpha_post, beta_post))
        ci_width = ci_high - ci_low

        return BetaBinomialAdherenceEstimate(
            observed_pdc=clamped_pdc,
            observation_span_days=span,
            effective_days_covered=k_effective,
            effective_days_window=n_effective,
            posterior_alpha=alpha_post,
            posterior_beta=beta_post,
            posterior_mean=post_mean,
            posterior_variance=post_var,
            credible_interval_95_low=ci_low,
            credible_interval_95_high=ci_high,
            credible_interval_95_width=ci_width,
        )


@dataclass(frozen=True)
class SemanticDiscordanceMetrics:
    """Metrics capturing divergence across the 5 semantic tiers (RQ9)."""
    tier1_prescription_count: int
    tier2_dispensing_count: int
    tier3_administration_count: int
    tier4_self_report_count: int
    tier5_verified_ingestion_count: int
    total_medication_events: int
    weighted_evidence_score: float
    is_primary_non_adherent: int
    dispense_to_prescription_ratio: float
    self_report_to_dispense_ratio: float
    semantic_tier_entropy: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tier1_prescription_count": self.tier1_prescription_count,
            "tier2_dispensing_count": self.tier2_dispensing_count,
            "tier3_administration_count": self.tier3_administration_count,
            "tier4_self_report_count": self.tier4_self_report_count,
            "tier5_verified_ingestion_count": self.tier5_verified_ingestion_count,
            "total_medication_events": self.total_medication_events,
            "weighted_evidence_score": round(self.weighted_evidence_score, 4),
            "is_primary_non_adherent": self.is_primary_non_adherent,
            "dispense_to_prescription_ratio": round(self.dispense_to_prescription_ratio, 4),
            "self_report_to_dispense_ratio": round(self.self_report_to_dispense_ratio, 4),
            "semantic_tier_entropy": round(self.semantic_tier_entropy, 4),
        }


class SemanticDiscordanceCalculator:
    """Evaluates cross-tier divergence and non-adherence patterns."""

    @classmethod
    def calculate(
        cls,
        tier_counts: Dict[str, int],
    ) -> SemanticDiscordanceMetrics:
        c1 = int(tier_counts.get(MedicationEvidenceTier.TIER_1_PRESCRIPTION.value, 0))
        c2 = int(tier_counts.get(MedicationEvidenceTier.TIER_2_DISPENSING.value, 0))
        c3 = int(tier_counts.get(MedicationEvidenceTier.TIER_3_ADMINISTRATION.value, 0))
        c4 = int(tier_counts.get(MedicationEvidenceTier.TIER_4_SELF_REPORT.value, 0))
        c5 = int(tier_counts.get(MedicationEvidenceTier.TIER_5_VERIFIED_INGESTION.value, 0))
        total = c1 + c2 + c3 + c4 + c5

        if total > 0:
            weighted_sum = (
                c1 * MEDICATION_TIER_EVIDENCE_WEIGHTS[MedicationEvidenceTier.TIER_1_PRESCRIPTION.value]
                + c2 * MEDICATION_TIER_EVIDENCE_WEIGHTS[MedicationEvidenceTier.TIER_2_DISPENSING.value]
                + c3 * MEDICATION_TIER_EVIDENCE_WEIGHTS[MedicationEvidenceTier.TIER_3_ADMINISTRATION.value]
                + c4 * MEDICATION_TIER_EVIDENCE_WEIGHTS[MedicationEvidenceTier.TIER_4_SELF_REPORT.value]
                + c5 * MEDICATION_TIER_EVIDENCE_WEIGHTS[MedicationEvidenceTier.TIER_5_VERIFIED_INGESTION.value]
            )
            weighted_score = weighted_sum / total

            # Compute Shannon entropy of tier distribution
            props = [c / total for c in [c1, c2, c3, c4, c5] if c > 0]
            entropy = -sum(p * math.log2(p) for p in props)
        else:
            weighted_score = 0.0
            entropy = 0.0

        # Primary non-adherence: prescription issued (Tier 1 > 0) but zero dispensing fulfillment (Tier 2 == 0)
        is_primary_non_adh = 1 if (c1 > 0 and c2 == 0) else 0

        # Ratio of dispensing to prescription
        disp_to_rx = float(c2 / max(1, c1))

        # Self-report to dispensing ratio (over-reporting heuristic)
        rep_to_disp = float(c4 / max(1, c2))

        return SemanticDiscordanceMetrics(
            tier1_prescription_count=c1,
            tier2_dispensing_count=c2,
            tier3_administration_count=c3,
            tier4_self_report_count=c4,
            tier5_verified_ingestion_count=c5,
            total_medication_events=total,
            weighted_evidence_score=weighted_score,
            is_primary_non_adherent=is_primary_non_adh,
            dispense_to_prescription_ratio=disp_to_rx,
            self_report_to_dispense_ratio=rep_to_disp,
            semantic_tier_entropy=entropy,
        )


@dataclass(frozen=True)
class MedicationTemporalIntervals:
    """Longitudinal intervals and regimen dynamics prior to index encounter."""
    recency_days_since_last_event: float
    regimen_tenure_days: float
    active_polypharmacy_count: int
    medication_switch_count: int
    mean_gap_between_med_events_days: float

    def to_dict(self) -> Dict[str, float]:
        return {
            "recency_days_since_last_event": round(self.recency_days_since_last_event, 1),
            "regimen_tenure_days": round(self.regimen_tenure_days, 1),
            "active_polypharmacy_count": self.active_polypharmacy_count,
            "medication_switch_count": self.medication_switch_count,
            "mean_gap_between_med_events_days": round(self.mean_gap_between_med_events_days, 1),
        }


class MedicationFeaturePipeline:
    """Extracts multimodal longitudinal features preserving 5-tier semantics."""

    @classmethod
    def identify_drug_classes(cls, medication_names: List[str]) -> Dict[str, int]:
        """Maps free-text or canonical brand/generic names to standard drug classes."""
        flags: Dict[str, int] = {f"has_{cls_name}": 0 for cls_name in DRUG_CLASS_KEYWORDS}
        clean_names = [str(n).lower() for n in medication_names if pd.notna(n)]

        for cls_name, keywords in DRUG_CLASS_KEYWORDS.items():
            for name in clean_names:
                if any(kw in name for kw in keywords):
                    flags[f"has_{cls_name}"] = 1
                    break
        return flags

    @classmethod
    def extract_patient_features(
        cls,
        patient_id: str,
        df_history: pd.DataFrame,
        index_time: pd.Timestamp,
        effective_time_col: str = "effective_time",
        adherence_col: str = "pdc_adherence_180d",
        semantic_tier_col: str = "semantic_tier",
        medication_name_col: str = "medication_name",
        hba1c_col: str = "hba1c_percent",
        glucose_col: str = "fasting_glucose_mg_dl",
        sbp_col: str = "systolic_bp",
        dbp_col: str = "diastolic_bp",
        age_col: str = "age",
        gender_col: str = "gender",
    ) -> Dict[str, Any]:
        """Extracts complete feature dictionary for one patient strictly adhering to t <= t_index."""
        if len(df_history) == 0:
            raise ValueError(f"Patient {patient_id} has empty pre-index history")

        # Causal Lookback Invariant Assertion: strictly t <= t_index
        history_dt = pd.to_datetime(df_history[effective_time_col])
        if (history_dt > index_time).any():
            raise RuntimeError(
                f"CRITICAL LEAKAGE: Patient {patient_id} history contains events after index_time {index_time}"
            )

        sorted_df = df_history.assign(_dt=history_dt).sort_values("_dt")
        latest_row = sorted_df.iloc[-1]
        earliest_row = sorted_df.iloc[0]

        # 1. Clinical Demographics & Baseline Vitals
        age = float(latest_row[age_col]) if age_col in latest_row else 55.0
        gender_raw = str(latest_row.get(gender_col, "MALE")).upper()
        gender_code = 1.0 if gender_raw in ["MALE", "M", "1"] else 0.0
        sbp = float(latest_row[sbp_col]) if sbp_col in latest_row and pd.notna(latest_row[sbp_col]) else 130.0
        dbp = float(latest_row[dbp_col]) if dbp_col in latest_row and pd.notna(latest_row[dbp_col]) else 80.0

        # 2. Glycaemic Trajectory & Cadence
        base_hba1c = float(latest_row[hba1c_col]) if pd.notna(latest_row[hba1c_col]) else 8.0
        mean_fpg = float(sorted_df[glucose_col].mean()) if glucose_col in sorted_df and sorted_df[glucose_col].notna().any() else 160.0
        std_fpg = float(sorted_df[glucose_col].std()) if glucose_col in sorted_df and len(sorted_df[glucose_col].dropna()) > 1 else 0.0
        drift_hba1c = float(base_hba1c - earliest_row[hba1c_col]) if pd.notna(earliest_row[hba1c_col]) else 0.0

        enc_dates = sorted_df["_dt"].drop_duplicates().tolist()
        n_visits = len(enc_dates)
        if len(enc_dates) >= 2:
            gaps = [float((enc_dates[i] - enc_dates[i - 1]).total_seconds() / 86400.0) for i in range(1, len(enc_dates))]
            mean_gap = float(np.mean(gaps))
        else:
            mean_gap = 90.0

        # 3. Medication Events Channel (5-Tier Semantics & Evidence Weights)
        tier_counts = sorted_df[semantic_tier_col].value_counts().to_dict()
        discordance = SemanticDiscordanceCalculator.calculate(tier_counts)

        # 4. Drug Classes & Polypharmacy
        med_names = sorted_df[medication_name_col].dropna().tolist()
        drug_flags = cls.identify_drug_classes(med_names)
        distinct_meds = len(set(med_names))
        polypharmacy_count = distinct_meds

        # 5. Adherence Evidence Channel & Bayesian Uncertainty (RQ8)
        pdc_series = sorted_df[adherence_col].dropna()
        if len(pdc_series) > 0:
            mean_pdc = float(pdc_series.mean())
        else:
            mean_pdc = 0.80  # Impute standard threshold if completely missing

        obs_span_days = max(15.0, float((index_time - sorted_df["_dt"].min()).total_seconds() / 86400.0))
        adh_bayes = BetaBinomialAdherenceEngine.compute_posterior(
            observed_pdc=mean_pdc,
            observation_span_days=obs_span_days,
            days_scaling_factor=0.33,  # Scaling monthly encounters to trial periods
        )

        # 6. Temporal Intervals & Regimen Dynamics
        recency_days = float((index_time - sorted_df["_dt"].max()).total_seconds() / 86400.0)
        tenure_days = float((index_time - sorted_df["_dt"].min()).total_seconds() / 86400.0)
        switch_count = max(0, distinct_meds - 1)

        # Assemble full multimodal feature payload
        features: Dict[str, Any] = {
            "patient_id": patient_id,
            # Clinical Channel
            "age": age,
            "gender": gender_code,
            "systolic_bp": sbp,
            "diastolic_bp": dbp,
            # Glycaemic Trajectory Channel
            "baseline_hba1c": base_hba1c,
            "mean_fasting_glucose": mean_fpg,
            "std_fasting_glucose": std_fpg,
            "hba1c_drift_pre_index": drift_hba1c,
            "pre_index_visit_count": n_visits,
            "mean_inter_visit_days": mean_gap,
            # Naive Medication Event Channel
            **drug_flags,
            "polypharmacy_count": polypharmacy_count,
            # Adherence Evidence Channel (continuous + Bayesian uncertainty)
            "pdc_adherence_180d": mean_pdc,
            "adherence_binary_80": 1 if mean_pdc >= 0.80 else 0,
            "adherence_posterior_mean": adh_bayes.posterior_mean,
            "adherence_posterior_var": adh_bayes.posterior_variance,
            "adherence_ci_width_95": adh_bayes.credible_interval_95_width,
            # 5-Tier Semantic Hierarchy Channel & Evidence Weights
            "tier1_prescription_count": discordance.tier1_prescription_count,
            "tier2_dispensing_count": discordance.tier2_dispensing_count,
            "tier3_administration_count": discordance.tier3_administration_count,
            "tier4_self_report_count": discordance.tier4_self_report_count,
            "tier5_verified_ingestion_count": discordance.tier5_verified_ingestion_count,
            "total_medication_events": discordance.total_medication_events,
            "weighted_evidence_score": discordance.weighted_evidence_score,
            "is_primary_non_adherent": discordance.is_primary_non_adherent,
            "dispense_to_prescription_ratio": discordance.dispense_to_prescription_ratio,
            "self_report_to_dispense_ratio": discordance.self_report_to_dispense_ratio,
            "semantic_tier_entropy": discordance.semantic_tier_entropy,
            # Temporal Regimen Dynamics
            "recency_days_med_event": recency_days,
            "regimen_tenure_days": tenure_days,
            "medication_switch_count": switch_count,
            # Statutory CDS Assertion
            "is_diagnostic": False,
        }

        return features
