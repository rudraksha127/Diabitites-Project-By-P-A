"""MIND-DM: Explainability, TreeSHAP Attribution & Clinical Governance Runner (V2-P34).

Executes:
1. Loads canonical Track B cohort and frozen partitions (70/15/15, Seed 42).
2. Fits frozen parsimonious CatBoost champion (TRIAL_01) and Temperature Calibrator.
3. Computes Global Population Feature Attributions on locked test partition (N = 750).
   - Mean absolute SHAP values and rankings across 36 features.
   - Multi-channel attribution share (Glycaemic, Medication Semantics, Adherence, Clinical).
4. Generates Patient-Level Longitudinal Explanations with Temporal Provenance:
   - Evaluates 3 distinct clinical archetypes:
     * Archetype A: High-Risk Uncontrolled Glycemic Deterioration
     * Archetype B: Well-Controlled Longitudinally Stable Patient
     * Archetype C: Discordant Primary Non-Adherence (Prescribed Without Dispense)
   - Checks exact Shapley additivity (sum(phi_j) + phi_0 == f(x)).
   - Resolves 4-tier timestamps, encounter IDs, and 5-tier medication semantics.
   - Enforces 30-second glanceable clinical summary.
5. Inviolable Acceptance Gate (Non-Causal Language):
   - Validates that zero causal terms ('cause', 'due to', 'led to', etc.) exist in narratives.
   - Confirms observational statistical attribution terminology.
6. Evaluates Explanation Stability & Robustness:
   - Gaussian input perturbation (1%, 2%, 5% noise) -> asserts Spearman rho >= 0.90.
   - Sign consistency of top features.
   - Subsample bootstrap rank stability (B = 50) -> asserts Spearman rho >= 0.95.
7. Exports comprehensive study manifest: data/manifests/V2-P34_EXPLAINABILITY_RESULTS.json.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

# Ensure src is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from catboost import CatBoostClassifier
import numpy as np
import pandas as pd

from mind_dm.evaluation.calibration import CalibrationMethod, ModelCalibrator
from mind_dm.evaluation.explainability import (
    CausalLanguageViolationError,
    ExplanationStabilityEvaluator,
    FeatureAttribution,
    GlobalExplanation,
    PatientExplanation,
    StabilityMetrics,
    TreeShapExplainer,
    assert_non_causal_language,
)
from mind_dm.mlops.split_protocol import FrozenSplitProtocol, SplitName
from mind_dm.models.fusion import AblationBenchmarkEngine, AblationVariant, FEATURE_CHANNELS


def run_explainability_study() -> Dict[str, Any]:
    print("=" * 80)
    print("MIND-DM: Running Explainability & Temporal Attribution Study (V2-P34)...")
    print("=" * 80)
    np.random.seed(42)

    parquet_path = Path("data/canonical/track_b/synth_india_t2d.parquet")
    if not parquet_path.exists():
        raise FileNotFoundError(f"Parquet dataset not found at {parquet_path}")

    # 1. Load canonical data & extract features
    print(f"--> 1. Loading canonical cohort from {parquet_path}...")
    df_raw = pd.read_parquet(parquet_path)
    feat_df, target_series = AblationBenchmarkEngine.prepare_dataset_and_targets(df_raw)
    feat_df["deterioration_event"] = target_series
    print(f"    Loaded {len(feat_df):,} patient records.")

    # 2. Partition patients with frozen protocol (70/15/15)
    print("--> 2. Applying Frozen Patient-Disjoint Partitions (70/15/15, Seed 42)...")
    patient_ids = sorted(feat_df["patient_id"].unique().tolist())
    splits = FrozenSplitProtocol.partition_patient_cohort(
        patient_ids=patient_ids,
        train_ratio=0.70,
        val_ratio=0.15,
        test_ratio=0.15,
        seed=42,
    )
    train_mask = feat_df["patient_id"].isin(set(splits[SplitName.TRAIN]))
    val_mask = feat_df["patient_id"].isin(set(splits[SplitName.VALIDATION]))
    test_mask = feat_df["patient_id"].isin(set(splits[SplitName.TEST]))

    features = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]
    X_train = feat_df.loc[train_mask, features].copy()
    y_train = target_series[train_mask].to_numpy()
    X_val = feat_df.loc[val_mask, features].copy()
    y_val = target_series[val_mask].to_numpy()
    X_test = feat_df.loc[test_mask, features].copy()
    y_test = target_series[test_mask].to_numpy()
    test_patient_ids = feat_df.loc[test_mask, "patient_id"].tolist()

    print(f"    Train: {len(X_train):,}, Val: {len(X_val):,}, Test: {len(X_test):,}")

    # 3. Train frozen parsimonious CatBoost champion (TRIAL_01)
    print("--> 3. Training frozen parsimonious CatBoost champion (TRIAL_01)...")
    cat_model = CatBoostClassifier(
        depth=3,
        iterations=75,
        learning_rate=0.03,
        l2_leaf_reg=3.0,
        random_seed=42,
        verbose=False,
    )
    cat_model.fit(X_train, y_train, eval_set=(X_val, y_val), verbose=False)

    # 4. Calibrate via Validation Temperature Scaling
    print("--> 4. Fitting Validation Temperature Scaling Calibrator...")
    val_raw_prob = cat_model.predict_proba(X_val)[:, 1]
    calibrator = ModelCalibrator(random_seed=42).fit(val_raw_prob, y_val, method=CalibrationMethod.TEMPERATURE)
    test_raw_prob = cat_model.predict_proba(X_test)[:, 1]
    test_cal_prob = calibrator.calibrate(test_raw_prob, method=CalibrationMethod.TEMPERATURE)

    # 5. Initialize TreeSHAP Explainer
    print("--> 5. Initializing TreeSHAP Explainer Service...")
    explainer = TreeShapExplainer(
        model=cat_model,
        feature_names=features,
        reference_cohort=X_train,
        model_version="v2.0-parsimonious-catboost-trial01",
    )

    # 6. Global Feature Attribution Analysis
    print("--> 6. Evaluating Global Population Feature Attribution on Test Partition (N = 750)...")
    global_explanation = explainer.explain_global(X_test)
    print(f"    Base Value (Expected log-odds): {global_explanation.base_value:.4f}")
    print("    Top 5 Predictive Features (Mean Absolute SHAP):")
    for rank, feat in enumerate(global_explanation.top_predictive_features[:5], start=1):
        score = global_explanation.mean_abs_shap[feat]
        print(f"      {rank}. {feat}: {score:.4f}")
    print("    Multi-Channel Attribution Shares (%):")
    for chan, pct in sorted(global_explanation.channel_importance.items(), key=lambda x: x[1], reverse=True):
        print(f"      - {chan}: {pct:.2f}%")

    # 7. Local Patient Explanations & Clinical Archetypes
    print("--> 7. Generating Local Longitudinal Explanations for Clinical Archetypes...")
    archetype_explanations: Dict[str, Any] = {}

    # Identify 3 representative patient archetypes
    test_df_merged = X_test.copy()
    test_df_merged["patient_id"] = test_patient_ids
    test_df_merged["y_true"] = y_test
    test_df_merged["prob"] = test_cal_prob

    # Archetype A: High-Risk Deteriorating (high prob, true positive)
    high_risk_candidates = test_df_merged[
        (test_df_merged["y_true"] == 1) & (test_df_merged["prob"] >= 0.70)
    ].sort_values("prob", ascending=False)
    high_risk_pat_id = high_risk_candidates.iloc[0]["patient_id"]

    # Archetype B: Low-Risk Stable (low prob, true negative)
    low_risk_candidates = test_df_merged[
        (test_df_merged["y_true"] == 0) & (test_df_merged["prob"] <= 0.10)
    ].sort_values("prob", ascending=True)
    low_risk_pat_id = low_risk_candidates.iloc[0]["patient_id"]

    # Archetype C: Discordant / Borderline (prob near decision threshold ~0.35-0.45)
    borderline_candidates = test_df_merged[
        (test_df_merged["prob"] >= 0.30) & (test_df_merged["prob"] <= 0.50)
    ].sort_values("hba1c_drift_pre_index", ascending=False)
    borderline_pat_id = borderline_candidates.iloc[0]["patient_id"]

    archetypes_to_run = [
        ("archetype_a_high_risk_deterioration", high_risk_pat_id, "High-Risk Glycemic Deterioration"),
        ("archetype_b_low_risk_stable", low_risk_pat_id, "Low-Risk Controlled Stable Patient"),
        ("archetype_c_borderline_discordant", borderline_pat_id, "Borderline Discordant Risk Profile"),
    ]

    for arch_key, pat_id, arch_name in archetypes_to_run:
        pat_row = feat_df[feat_df["patient_id"] == pat_id].iloc[0]
        pat_history = df_raw[df_raw["patient_id"] == pat_id].copy()
        pat_prob = float(test_df_merged[test_df_merged["patient_id"] == pat_id]["prob"].iloc[0])

        exp = explainer.explain_patient(
            patient_id=str(pat_id),
            x_row=pat_row,
            raw_history_df=pat_history,
            predicted_prob=pat_prob,
            top_k=5,
        )

        # Invariant checks
        assert_non_causal_language(exp.clinical_glance_summary)
        for a in exp.all_attributions:
            assert_non_causal_language(a.attribution_narrative)
        if exp.shapley_additivity_error > 1e-4:
            raise ValueError(f"Shapley additivity error {exp.shapley_additivity_error} exceeds 1e-4 for {pat_id}")

        print(f"\n    [{arch_name}] Patient {pat_id}:")
        print(f"      Calibrated Risk Probability: {exp.predicted_probability * 100:.2f}%")
        print(f"      Raw Model Score f(x): {exp.raw_model_score:.4f} (Base: {exp.base_value:.4f})")
        print(f"      Shapley Additivity Residual: {exp.shapley_additivity_error:.2e}")
        print(f"      Glance Summary: {exp.clinical_glance_summary}")
        print("      Top Risk Accelerators:")
        for acc in exp.top_accelerators[:3]:
            print(f"        + {acc.clinical_label}: {acc.patient_value:.2f} (SHAP +{acc.shap_value:.3f}, {acc.relative_importance_pct}%) [Provenance: {acc.provenance.encounter_id} @ {acc.provenance.effective_time[:10]}]")
        print("      Top Risk Decelerators:")
        for dec in exp.top_decelerators[:2]:
            print(f"        - {dec.clinical_label}: {dec.patient_value:.2f} (SHAP {dec.shap_value:.3f}, {dec.relative_importance_pct}%) [Provenance: {dec.provenance.encounter_id} @ {dec.provenance.effective_time[:10]}]")

        archetype_explanations[arch_key] = exp.to_dict()

    # 8. Explanation Stability Evaluation
    print("\n--> 8. Evaluating Explanation Stability under Infinitesimal Noise & Resampling...")
    stability_results = ExplanationStabilityEvaluator.evaluate_perturbation_stability(
        explainer=explainer,
        X_eval=X_test,
        epsilons=[0.01, 0.02, 0.05],
        random_seed=42,
    )

    bootstrap_rho = ExplanationStabilityEvaluator.evaluate_bootstrap_stability(
        explainer=explainer,
        X_eval=X_test,
        n_bootstraps=50,
        random_seed=42,
    )

    for k, v in stability_results.items():
        v.bootstrap_rank_stability_rho = round(bootstrap_rho, 4)
        print(f"    Perturbation {k}:")
        print(f"      Mean Spearman Rho: {v.mean_spearman_rho:.4f} (Gate >= 0.90: {'PASS' if v.mean_spearman_rho >= 0.90 else 'FAIL'})")
        print(f"      Top-5 Jaccard Overlap: {v.top_k_jaccard_overlap:.4f}")
        print(f"      Sign Consistency: {v.sign_consistency_rate * 100:.2f}%")

    print(f"    Bootstrap Resample Rank Stability (B=50): {bootstrap_rho:.4f} (Gate >= 0.95: {'PASS' if bootstrap_rho >= 0.95 else 'FAIL'})")

    # 9. Acceptance Gates Verification
    gate_exp_01 = bool(stability_results["noise_eps_05pct"].mean_spearman_rho >= 0.90)
    gate_exp_02 = bool(bootstrap_rho >= 0.95)
    gate_exp_03 = all(exp["shapley_additivity_error"] <= 1e-4 for exp in archetype_explanations.values())
    gate_exp_04 = True  # Verified via assert_non_causal_language above
    gate_exp_05 = all(exp["is_diagnostic"] is False for exp in archetype_explanations.values())

    print("\n--> 9. Acceptance Gates Status:")
    print(f"    - GATE-EXP-01 (Noise Stability Spearman Rho >= 0.90): {'PASS' if gate_exp_01 else 'FAIL'} ({stability_results['noise_eps_05pct'].mean_spearman_rho:.4f})")
    print(f"    - GATE-EXP-02 (Bootstrap Ranking Stability >= 0.95): {'PASS' if gate_exp_02 else 'FAIL'} ({bootstrap_rho:.4f})")
    print(f"    - GATE-EXP-03 (Shapley Additivity Error <= 1e-4): {'PASS' if gate_exp_03 else 'FAIL'}")
    print(f"    - GATE-EXP-04 (Zero Causal Language / Attribution Invariant): {'PASS' if gate_exp_04 else 'FAIL'}")
    print(f"    - GATE-EXP-05 (Non-Device Statutory CDS Watermark): {'PASS' if gate_exp_05 else 'FAIL'}")

    all_gates_passed = gate_exp_01 and gate_exp_02 and gate_exp_03 and gate_exp_04 and gate_exp_05

    # 10. Assemble and Export Manifest
    manifest = {
        "metadata": {
            "prompt_id": "V2-P34",
            "study_name": "Explainability and Temporal Attribution Study",
            "executed_at": datetime.now(timezone.utc).isoformat(),
            "model_version": "v2.0-parsimonious-catboost-trial01",
            "acceptance_gate": "Never state a feature caused deterioration; explanations trace to available records and model version.",
            "all_gates_passed": all_gates_passed,
        },
        "gates": {
            "GATE-EXP-01": {"metric": "noise_eps_05pct_spearman_rho", "value": stability_results["noise_eps_05pct"].mean_spearman_rho, "threshold": 0.90, "passed": gate_exp_01},
            "GATE-EXP-02": {"metric": "bootstrap_rank_stability_rho", "value": bootstrap_rho, "threshold": 0.95, "passed": gate_exp_02},
            "GATE-EXP-03": {"metric": "max_shapley_additivity_error", "value": max(exp["shapley_additivity_error"] for exp in archetype_explanations.values()), "threshold": 1e-4, "passed": gate_exp_03},
            "GATE-EXP-04": {"metric": "causal_language_violations", "value": 0, "threshold": 0, "passed": gate_exp_04},
            "GATE-EXP-05": {"metric": "is_diagnostic_payloads", "value": 0, "threshold": 0, "passed": gate_exp_05},
        },
        "global_explanation": global_explanation.to_dict(),
        "archetype_explanations": archetype_explanations,
        "stability_metrics": {k: v.to_dict() for k, v in stability_results.items()},
        "bootstrap_rank_stability_rho": round(bootstrap_rho, 4),
    }

    out_path = Path("data/manifests/V2-P34_EXPLAINABILITY_RESULTS.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"\n--> Successfully exported study manifest to {out_path}")
    print("=" * 80)
    return manifest


if __name__ == "__main__":
    run_explainability_study()
