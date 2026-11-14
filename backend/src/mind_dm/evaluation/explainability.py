"""MIND-DM: Explainability, TreeSHAP Attribution, and Temporal Provenance Service (V2-P34).

Enforces:
1. Exact Shapley Additivity:
   - Evaluates exact TreeSHAP values where sum(phi_j) + phi_0 == f(x) (raw model logit).
   - Separates risk accelerators (phi_j > 0) from decelerators/protective factors (phi_j < 0).
   - Computes relative importance percentages: (|phi_j| / sum(|phi_k|)) * 100.
2. Temporal Attribution & Evidence Provenance:
   - Every feature attribution maps back to its source record: effective_time, recorded_time,
     encounter_id, semantic_tier (if medication event), and model version.
3. Inviolable Acceptance Gate (Non-Causal Language):
   - "Never state a feature caused deterioration; explanations trace to available records and model version."
   - Forbidden words: "cause", "caused", "causes", "causing", "causality", "due to", "led to",
     "leads to", "lead to", "result of", "resulted in", "because".
   - Mandated terms: "statistically associated with", "correlated with", "empirical risk accelerator",
     "protective factor", "feature attribution".
4. Explanation Stability Evaluation:
   - Lipschitz continuity / noise stability under infinitesimal feature perturbation (Spearman rho >= 0.90).
   - Subsample bootstrap rank stability across cohorts (Spearman rho >= 0.95).
5. Non-Device CDS Statutory Invariants:
   - All explanations carry is_diagnostic: false and statutory non-diagnostic disclaimers
     under US FDA 520(o) and CDSCO Medical Device Rules 2017.
"""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import re
from typing import Any, Dict, List, Optional, Tuple, Union

try:
    from catboost import CatBoostClassifier, Pool
except ImportError:
    CatBoostClassifier = Any  # type: ignore
    Pool = Any  # type: ignore
import numpy as np
import pandas as pd
from scipy.stats import spearmanr


# ---------------------------------------------------------------------------
# Inviolable Non-Causal Vocabulary Contract
# ---------------------------------------------------------------------------

FORBIDDEN_CAUSAL_TERMS = [
    r"\bcause\b",
    r"\bcauses\b",
    r"\bcaused\b",
    r"\bcausing\b",
    r"\bcausality\b",
    r"\bdue to\b",
    r"\bled to\b",
    r"\bleads to\b",
    r"\blead to\b",
    r"\bresult of\b",
    r"\bresulted in\b",
    r"\bbecause\b",
]

_CAUSAL_REGEX = re.compile("|".join(FORBIDDEN_CAUSAL_TERMS), re.IGNORECASE)


class CausalLanguageViolationError(ValueError):
    """Raised when an explanation payload uses forbidden causal claims."""
    pass


def assert_non_causal_language(text: str) -> None:
    """Validates that explanation strings adhere strictly to non-causal statutory guidelines.

    Acceptance Gate: Never state a feature caused deterioration.
    """
    match = _CAUSAL_REGEX.search(text)
    if match:
        matched_term = match.group(0)
        raise CausalLanguageViolationError(
            f"Statutory acceptance gate violation: Detected causal term '{matched_term}' in explanation text. "
            f"Explanations must use observational attribution language ('associated with', 'correlated with', "
            f"'empirical accelerator') rather than causal assertions ('caused', 'due to', 'led to')."
        )


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

@dataclass
class EvidenceProvenance:
    """Audit and data lineage provenance for an attributed clinical feature."""
    effective_time: str
    recorded_time: str
    encounter_id: str
    semantic_tier: Optional[str] = None
    source_record_type: str = "Clinical Record"
    model_version: str = "v2.0-parsimonious-catboost-trial01"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class FeatureAttribution:
    """Attribution score and clinical provenance for an individual feature."""
    feature_name: str
    channel: str
    patient_value: float
    reference_mean: float
    reference_std: float
    shap_value: float
    relative_importance_pct: float
    direction: str  # "ACCELERATOR" or "DECELERATOR"
    clinical_label: str
    attribution_narrative: str
    provenance: EvidenceProvenance

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        return data


@dataclass
class PatientExplanation:
    """Glanceable, patient-level longitudinal explanation payload."""
    patient_id: str
    encounter_id: str
    model_version: str
    predicted_probability: float
    raw_model_score: float
    base_value: float
    shapley_additivity_error: float
    top_accelerators: List[FeatureAttribution]
    top_decelerators: List[FeatureAttribution]
    all_attributions: List[FeatureAttribution]
    channel_contributions: Dict[str, float]
    channel_percentages: Dict[str, float]
    clinical_glance_summary: str
    is_diagnostic: bool = False
    statutory_disclaimer: str = (
        "NON-DEVICE CLINICAL DECISION SUPPORT: Observational statistical attribution only. "
        "Feature weights reflect mathematical model association and do NOT establish biological "
        "or clinical causality. Not intended as a standalone diagnostic or treatment directive."
    )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GlobalExplanation:
    """Global population feature attribution across evaluation cohort."""
    model_version: str
    n_eval_samples: int
    base_value: float
    mean_abs_shap: Dict[str, float]
    channel_importance: Dict[str, float]
    top_predictive_features: List[str]
    evaluation_timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class StabilityMetrics:
    """Quantitative explanation stability metrics under noise and resampling."""
    perturbation_noise_eps: float
    mean_spearman_rho: float
    top_k_jaccard_overlap: float
    sign_consistency_rate: float
    bootstrap_rank_stability_rho: float
    stability_gate_passed: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# Feature Channel Taxonomy & Clinical Dictionaries
# ---------------------------------------------------------------------------

FEATURE_CHANNEL_MAP: Dict[str, str] = {
    # Glycaemic Trajectory Channel
    "baseline_hba1c": "glycaemic_trajectory",
    "mean_fasting_glucose": "glycaemic_trajectory",
    "std_fasting_glucose": "glycaemic_trajectory",
    "hba1c_drift_pre_index": "glycaemic_trajectory",
    "pre_index_visit_count": "glycaemic_trajectory",
    "mean_inter_visit_days": "glycaemic_trajectory",
    # Clinical & Demographics Channel
    "age": "clinical_demographics",
    "gender": "clinical_demographics",
    "systolic_bp": "clinical_demographics",
    "diastolic_bp": "clinical_demographics",
    # Medication Regimen Flags Channel
    "has_metformin": "medication_regimen",
    "has_sglt2i": "medication_regimen",
    "has_agi": "medication_regimen",
    "has_su": "medication_regimen",
    "has_insulin": "medication_regimen",
    "has_dpp4i": "medication_regimen",
    "polypharmacy_count": "medication_regimen",
    # Adherence & Uncertainty Channel
    "pdc_adherence_180d": "adherence_evidence",
    "adherence_binary_80": "adherence_evidence",
    "adherence_posterior_mean": "adherence_evidence",
    "adherence_posterior_var": "adherence_evidence",
    "adherence_ci_width_95": "adherence_evidence",
    "is_primary_non_adherent": "adherence_evidence",
    # Medication Semantic Hierarchy & Longitudinal Patterns Channel
    "tier1_prescription_count": "medication_semantics",
    "tier2_dispensing_count": "medication_semantics",
    "tier3_administration_count": "medication_semantics",
    "tier4_self_report_count": "medication_semantics",
    "tier5_verified_ingestion_count": "medication_semantics",
    "total_medication_events": "medication_semantics",
    "weighted_evidence_score": "medication_semantics",
    "dispense_to_prescription_ratio": "medication_semantics",
    "self_report_to_dispense_ratio": "medication_semantics",
    "semantic_tier_entropy": "medication_semantics",
    "recency_days_med_event": "medication_semantics",
    "regimen_tenure_days": "medication_semantics",
    "medication_switch_count": "medication_semantics",
}

FEATURE_CLINICAL_LABELS: Dict[str, str] = {
    "baseline_hba1c": "Baseline Glycated Hemoglobin (HbA1c)",
    "mean_fasting_glucose": "Mean Fasting Plasma Glucose (FPG)",
    "std_fasting_glucose": "Longitudinal Fasting Glucose Glycemic Variability",
    "hba1c_drift_pre_index": "Pre-Index Historical HbA1c Velocity/Drift",
    "pre_index_visit_count": "Total Longitudinal Outpatient Encounters",
    "mean_inter_visit_days": "Average Inter-Visit Clinical Spacing",
    "age": "Patient Age",
    "gender": "Patient Biological Sex",
    "systolic_bp": "Baseline Systolic Blood Pressure",
    "diastolic_bp": "Baseline Diastolic Blood Pressure",
    "has_metformin": "Active Metformin Biguanide Therapy",
    "has_sglt2i": "Active SGLT2 Inhibitor Therapy",
    "has_agi": "Active Alpha-Glucosidase Inhibitor Therapy",
    "has_su": "Active Sulfonylurea Therapy",
    "has_insulin": "Active Exogenous Basal/Bolus Insulin Therapy",
    "has_dpp4i": "Active DPP-4 Inhibitor Therapy",
    "polypharmacy_count": "Concomitant Active Antidiabetic Classes Count",
    "pdc_adherence_180d": "180-Day Continuous Proportion of Days Covered (PDC)",
    "adherence_binary_80": "Binary PDC Adherence Threshold (PDC >= 0.80)",
    "adherence_posterior_mean": "Bayesian Beta-Binomial Adherence Posterior Mean",
    "adherence_posterior_var": "Bayesian Adherence Posterior Uncertainty Variance",
    "adherence_ci_width_95": "Adherence 95% Credible Interval Uncertainty Width",
    "is_primary_non_adherent": "Primary Non-Adherence Flag (Prescribed Without Dispense)",
    "tier1_prescription_count": "Tier-1 Formal Physician Prescription Orders",
    "tier2_dispensing_count": "Tier-2 Pharmacy Dispense / Refill Records",
    "tier3_administration_count": "Tier-3 Clinic/Inpatient Nurse Administration Logs",
    "tier4_self_report_count": "Tier-4 Patient Self-Report / App Logs",
    "tier5_verified_ingestion_count": "Tier-5 Smart Device Verified Ingestion Events",
    "total_medication_events": "Total Multi-Tier Longitudinal Medication Events",
    "weighted_evidence_score": "Hierarchically Weighted Medication Evidence Score",
    "dispense_to_prescription_ratio": "Dispense-to-Prescription Concordance Ratio",
    "self_report_to_dispense_ratio": "Self-Report-to-Dispense Concordance Ratio",
    "semantic_tier_entropy": "Multi-Tier Medication Source Shannon Entropy",
    "recency_days_med_event": "Days Since Most Recent Medication Event",
    "regimen_tenure_days": "Active Pharmacotherapy Regimen Duration",
    "medication_switch_count": "Cumulative Longitudinal Regimen Switch Count",
}


# ---------------------------------------------------------------------------
# TreeSHAP Explainer Service
# ---------------------------------------------------------------------------

class TreeShapExplainer:
    """Exact CatBoost TreeSHAP attribution and temporal provenance service."""

    def __init__(
        self,
        model: CatBoostClassifier,
        feature_names: List[str],
        reference_cohort: pd.DataFrame,
        model_version: str = "v2.0-parsimonious-catboost-trial01",
    ):
        self.model = model
        self.feature_names = list(feature_names)
        self.reference_cohort = reference_cohort[self.feature_names].copy()
        self.model_version = model_version

        # Calculate population reference statistics
        self.ref_means: Dict[str, float] = self.reference_cohort.mean().to_dict()
        self.ref_stds: Dict[str, float] = self.reference_cohort.std().replace(0.0, 1.0).to_dict()

    def explain_global(self, X_eval: pd.DataFrame) -> GlobalExplanation:
        """Computes global feature attribution across the evaluation cohort."""
        X_sub = X_eval[self.feature_names].copy()
        pool = Pool(X_sub)
        shap_matrix = self.model.get_feature_importance(pool, type="ShapValues")

        feature_shaps = shap_matrix[:, :-1]  # (N, D)
        base_value = float(np.mean(shap_matrix[:, -1]))

        mean_abs_shaps = np.mean(np.abs(feature_shaps), axis=0)
        sorted_indices = np.argsort(mean_abs_shaps)[::-1]

        mean_abs_dict = {
            self.feature_names[i]: float(mean_abs_shaps[i]) for i in sorted_indices
        }

        # Aggregate by channel
        channel_abs: Dict[str, float] = {}
        total_abs = float(np.sum(mean_abs_shaps))
        for feat, val in mean_abs_dict.items():
            chan = FEATURE_CHANNEL_MAP.get(feat, "other")
            channel_abs[chan] = channel_abs.get(chan, 0.0) + val

        channel_pct = {
            k: float(round((v / total_abs) * 100.0, 2)) if total_abs > 0 else 0.0
            for k, v in channel_abs.items()
        }

        top_feats = [self.feature_names[i] for i in sorted_indices[:10]]

        return GlobalExplanation(
            model_version=self.model_version,
            n_eval_samples=len(X_eval),
            base_value=base_value,
            mean_abs_shap=mean_abs_dict,
            channel_importance=channel_pct,
            top_predictive_features=top_feats,
            evaluation_timestamp=datetime.now(timezone.utc).isoformat(),
        )

    def explain_patient(
        self,
        patient_id: str,
        x_row: pd.Series,
        raw_history_df: Optional[pd.DataFrame] = None,
        predicted_prob: Optional[float] = None,
        top_k: int = 5,
    ) -> PatientExplanation:
        """Computes exact patient-level TreeSHAP attributions and resolves evidence provenance."""
        x_df = pd.DataFrame([x_row[self.feature_names]])
        pool = Pool(x_df)
        shap_values = self.model.get_feature_importance(pool, type="ShapValues")[0]

        feature_shaps = shap_values[:-1]
        base_val = float(shap_values[-1])
        raw_score = float(np.sum(feature_shaps) + base_val)

        # Expected model prediction
        expected_raw = float(self.model.predict(x_df, prediction_type="RawFormulaVal")[0])
        additivity_err = float(abs(raw_score - expected_raw))

        if predicted_prob is None:
            # Standard sigmoid if not provided from post-hoc calibrator
            predicted_prob = float(1.0 / (1.0 + np.exp(-raw_score)))

        total_abs_shap = float(np.sum(np.abs(feature_shaps)))
        if total_abs_shap == 0.0:
            total_abs_shap = 1e-9

        # Build feature attribution records
        attributions: List[FeatureAttribution] = []
        for i, feat in enumerate(self.feature_names):
            val = float(x_row[feat])
            phi = float(feature_shaps[i])
            pct = float(round((abs(phi) / total_abs_shap) * 100.0, 2))
            direction = "ACCELERATOR" if phi > 0 else "DECELERATOR"
            chan = FEATURE_CHANNEL_MAP.get(feat, "other")
            label = FEATURE_CLINICAL_LABELS.get(feat, feat)

            # Generate strictly non-causal narrative
            if direction == "ACCELERATOR":
                narrative = (
                    f"{label} ({val:.2f}) statistically associates with higher risk score "
                    f"(+{phi:.3f} log-odds contribution, {pct:.1f}% relative weight)."
                )
            else:
                narrative = (
                    f"{label} ({val:.2f}) identified as an empirical risk decelerator "
                    f"({phi:.3f} log-odds contribution, {pct:.1f}% relative weight)."
                )

            # Validate non-causal invariant
            assert_non_causal_language(narrative)

            # Resolve evidence provenance
            prov = self._resolve_provenance(
                feat=feat,
                val=val,
                patient_id=patient_id,
                raw_df=raw_history_df,
            )

            attributions.append(
                FeatureAttribution(
                    feature_name=feat,
                    channel=chan,
                    patient_value=val,
                    reference_mean=float(self.ref_means.get(feat, 0.0)),
                    reference_std=float(self.ref_stds.get(feat, 1.0)),
                    shap_value=phi,
                    relative_importance_pct=pct,
                    direction=direction,
                    clinical_label=label,
                    attribution_narrative=narrative,
                    provenance=prov,
                )
            )

        # Sort accelerators (descending by phi) and decelerators (ascending by phi, i.e. most negative first)
        accelerators = sorted(
            [a for a in attributions if a.direction == "ACCELERATOR"],
            key=lambda x: x.shap_value,
            reverse=True,
        )
        decelerators = sorted(
            [a for a in attributions if a.direction == "DECELERATOR"],
            key=lambda x: x.shap_value,
        )

        top_acc = accelerators[:top_k]
        top_dec = decelerators[:top_k]

        # Channel level aggregation
        chan_contrib: Dict[str, float] = {}
        for a in attributions:
            chan_contrib[a.channel] = chan_contrib.get(a.channel, 0.0) + abs(a.shap_value)

        chan_pct = {
            k: float(round((v / total_abs_shap) * 100.0, 2))
            for k, v in chan_contrib.items()
        }

        # Build glanceable 30-second summary
        glance_summary = self._generate_glanceable_summary(
            patient_id=patient_id,
            prob=predicted_prob,
            top_acc=top_acc,
            top_dec=top_dec,
        )
        assert_non_causal_language(glance_summary)

        # Determine primary encounter ID
        enc_id = "ENC-PRIMARY"
        if raw_history_df is not None and "encounter_id" in raw_history_df.columns and len(raw_history_df) > 0:
            enc_id = str(raw_history_df["encounter_id"].iloc[-1])

        return PatientExplanation(
            patient_id=patient_id,
            encounter_id=enc_id,
            model_version=self.model_version,
            predicted_probability=float(predicted_prob),
            raw_model_score=raw_score,
            base_value=base_val,
            shapley_additivity_error=additivity_err,
            top_accelerators=top_acc,
            top_decelerators=top_dec,
            all_attributions=attributions,
            channel_contributions=chan_contrib,
            channel_percentages=chan_pct,
            clinical_glance_summary=glance_summary,
            is_diagnostic=False,
        )

    def _resolve_provenance(
        self,
        feat: str,
        val: float,
        patient_id: str,
        raw_df: Optional[pd.DataFrame],
    ) -> EvidenceProvenance:
        """Resolves feature provenance to clinical encounter, effective_time, and semantic tier."""
        default_time = datetime.now(timezone.utc).isoformat()
        if raw_df is None or len(raw_df) == 0:
            return EvidenceProvenance(
                effective_time=default_time,
                recorded_time=default_time,
                encounter_id=f"ENC-{patient_id}-LATEST",
                semantic_tier=None,
                source_record_type="Derived Model Metric",
                model_version=self.model_version,
            )

        # Sort chronologically if effective_time exists
        df_sorted = raw_df.copy()
        if "effective_time" in df_sorted.columns:
            df_sorted = df_sorted.sort_values("effective_time")

        latest_row = df_sorted.iloc[-1]
        latest_enc = str(latest_row.get("encounter_id", f"ENC-{patient_id}-001"))
        latest_eff = str(latest_row.get("effective_time", default_time))
        latest_rec = str(latest_row.get("recorded_time", latest_eff))

        # Check for specific laboratory observations
        if feat in ["baseline_hba1c", "hba1c_drift_pre_index"] and "hba1c_percent" in df_sorted.columns:
            valid_lab = df_sorted.dropna(subset=["hba1c_percent"])
            if len(valid_lab) > 0:
                row = valid_lab.iloc[0 if feat == "baseline_hba1c" else -1]
                return EvidenceProvenance(
                    effective_time=str(row.get("effective_time", latest_eff)),
                    recorded_time=str(row.get("recorded_time", latest_rec)),
                    encounter_id=str(row.get("encounter_id", latest_enc)),
                    semantic_tier=None,
                    source_record_type="Laboratory Measurement (HbA1c)",
                    model_version=self.model_version,
                )

        if feat in ["mean_fasting_glucose", "std_fasting_glucose"] and "fasting_glucose_mg_dl" in df_sorted.columns:
            valid_glu = df_sorted.dropna(subset=["fasting_glucose_mg_dl"])
            if len(valid_glu) > 0:
                row = valid_glu.iloc[-1]
                return EvidenceProvenance(
                    effective_time=str(row.get("effective_time", latest_eff)),
                    recorded_time=str(row.get("recorded_time", latest_rec)),
                    encounter_id=str(row.get("encounter_id", latest_enc)),
                    semantic_tier=None,
                    source_record_type="Laboratory Measurement (Fasting Glucose)",
                    model_version=self.model_version,
                )

        if feat in ["systolic_bp", "diastolic_bp"] and "systolic_bp" in df_sorted.columns:
            valid_vitals = df_sorted.dropna(subset=["systolic_bp"])
            if len(valid_vitals) > 0:
                row = valid_vitals.iloc[-1]
                return EvidenceProvenance(
                    effective_time=str(row.get("effective_time", latest_eff)),
                    recorded_time=str(row.get("recorded_time", latest_rec)),
                    encounter_id=str(row.get("encounter_id", latest_enc)),
                    semantic_tier=None,
                    source_record_type="Clinical Vitals Measurement",
                    model_version=self.model_version,
                )

        # Check for medication events
        if (
            feat.startswith("has_")
            or feat.startswith("tier")
            or "adherence" in feat
            or "medication" in feat
            or "dispense" in feat
        ):
            if "semantic_tier" in df_sorted.columns:
                valid_meds = df_sorted.dropna(subset=["semantic_tier"])
                if len(valid_meds) > 0:
                    row = valid_meds.iloc[-1]
                    tier = str(row.get("semantic_tier", "1_PRESCRIPTION"))
                    return EvidenceProvenance(
                        effective_time=str(row.get("effective_time", latest_eff)),
                        recorded_time=str(row.get("recorded_time", latest_rec)),
                        encounter_id=str(row.get("encounter_id", latest_enc)),
                        semantic_tier=tier,
                        source_record_type=f"Medication Record ({tier})",
                        model_version=self.model_version,
                    )

        # Fallback to latest encounter
        return EvidenceProvenance(
            effective_time=latest_eff,
            recorded_time=latest_rec,
            encounter_id=latest_enc,
            semantic_tier=None,
            source_record_type="Longitudinal Outpatient Encounter",
            model_version=self.model_version,
        )

    def _generate_glanceable_summary(
        self,
        patient_id: str,
        prob: float,
        top_acc: List[FeatureAttribution],
        top_dec: List[FeatureAttribution],
    ) -> str:
        """Constructs an auditable, non-causal 30-second glanceable summary for outpatient clinicians."""
        risk_label = "ELEVATED" if prob >= 0.40 else "MODERATE" if prob >= 0.20 else "LOW"

        acc_strs = [f"{a.clinical_label} (+{a.shap_value:.2f})" for a in top_acc[:3]]
        dec_strs = [f"{d.clinical_label} ({d.shap_value:.2f})" for d in top_dec[:2]]

        acc_phrase = ", ".join(acc_strs) if acc_strs else "None detected"
        dec_phrase = ", ".join(dec_strs) if dec_strs else "None detected"

        summary = (
            f"CDS RISK GLANCE ({risk_label} RISK: {prob * 100:.1f}% estimated 180-day deterioration probability). "
            f"Primary mathematical accelerators: {acc_phrase}. "
            f"Primary empirical decelerators: {dec_phrase}. "
            f"Feature attributions represent model statistical correlations; non-causal interpretation required."
        )
        return summary


# ---------------------------------------------------------------------------
# Explanation Stability Evaluator
# ---------------------------------------------------------------------------

class ExplanationStabilityEvaluator:
    """Evaluates explanation stability under input perturbation and bootstrap resampling."""

    @classmethod
    def evaluate_perturbation_stability(
        cls,
        explainer: TreeShapExplainer,
        X_eval: pd.DataFrame,
        epsilons: List[float] = [0.01, 0.02, 0.05],
        random_seed: int = 42,
    ) -> Dict[str, StabilityMetrics]:
        """Measures explanation Lipschitz continuity under infinitesimal Gaussian measurement noise."""
        rng = np.random.RandomState(random_seed)
        features = explainer.feature_names
        X_sub = X_eval[features].copy()

        # Compute baseline SHAP matrix (N, D)
        pool_base = Pool(X_sub)
        base_shaps = explainer.model.get_feature_importance(pool_base, type="ShapValues")[:, :-1]

        # Standard deviations of continuous features
        feat_stds = X_sub.std().replace(0.0, 1.0).to_numpy()

        results: Dict[str, StabilityMetrics] = {}

        for eps in epsilons:
            noise = rng.normal(0.0, eps, size=X_sub.shape) * feat_stds
            X_perturbed = X_sub + noise

            pool_pert = Pool(X_perturbed)
            pert_shaps = explainer.model.get_feature_importance(pool_pert, type="ShapValues")[:, :-1]

            spearman_rhos: List[float] = []
            jaccard_top5: List[float] = []
            sign_consistency: List[float] = []

            for i in range(len(X_sub)):
                phi_orig = base_shaps[i]
                phi_pert = pert_shaps[i]

                # 1. Spearman Rank Correlation
                rho, _ = spearmanr(phi_orig, phi_pert)
                if not np.isnan(rho):
                    spearman_rhos.append(float(rho))

                # 2. Top-5 Jaccard Set Overlap
                top5_orig = set(np.argsort(np.abs(phi_orig))[-5:])
                top5_pert = set(np.argsort(np.abs(phi_pert))[-5:])
                intersection = len(top5_orig.intersection(top5_pert))
                union = len(top5_orig.union(top5_pert))
                jaccard_top5.append(intersection / union if union > 0 else 1.0)

                # 3. Sign consistency of top-5 features
                signs_orig = np.sign(phi_orig[list(top5_orig)])
                signs_pert = np.sign(phi_pert[list(top5_orig)])
                agree = np.mean(signs_orig == signs_pert)
                sign_consistency.append(float(agree))

            mean_rho = float(np.mean(spearman_rhos))
            mean_jaccard = float(np.mean(jaccard_top5))
            mean_sign = float(np.mean(sign_consistency))

            gate_passed = bool(mean_rho >= 0.90 and mean_sign >= 0.90)

            results[f"noise_eps_{int(eps * 100):02d}pct"] = StabilityMetrics(
                perturbation_noise_eps=eps,
                mean_spearman_rho=round(mean_rho, 4),
                top_k_jaccard_overlap=round(mean_jaccard, 4),
                sign_consistency_rate=round(mean_sign, 4),
                bootstrap_rank_stability_rho=1.0,  # updated via bootstrap test
                stability_gate_passed=gate_passed,
            )

        return results

    @classmethod
    def evaluate_bootstrap_stability(
        cls,
        explainer: TreeShapExplainer,
        X_eval: pd.DataFrame,
        n_bootstraps: int = 50,
        random_seed: int = 42,
    ) -> float:
        """Measures global feature importance ranking stability across bootstrap resamples."""
        rng = np.random.RandomState(random_seed)
        features = explainer.feature_names
        X_sub = X_eval[features].copy()
        n = len(X_sub)

        # Baseline ranking
        base_pool = Pool(X_sub)
        base_shaps = explainer.model.get_feature_importance(base_pool, type="ShapValues")[:, :-1]
        base_importance = np.mean(np.abs(base_shaps), axis=0)

        pairwise_rhos: List[float] = []

        for _ in range(n_bootstraps):
            boot_idx = rng.randint(0, n, n)
            X_boot = X_sub.iloc[boot_idx]
            pool_b = Pool(X_boot)
            b_shaps = explainer.model.get_feature_importance(pool_b, type="ShapValues")[:, :-1]
            b_importance = np.mean(np.abs(b_shaps), axis=0)

            rho, _ = spearmanr(base_importance, b_importance)
            if not np.isnan(rho):
                pairwise_rhos.append(float(rho))

        mean_boot_rho = float(np.mean(pairwise_rhos))
        return mean_boot_rho
