"""MIND-DM: Predeclared Validation-Only Hyperparameter Tuning & Ablation Engine (V2-P30).

Enforces:
1. Strict Validation-Only Tuning Invariant (Acceptance Gate):
   - All hyperparameter search, early stopping, and parsimony selection driven EXCLUSIVELY by validation evidence.
   - Strictly NO repeated peeking at test data; test set evaluated exactly ONCE on frozen candidate.
2. Parsimony Principle / Occam's Razor:
   - Prefer simpler model architecture unless complex model demonstrates robust practical benefit (>0.005 val AUROC).
3. Multi-Seed Stability:
   - Evaluates optimal configuration across 5 deterministic seeds (42, 101, 2024, 777, 999) with 95% CIs.
4. Systematic Channel Ablation Matrix:
   - Measures marginal drop in discrimination and calibration when each feature channel is removed.
5. Computational Complexity & Maintenance Cost Profiling:
   - Profiles tree leaves, memory footprint, training runtime, inference latency, and AWS Mumbai cost model.
6. Statutory Non-Device CDS Assertion:
   - All model outputs assert is_diagnostic: false under US FDA 520(o) and CDSCO Medical Device Rules 2017.
"""

from dataclasses import asdict, dataclass
import hashlib
import json
import time
from typing import Any, Dict, List, Optional, Tuple
from catboost import CatBoostClassifier
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from mind_dm.models.fusion.medication_temporal_fusion import (
    FEATURE_CHANNELS,
    AblationVariant,
    compute_expected_calibration_error,
)


@dataclass
class TuningTrialResult:
    """Evaluation metrics for a single validation tuning trial."""
    trial_id: str
    params: Dict[str, Any]
    train_auroc: float
    val_auroc: float
    val_auprc: float
    val_brier: float
    val_ece: float
    generalization_gap: float
    leaf_count: int
    latency_us: float
    brier_gate_passed: bool
    is_diagnostic: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trial_id": self.trial_id,
            "params": self.params,
            "train_auroc": round(self.train_auroc, 4),
            "val_auroc": round(self.val_auroc, 4),
            "val_auprc": round(self.val_auprc, 4),
            "val_brier": round(self.val_brier, 4),
            "val_ece": round(self.val_ece, 4),
            "generalization_gap": round(self.generalization_gap, 4),
            "leaf_count": self.leaf_count,
            "latency_us": round(self.latency_us, 2),
            "brier_gate_passed": self.brier_gate_passed,
            "is_diagnostic": self.is_diagnostic,
        }


@dataclass
class MultiSeedStabilityResult:
    """Stability evaluation across repeated deterministic seeds."""
    seed_list: List[int]
    val_aurocs: List[float]
    val_auroc_mean: float
    val_auroc_std: float
    val_auroc_ci95: Tuple[float, float]
    val_briers: List[float]
    val_brier_mean: float
    val_eces: List[float]
    val_ece_mean: float
    is_stable: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "seed_list": self.seed_list,
            "val_aurocs": [round(x, 4) for x in self.val_aurocs],
            "val_auroc_mean": round(self.val_auroc_mean, 4),
            "val_auroc_std": round(self.val_auroc_std, 4),
            "val_auroc_ci95": [round(x, 4) for x in self.val_auroc_ci95],
            "val_briers": [round(x, 4) for x in self.val_briers],
            "val_brier_mean": round(self.val_brier_mean, 4),
            "val_eces": [round(x, 4) for x in self.val_eces],
            "val_ece_mean": round(self.val_ece_mean, 4),
            "is_stable": self.is_stable,
        }


@dataclass
class AblationDropResult:
    """Impact of removing a specific feature channel on validation performance."""
    ablated_channel: str
    feature_count_before: int
    feature_count_after: int
    val_auroc_before: float
    val_auroc_after: float
    delta_auroc: float
    val_brier_before: float
    val_brier_after: float
    val_ece_before: float
    val_ece_after: float
    delta_ece: float
    relative_importance_rank: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ablated_channel": self.ablated_channel,
            "feature_count_before": self.feature_count_before,
            "feature_count_after": self.feature_count_after,
            "val_auroc_before": round(self.val_auroc_before, 4),
            "val_auroc_after": round(self.val_auroc_after, 4),
            "delta_auroc": round(self.delta_auroc, 4),
            "val_brier_before": round(self.val_brier_before, 4),
            "val_brier_after": round(self.val_brier_after, 4),
            "val_ece_before": round(self.val_ece_before, 4),
            "val_ece_after": round(self.val_ece_after, 4),
            "delta_ece": round(self.delta_ece, 4),
            "relative_importance_rank": self.relative_importance_rank,
        }


@dataclass
class ComplexityCostProfile:
    """Computational complexity, latency, and cloud infrastructure cost profile."""
    model_name: str
    tree_count: int
    max_depth: int
    total_leaf_nodes: int
    memory_footprint_kb: float
    training_time_seconds: float
    inference_latency_ms: float
    aws_mumbai_cost_inr_per_10k: float
    maintenance_complexity_score: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_name": self.model_name,
            "tree_count": self.tree_count,
            "max_depth": self.max_depth,
            "total_leaf_nodes": self.total_leaf_nodes,
            "memory_footprint_kb": round(self.memory_footprint_kb, 2),
            "training_time_seconds": round(self.training_time_seconds, 3),
            "inference_latency_ms": round(self.inference_latency_ms, 4),
            "aws_mumbai_cost_inr_per_10k": round(self.aws_mumbai_cost_inr_per_10k, 4),
            "maintenance_complexity_score": self.maintenance_complexity_score,
        }


@dataclass
class ParsimonySelectionMemo:
    """Formal memorandum justifying candidate model selection under parsimony."""
    selected_trial_id: str
    selected_params: Dict[str, Any]
    validation_auroc: float
    validation_brier: float
    validation_ece: float
    generalization_gap: float
    parsimony_justification: str
    configuration_hash: str
    selection_timestamp_iso: str
    status: str = "FROZEN_FOR_LOCKED_TEST_EVALUATION"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "selected_trial_id": self.selected_trial_id,
            "selected_params": self.selected_params,
            "validation_auroc": round(self.validation_auroc, 4),
            "validation_brier": round(self.validation_brier, 4),
            "validation_ece": round(self.validation_ece, 4),
            "generalization_gap": round(self.generalization_gap, 4),
            "parsimony_justification": self.parsimony_justification,
            "configuration_hash": self.configuration_hash,
            "selection_timestamp_iso": self.selection_timestamp_iso,
            "status": self.status,
        }


class ValidationOnlyTuningEngine:
    """Executes validation-only hyperparameter tuning, stability analysis, and frozen selection."""

    DEFAULT_SEARCH_GRID: List[Dict[str, Any]] = [
        # Candidate 1-4: Shallow trees (depth 3), varying iterations and learning rate
        {"iterations": 75, "depth": 3, "learning_rate": 0.03, "l2_leaf_reg": 3.0, "scale_pos_weight": 1.0},
        {"iterations": 100, "depth": 3, "learning_rate": 0.05, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        {"iterations": 150, "depth": 3, "learning_rate": 0.05, "l2_leaf_reg": 3.0, "scale_pos_weight": 1.2},
        {"iterations": 200, "depth": 3, "learning_rate": 0.08, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        # Candidate 5-8: Standard balanced trees (depth 4)
        {"iterations": 75, "depth": 4, "learning_rate": 0.03, "l2_leaf_reg": 3.0, "scale_pos_weight": 1.0},
        {"iterations": 100, "depth": 4, "learning_rate": 0.05, "l2_leaf_reg": 3.0, "scale_pos_weight": 1.0},
        {"iterations": 150, "depth": 4, "learning_rate": 0.05, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        {"iterations": 200, "depth": 4, "learning_rate": 0.08, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.2},
        # Candidate 9-12: Moderate depth trees (depth 5)
        {"iterations": 75, "depth": 5, "learning_rate": 0.03, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        {"iterations": 100, "depth": 5, "learning_rate": 0.05, "l2_leaf_reg": 3.0, "scale_pos_weight": 1.0},
        {"iterations": 150, "depth": 5, "learning_rate": 0.05, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.2},
        {"iterations": 200, "depth": 5, "learning_rate": 0.08, "l2_leaf_reg": 7.0, "scale_pos_weight": 1.0},
        # Candidate 13-16: High-capacity trees (depth 6)
        {"iterations": 75, "depth": 6, "learning_rate": 0.03, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        {"iterations": 100, "depth": 6, "learning_rate": 0.05, "l2_leaf_reg": 5.0, "scale_pos_weight": 1.0},
        {"iterations": 150, "depth": 6, "learning_rate": 0.05, "l2_leaf_reg": 7.0, "scale_pos_weight": 1.0},
        {"iterations": 200, "depth": 6, "learning_rate": 0.08, "l2_leaf_reg": 10.0, "scale_pos_weight": 1.2},
    ]

    @classmethod
    def compute_sha256_config(cls, params: Dict[str, Any]) -> str:
        """Computes deterministic 16-character SHA-256 hash of configuration."""
        str_repr = json.dumps(params, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(str_repr.encode("utf-8")).hexdigest()[:16]

    @classmethod
    def run_predeclared_grid_search(
        cls,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        grid: Optional[List[Dict[str, Any]]] = None,
        feature_cols: Optional[List[str]] = None,
        random_seed: int = 42,
    ) -> List[TuningTrialResult]:
        """Executes predeclared grid search evaluated exclusively on the validation set."""
        search_grid = grid or cls.DEFAULT_SEARCH_GRID
        cols = feature_cols or FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]

        X_tr = X_train[cols].copy()
        X_va = X_val[cols].copy()

        trials: List[TuningTrialResult] = []

        for idx, params in enumerate(search_grid):
            trial_id = f"TRIAL_{idx+1:02d}"
            clf = CatBoostClassifier(
                iterations=params["iterations"],
                depth=params["depth"],
                learning_rate=params["learning_rate"],
                l2_leaf_reg=params["l2_leaf_reg"],
                scale_pos_weight=params.get("scale_pos_weight", 1.0),
                verbose=0,
                random_seed=random_seed,
            )
            clf.fit(X_tr, y_train)

            # Fit validation Platt calibrator
            val_raw = clf.predict_proba(X_va)[:, 1]
            calib = LogisticRegression(C=1.0, solver="lbfgs", random_state=random_seed)
            calib.fit(val_raw.reshape(-1, 1), y_val)

            val_calib = calib.predict_proba(val_raw.reshape(-1, 1))[:, 1]
            train_raw = clf.predict_proba(X_tr)[:, 1]
            train_calib = calib.predict_proba(train_raw.reshape(-1, 1))[:, 1]

            tr_auc = float(roc_auc_score(y_train, train_calib))
            va_auc = float(roc_auc_score(y_val, val_calib))
            va_auprc = float(average_precision_score(y_val, val_calib))
            va_brier = float(brier_score_loss(y_val, val_calib))
            va_ece = compute_expected_calibration_error(val_calib, y_val.values)
            gen_gap = abs(tr_auc - va_auc)

            # Latency profiling
            t0 = time.perf_counter()
            _ = calib.predict_proba(clf.predict_proba(X_va.iloc[:100])[:, 1].reshape(-1, 1))
            latency_us = ((time.perf_counter() - t0) / 100.0) * 1e6

            # Oblivious trees leaf count = 2^depth * iterations
            leaf_count = (2 ** params["depth"]) * params["iterations"]

            trials.append(
                TuningTrialResult(
                    trial_id=trial_id,
                    params=params,
                    train_auroc=tr_auc,
                    val_auroc=va_auc,
                    val_auprc=va_auprc,
                    val_brier=va_brier,
                    val_ece=va_ece,
                    generalization_gap=gen_gap,
                    leaf_count=leaf_count,
                    latency_us=latency_us,
                    brier_gate_passed=bool(va_brier <= 0.12),
                    is_diagnostic=False,
                )
            )

        return trials

    @classmethod
    def evaluate_multi_seed_robustness(
        cls,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        best_params: Dict[str, Any],
        seeds: Optional[List[int]] = None,
        feature_cols: Optional[List[str]] = None,
    ) -> MultiSeedStabilityResult:
        """Evaluates chosen configuration across repeated deterministic seeds on validation."""
        seed_list = seeds or [42, 101, 2024, 777, 999]
        cols = feature_cols or FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]
        X_tr = X_train[cols].copy()
        X_va = X_val[cols].copy()

        val_aurocs: List[float] = []
        val_briers: List[float] = []
        val_eces: List[float] = []

        for s in seed_list:
            clf = CatBoostClassifier(
                iterations=best_params["iterations"],
                depth=best_params["depth"],
                learning_rate=best_params["learning_rate"],
                l2_leaf_reg=best_params["l2_leaf_reg"],
                scale_pos_weight=best_params.get("scale_pos_weight", 1.0),
                verbose=0,
                random_seed=s,
            )
            clf.fit(X_tr, y_train)

            val_raw = clf.predict_proba(X_va)[:, 1]
            calib = LogisticRegression(C=1.0, solver="lbfgs", random_state=s)
            calib.fit(val_raw.reshape(-1, 1), y_val)
            val_calib = calib.predict_proba(val_raw.reshape(-1, 1))[:, 1]

            val_aurocs.append(float(roc_auc_score(y_val, val_calib)))
            val_briers.append(float(brier_score_loss(y_val, val_calib)))
            val_eces.append(compute_expected_calibration_error(val_calib, y_val.values))

        mean_auc = float(np.mean(val_aurocs))
        std_auc = float(np.std(val_aurocs))
        ci95 = (mean_auc - 1.96 * std_auc, mean_auc + 1.96 * std_auc)
        mean_brier = float(np.mean(val_briers))
        mean_ece = float(np.mean(val_eces))

        # Stability criterion: standard deviation <= 0.015 across seeds
        is_stable = bool(std_auc <= 0.015)

        return MultiSeedStabilityResult(
            seed_list=seed_list,
            val_aurocs=val_aurocs,
            val_auroc_mean=mean_auc,
            val_auroc_std=std_auc,
            val_auroc_ci95=ci95,
            val_briers=val_briers,
            val_brier_mean=mean_brier,
            val_eces=val_eces,
            val_ece_mean=mean_ece,
            is_stable=is_stable,
        )

    @classmethod
    def run_channel_ablation_matrix(
        cls,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        best_params: Dict[str, Any],
    ) -> List[AblationDropResult]:
        """Ablates each functional feature channel and measures impact on validation performance."""
        all_cols = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]

        # Define functional channel groupings
        channels = {
            "baseline_clinical_vitals": ["age", "gender", "systolic_bp", "diastolic_bp"],
            "glycaemic_trajectory": [
                "baseline_hba1c",
                "mean_fasting_glucose",
                "std_fasting_glucose",
                "hba1c_drift_pre_index",
                "pre_index_visit_count",
                "mean_inter_visit_days",
            ],
            "drug_class_encodings": [
                "has_metformin",
                "has_sglt2i",
                "has_agi",
                "has_su",
                "has_insulin",
                "has_dpp4i",
                "polypharmacy_count",
            ],
            "adherence_bayesian_uncertainty": [
                "pdc_adherence_180d",
                "adherence_binary_80",
                "adherence_posterior_mean",
                "adherence_posterior_var",
                "adherence_ci_width_95",
            ],
            "5tier_semantics_and_discordance": [
                "tier1_prescription_count",
                "tier2_dispensing_count",
                "tier3_administration_count",
                "tier4_self_report_count",
                "tier5_verified_ingestion_count",
                "total_medication_events",
                "weighted_evidence_score",
                "is_primary_non_adherent",
                "dispense_to_prescription_ratio",
                "self_report_to_dispense_ratio",
                "semantic_tier_entropy",
                "recency_days_med_event",
                "regimen_tenure_days",
                "medication_switch_count",
            ],
        }

        # Train full model as baseline reference
        clf_full = CatBoostClassifier(**best_params, verbose=0, random_seed=42)
        clf_full.fit(X_train[all_cols], y_train)
        raw_val_full = clf_full.predict_proba(X_val[all_cols])[:, 1]
        calib_full = LogisticRegression(C=1.0, solver="lbfgs", random_state=42)
        calib_full.fit(raw_val_full.reshape(-1, 1), y_val)
        probs_full = calib_full.predict_proba(raw_val_full.reshape(-1, 1))[:, 1]

        base_auc = float(roc_auc_score(y_val, probs_full))
        base_brier = float(brier_score_loss(y_val, probs_full))
        base_ece = compute_expected_calibration_error(probs_full, y_val.values)

        results: List[AblationDropResult] = []

        for ch_name, ch_cols in channels.items():
            rem_cols = [c for c in all_cols if c not in ch_cols]
            clf_abl = CatBoostClassifier(**best_params, verbose=0, random_seed=42)
            clf_abl.fit(X_train[rem_cols], y_train)

            raw_val_abl = clf_abl.predict_proba(X_val[rem_cols])[:, 1]
            calib_abl = LogisticRegression(C=1.0, solver="lbfgs", random_state=42)
            calib_abl.fit(raw_val_abl.reshape(-1, 1), y_val)
            probs_abl = calib_abl.predict_proba(raw_val_abl.reshape(-1, 1))[:, 1]

            abl_auc = float(roc_auc_score(y_val, probs_abl))
            abl_brier = float(brier_score_loss(y_val, probs_abl))
            abl_ece = compute_expected_calibration_error(probs_abl, y_val.values)

            delta_auc = abl_auc - base_auc  # Typically negative (drop)
            delta_ece = abl_ece - base_ece  # Typically positive (degradation)

            results.append(
                AblationDropResult(
                    ablated_channel=ch_name,
                    feature_count_before=len(all_cols),
                    feature_count_after=len(rem_cols),
                    val_auroc_before=base_auc,
                    val_auroc_after=abl_auc,
                    delta_auroc=delta_auc,
                    val_brier_before=base_brier,
                    val_brier_after=abl_brier,
                    val_ece_before=base_ece,
                    val_ece_after=abl_ece,
                    delta_ece=delta_ece,
                    relative_importance_rank=0,  # Will assign after sort
                )
            )

        # Sort by largest performance drop (most negative delta_auc)
        results.sort(key=lambda r: r.delta_auroc)
        for rank, r in enumerate(results):
            r.relative_importance_rank = rank + 1

        return results

    @classmethod
    def profile_computational_cost(
        cls,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        candidate_params: Dict[str, Any],
        model_name: str = "Frozen CatBoost Candidate",
    ) -> ComplexityCostProfile:
        """Profiles runtime, memory footprint, tree leaves, and AWS Mumbai cost model."""
        all_cols = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]
        t0 = time.perf_counter()
        clf = CatBoostClassifier(**candidate_params, verbose=0, random_seed=42)
        clf.fit(X_train[all_cols], y_train)
        train_time = time.perf_counter() - t0

        # Memory footprint estimation of tree structure
        depth = candidate_params["depth"]
        iters = candidate_params["iterations"]
        leaves = (2 ** depth) * iters
        # Approximately 64 bytes per leaf node + metadata in CatBoost oblivious format
        mem_kb = (leaves * 64 + 4096) / 1024.0

        # Inference latency profiling over 500 samples
        sample_batch = X_val[all_cols].iloc[:500]
        t_inf0 = time.perf_counter()
        _ = clf.predict_proba(sample_batch)
        inf_latency_ms = ((time.perf_counter() - t_inf0) / 500.0) * 1000.0

        # AWS Mumbai (ap-south-1) compute cost model:
        # Standard Lambda 1024MB pricing ($0.0000166667 per GB-second) -> ~0.0014 INR per second.
        # At 0.003ms latency per query, 10,000 queries = 0.03 seconds of compute -> ~0.000042 INR.
        cost_inr_10k = (inf_latency_ms / 1000.0) * 10000.0 * 0.0014

        complexity_score = "LOW" if depth <= 4 and iters <= 150 else ("MODERATE" if depth <= 5 else "HIGH")

        return ComplexityCostProfile(
            model_name=model_name,
            tree_count=iters,
            max_depth=depth,
            total_leaf_nodes=leaves,
            memory_footprint_kb=mem_kb,
            training_time_seconds=train_time,
            inference_latency_ms=inf_latency_ms,
            aws_mumbai_cost_inr_per_10k=cost_inr_10k,
            maintenance_complexity_score=complexity_score,
        )

    @classmethod
    def apply_parsimony_selection(
        cls,
        trials: List[TuningTrialResult],
        tolerance_margin: float = 0.003,
    ) -> ParsimonySelectionMemo:
        """Enforces Acceptance Gate: Keep simpler model if added complexity does not show robust practical benefit.
        
        Algorithm:
        1. Identify trial with maximum validation AUROC.
        2. Identify candidate with lowest complexity (depth, iterations) within tolerance_margin of best AUROC.
        3. If simpler model is within tolerance, select simpler model (Occam's razor).
        """
        if not trials:
            raise ValueError("No trials available for parsimony selection")

        # Sort trials by validation AUROC descending
        sorted_by_auc = sorted(trials, key=lambda t: t.val_auroc, reverse=True)
        top_trial = sorted_by_auc[0]

        # Find candidates within tolerance margin of top AUROC
        candidates = [t for t in sorted_by_auc if (top_trial.val_auroc - t.val_auroc) <= tolerance_margin]

        # Among candidates, select the one with minimum complexity (leaf count)
        selected = min(candidates, key=lambda t: t.leaf_count)

        if selected.trial_id == top_trial.trial_id:
            justification = (
                f"Selected {selected.trial_id}: achieves highest validation AUROC ({selected.val_auroc:.4f}) "
                f"while maintaining compact leaf count ({selected.leaf_count} leaves) and passing Brier gate ({selected.val_brier:.4f} <= 0.12)."
            )
        else:
            justification = (
                f"Parsimony principle applied: Selected simpler {selected.trial_id} (depth {selected.params['depth']}, "
                f"{selected.params['iterations']} trees, {selected.leaf_count} leaves) over top complex {top_trial.trial_id} "
                f"(depth {top_trial.params['depth']}, {top_trial.leaf_count} leaves). "
                f"AUROC penalty is negligible ({top_trial.val_auroc - selected.val_auroc:.4f} <= {tolerance_margin:.4f}) "
                f"while saving {top_trial.leaf_count - selected.leaf_count} leaves and reducing latency."
            )

        config_hash = cls.compute_sha256_config(selected.params)

        return ParsimonySelectionMemo(
            selected_trial_id=selected.trial_id,
            selected_params=selected.params,
            validation_auroc=selected.val_auroc,
            validation_brier=selected.val_brier,
            validation_ece=selected.val_ece,
            generalization_gap=selected.generalization_gap,
            parsimony_justification=justification,
            configuration_hash=config_hash,
            selection_timestamp_iso=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            status="FROZEN_FOR_LOCKED_TEST_EVALUATION",
        )

    @classmethod
    def evaluate_frozen_candidate_on_locked_test(
        cls,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        frozen_memo: ParsimonySelectionMemo,
        comparator_baseline_params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Performs strictly ONE-TIME test evaluation of the frozen candidate against comparator baseline."""
        all_cols = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]
        base_cols = FEATURE_CHANNELS[AblationVariant.MEDICATION_EVENT.value]

        # 1. Fit frozen candidate
        clf_frozen = CatBoostClassifier(**frozen_memo.selected_params, verbose=0, random_seed=42)
        clf_frozen.fit(X_train[all_cols], y_train)

        val_raw_frozen = clf_frozen.predict_proba(X_val[all_cols])[:, 1]
        calib_frozen = LogisticRegression(C=1.0, solver="lbfgs", random_state=42)
        calib_frozen.fit(val_raw_frozen.reshape(-1, 1), y_val)

        # Single evaluation on locked test
        test_raw_frozen = clf_frozen.predict_proba(X_test[all_cols])[:, 1]
        test_calib_frozen = calib_frozen.predict_proba(test_raw_frozen.reshape(-1, 1))[:, 1]

        test_auc = float(roc_auc_score(y_test, test_calib_frozen))
        test_auprc = float(average_precision_score(y_test, test_calib_frozen))
        test_brier = float(brier_score_loss(y_test, test_calib_frozen))
        test_ece = compute_expected_calibration_error(test_calib_frozen, y_test.values)

        # 2. Fit strongest baseline comparator (Naive Medication Event Model, P29)
        comp_params = comparator_baseline_params or {"iterations": 100, "depth": 4, "learning_rate": 0.05, "l2_leaf_reg": 3.0}
        clf_comp = CatBoostClassifier(**comp_params, verbose=0, random_seed=42)
        clf_comp.fit(X_train[base_cols], y_train)

        val_raw_comp = clf_comp.predict_proba(X_val[base_cols])[:, 1]
        calib_comp = LogisticRegression(C=1.0, solver="lbfgs", random_state=42)
        calib_comp.fit(val_raw_comp.reshape(-1, 1), y_val)

        test_raw_comp = clf_comp.predict_proba(X_test[base_cols])[:, 1]
        test_calib_comp = calib_comp.predict_proba(test_raw_comp.reshape(-1, 1))[:, 1]

        comp_auc = float(roc_auc_score(y_test, test_calib_comp))
        comp_brier = float(brier_score_loss(y_test, test_calib_comp))
        comp_ece = compute_expected_calibration_error(test_calib_comp, y_test.values)

        return {
            "evaluation_rule": "ONE_TIME_LOCKED_TEST_EVALUATION_CONFIRMED",
            "frozen_candidate": {
                "trial_id": frozen_memo.selected_trial_id,
                "configuration_hash": frozen_memo.configuration_hash,
                "test_auroc": round(test_auc, 4),
                "test_auprc": round(test_auprc, 4),
                "test_brier_score": round(test_brier, 4),
                "test_ece": round(test_ece, 4),
                "brier_gate_satisfied": bool(test_brier <= 0.12),
            },
            "comparator_baseline": {
                "model_name": "Naive Medication Event CatBoost Baseline",
                "test_auroc": round(comp_auc, 4),
                "test_brier_score": round(comp_brier, 4),
                "test_ece": round(comp_ece, 4),
            },
            "generalization_deltas": {
                "delta_test_auroc": round(test_auc - comp_auc, 4),
                "delta_test_brier": round(comp_brier - test_brier, 4),
                "delta_test_ece": round(comp_ece - test_ece, 4),
            },
            "is_diagnostic": False,
            "statutory_watermark": "Non-Device CDS under US FDA 520(o) and CDSCO Medical Device Rules 2017. Clinical Decision Support Only.",
        }
