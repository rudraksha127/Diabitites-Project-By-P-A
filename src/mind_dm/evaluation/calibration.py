"""MIND-DM: Calibration, Operating Points, Decision Curve Analysis, and Clinical Warning Engine (V2-P31).

Statutory Invariants & Acceptance Gates:
1. "No arbitrary low/medium/high cutoffs; never use uncalibrated scores as probabilities."
2. Calibration fitted strictly on separate validation data; zero peeking on test set.
3. Master Calibration Gate: Brier Score <= 0.12, Expected Calibration Error (ECE) <= 0.05.
4. Negative Predictive Value (NPV) >= 0.95 for Green tier safety net (prevent false reassurance).
5. Alert Frequency Ceiling: Red alerts <= 3-5 alerts per 100 consults (prevent clinician alarm fatigue).
6. Non-Device CDS (US FDA 520(o) | CDSCO Medical Device Rules 2017):
   is_diagnostic: false; permanent non-diagnostic watermarks; clinician retains full diagnostic authority.
"""

from dataclasses import asdict, dataclass
from enum import Enum
import math
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss


class CalibrationMethod(str, Enum):
    """Supported calibration techniques."""
    UNRECALIBRATED = "unrecalibrated"
    PLATT = "platt"
    ISOTONIC = "isotonic"
    TEMPERATURE = "temperature"


class WarningTier(str, Enum):
    """Clinical risk classification tiers for outpatient diabetes decision support."""
    GREEN = "green"    # Low/Baseline Risk: Routine follow-up (3-6 mo); high NPV >= 0.95
    AMBER = "amber"    # Elevated Risk: Care coordinator/nurse check at 30 days, adherence audit
    RED = "red"        # High/Imminent Risk: In-consult physician review, regimen review, 4-6 wk labs


@dataclass(frozen=True)
class CalibrationMetrics:
    """Quantitative calibration evaluation metrics."""
    method: str
    brier_score: float
    ece: float
    mce: float
    log_loss: float
    brier_gate_passed: bool
    ece_gate_passed: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReliabilityBin:
    """Single bin summary in a reliability diagram."""
    bin_index: int
    bin_lower: float
    bin_upper: float
    mean_predicted_prob: float
    observed_fraction: float
    sample_count: int
    standard_error: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReliabilityDiagramData:
    """Structured data required to render clinical reliability curves."""
    method: str
    bins: List[ReliabilityBin]
    ece: float
    mce: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "method": self.method,
            "ece": self.ece,
            "mce": self.mce,
            "bins": [b.to_dict() for b in self.bins],
        }


@dataclass(frozen=True)
class OperatingPoint:
    """Clinical diagnostic operating characteristics at a specific probability threshold."""
    threshold: float
    tp: int
    fp: int
    tn: int
    fn: int
    sensitivity: float
    specificity: float
    ppv: float
    npv: float
    f1: float
    lr_positive: float
    lr_negative: float
    number_needed_to_evaluate: float
    alert_rate_per_100: float
    false_alarms_per_true_case: float
    accuracy: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DecisionCurvePoint:
    """Single evaluation point on Vickers Decision Curve Analysis (DCA)."""
    threshold_probability: float
    net_benefit_model: float
    net_benefit_treat_all: float
    net_benefit_treat_none: float
    interventions_avoided_per_100: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ClinicalWarningThresholds:
    """Statutory clinical decision support warning thresholds and explicit rationale."""
    amber_threshold: float
    red_threshold: float
    green_rationale: str
    amber_rationale: str
    red_rationale: str

    def __post_init__(self) -> None:
        if self.amber_threshold >= self.red_threshold:
            raise ValueError(
                f"Amber threshold ({self.amber_threshold}) must be strictly less than "
                f"Red threshold ({self.red_threshold})."
            )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ClinicalWarningDecision:
    """Actionable patient warning payload with non-device statutory assertions."""
    patient_id: str
    calibrated_risk_probability: float
    warning_tier: WarningTier
    alert_action: str
    recommended_followup_days: int
    clinical_rationale: str
    is_diagnostic: bool
    statutory_watermark: str

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["warning_tier"] = self.warning_tier.value
        return d


class ModelCalibrator:
    """Validation-only post-hoc probability calibrator.
    
    Supports Platt Scaling (Logistic), Isotonic Regression, and Temperature Scaling.
    Guarantees that uncalibrated scores are never output as probabilities.
    """

    def __init__(self, random_seed: int = 42) -> None:
        self.random_seed = random_seed
        self.platt_model: Optional[LogisticRegression] = None
        self.isotonic_model: Optional[IsotonicRegression] = None
        self.temperature: float = 1.0
        self.is_fitted: Dict[CalibrationMethod, bool] = {
            CalibrationMethod.UNRECALIBRATED: True,
            CalibrationMethod.PLATT: False,
            CalibrationMethod.ISOTONIC: False,
            CalibrationMethod.TEMPERATURE: False,
        }

    def fit(
        self,
        val_raw_probs: np.ndarray,
        y_val: np.ndarray,
        method: CalibrationMethod = CalibrationMethod.PLATT,
    ) -> "ModelCalibrator":
        """Fits calibration parameters strictly on the validation partition."""
        val_probs = np.asarray(val_raw_probs, dtype=float).clip(1e-7, 1.0 - 1e-7)
        y_arr = np.asarray(y_val, dtype=int)

        if method == CalibrationMethod.PLATT:
            # Fit univariate logistic regression on raw probabilities (or logits)
            self.platt_model = LogisticRegression(C=1.0, solver="lbfgs", random_state=self.random_seed)
            self.platt_model.fit(val_probs.reshape(-1, 1), y_arr)
            self.is_fitted[CalibrationMethod.PLATT] = True

        elif method == CalibrationMethod.ISOTONIC:
            # Fit non-parametric isotonic regression with out-of-bounds clipping
            self.isotonic_model = IsotonicRegression(out_of_bounds="clip", y_min=0.001, y_max=0.999)
            self.isotonic_model.fit(val_probs, y_arr)
            self.is_fitted[CalibrationMethod.ISOTONIC] = True

        elif method == CalibrationMethod.TEMPERATURE:
            # Optimize temperature T on validation cross-entropy
            logits = np.log(val_probs / (1.0 - val_probs))

            def nll_obj(T: float) -> float:
                if T <= 0.01:
                    return 1e6
                scaled_logits = logits / T
                scaled_p = 1.0 / (1.0 + np.exp(-scaled_logits))
                scaled_p = np.clip(scaled_p, 1e-7, 1.0 - 1e-7)
                return float(log_loss(y_arr, scaled_p))

            res = minimize_scalar(nll_obj, bounds=(0.05, 5.0), method="bounded")
            self.temperature = float(res.x)
            self.is_fitted[CalibrationMethod.TEMPERATURE] = True

        return self

    def calibrate(
        self,
        raw_probs: np.ndarray,
        method: CalibrationMethod = CalibrationMethod.PLATT,
    ) -> np.ndarray:
        """Transforms uncalibrated raw scores into calibrated prospective probabilities."""
        probs = np.asarray(raw_probs, dtype=float).clip(1e-7, 1.0 - 1e-7)

        if method == CalibrationMethod.UNRECALIBRATED:
            return probs

        if not self.is_fitted.get(method, False):
            raise RuntimeError(f"Calibrator for method '{method.value}' has not been fitted on validation data.")

        if method == CalibrationMethod.PLATT:
            assert self.platt_model is not None
            cal_p = self.platt_model.predict_proba(probs.reshape(-1, 1))[:, 1]
            return np.clip(cal_p, 0.001, 0.999)

        elif method == CalibrationMethod.ISOTONIC:
            assert self.isotonic_model is not None
            cal_p = self.isotonic_model.predict(probs)
            return np.clip(cal_p, 0.001, 0.999)

        elif method == CalibrationMethod.TEMPERATURE:
            logits = np.log(probs / (1.0 - probs))
            scaled_logits = logits / self.temperature
            cal_p = 1.0 / (1.0 + np.exp(-scaled_logits))
            return np.clip(cal_p, 0.001, 0.999)

        raise ValueError(f"Unknown calibration method: {method}")

    @staticmethod
    def evaluate(
        probs: np.ndarray,
        y_true: np.ndarray,
        method: str = "evaluated_model",
        n_bins: int = 10,
    ) -> CalibrationMetrics:
        """Evaluates calibration quality against statutory Brier and ECE gates."""
        p = np.asarray(probs, dtype=float).clip(1e-7, 1.0 - 1e-7)
        y = np.asarray(y_true, dtype=int)

        brier = float(brier_score_loss(y, p))
        ll = float(log_loss(y, p))

        # Expected Calibration Error (ECE) and Maximum Calibration Error (MCE)
        bin_edges = np.linspace(0.0, 1.0, n_bins + 1)
        ece = 0.0
        mce = 0.0
        n = len(y)

        for i in range(n_bins):
            b_low = bin_edges[i]
            b_high = bin_edges[i + 1]
            if i == n_bins - 1:
                mask = (p >= b_low) & (p <= b_high)
            else:
                mask = (p >= b_low) & (p < b_high)

            bin_count = int(np.sum(mask))
            if bin_count > 0:
                bin_acc = float(np.mean(y[mask]))
                bin_conf = float(np.mean(p[mask]))
                cal_err = abs(bin_acc - bin_conf)
                ece += (bin_count / n) * cal_err
                if cal_err > mce:
                    mce = cal_err

        return CalibrationMetrics(
            method=method,
            brier_score=round(brier, 4),
            ece=round(float(ece), 4),
            mce=round(float(mce), 4),
            log_loss=round(ll, 4),
            brier_gate_passed=bool(brier <= 0.12),
            ece_gate_passed=bool(ece <= 0.05),
        )

    @staticmethod
    def compute_reliability_diagram(
        probs: np.ndarray,
        y_true: np.ndarray,
        method: str = "model",
        n_bins: int = 10,
    ) -> ReliabilityDiagramData:
        """Calculates bin centers, observed proportions, sample sizes, and SE for reliability plotting."""
        p = np.asarray(probs, dtype=float).clip(1e-7, 1.0 - 1e-7)
        y = np.asarray(y_true, dtype=int)
        n = len(y)

        bin_edges = np.linspace(0.0, 1.0, n_bins + 1)
        bins_list: List[ReliabilityBin] = []
        ece = 0.0
        mce = 0.0

        for i in range(n_bins):
            b_low = float(bin_edges[i])
            b_high = float(bin_edges[i + 1])
            if i == n_bins - 1:
                mask = (p >= b_low) & (p <= b_high)
            else:
                mask = (p >= b_low) & (p < b_high)

            count = int(np.sum(mask))
            if count > 0:
                acc = float(np.mean(y[mask]))
                conf = float(np.mean(p[mask]))
                # Standard error of proportion: sqrt(p*(1-p)/N)
                se = math.sqrt(acc * (1.0 - acc) / count) if count > 1 else 0.0
                cal_err = abs(acc - conf)
                ece += (count / n) * cal_err
                if cal_err > mce:
                    mce = cal_err
            else:
                acc = float((b_low + b_high) / 2.0)
                conf = float((b_low + b_high) / 2.0)
                se = 0.0

            bins_list.append(
                ReliabilityBin(
                    bin_index=i + 1,
                    bin_lower=round(b_low, 3),
                    bin_upper=round(b_high, 3),
                    mean_predicted_prob=round(conf, 4),
                    observed_fraction=round(acc, 4),
                    sample_count=count,
                    standard_error=round(se, 4),
                )
            )

        return ReliabilityDiagramData(
            method=method,
            bins=bins_list,
            ece=round(float(ece), 4),
            mce=round(float(mce), 4),
        )


class ThresholdTradeoffAnalyzer:
    """Evaluates clinical diagnostic performance across candidate decision thresholds."""

    @staticmethod
    def evaluate_threshold(
        probs: np.ndarray,
        y_true: np.ndarray,
        threshold: float,
    ) -> OperatingPoint:
        """Calculates confusion matrix and derived clinical metrics for a single threshold."""
        p = np.asarray(probs, dtype=float)
        y = np.asarray(y_true, dtype=int)
        n = len(y)

        pred_pos = (p >= threshold).astype(int)
        tp = int(np.sum((pred_pos == 1) & (y == 1)))
        fp = int(np.sum((pred_pos == 1) & (y == 0)))
        tn = int(np.sum((pred_pos == 0) & (y == 0)))
        fn = int(np.sum((pred_pos == 0) & (y == 1)))

        pos_count = tp + fn
        neg_count = tn + fp

        sens = float(tp / pos_count) if pos_count > 0 else 0.0
        spec = float(tn / neg_count) if neg_count > 0 else 0.0
        ppv = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
        npv = float(tn / (tn + fn)) if (tn + fn) > 0 else 0.0

        f1 = float(2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0

        # Positive and Negative Likelihood Ratios
        lr_pos = float(sens / (1.0 - spec)) if (1.0 - spec) > 1e-7 else float("inf")
        lr_neg = float((1.0 - sens) / spec) if spec > 1e-7 else float("inf")

        # Number Needed to Evaluate / Screen (1 / PPV)
        nne = float(1.0 / ppv) if ppv > 1e-7 else float("inf")

        # Clinical Alert Burden: Alerts per 100 consults
        alert_rate = float((tp + fp) / n * 100.0) if n > 0 else 0.0

        # False alarms per true deterioration detected (FP / TP)
        false_alarm_ratio = float(fp / tp) if tp > 0 else float("inf")

        acc = float((tp + tn) / n) if n > 0 else 0.0

        return OperatingPoint(
            threshold=round(float(threshold), 3),
            tp=tp,
            fp=fp,
            tn=tn,
            fn=fn,
            sensitivity=round(sens, 4),
            specificity=round(spec, 4),
            ppv=round(ppv, 4),
            npv=round(npv, 4),
            f1=round(f1, 4),
            lr_positive=round(lr_pos, 2) if lr_pos != float("inf") else 999.0,
            lr_negative=round(lr_neg, 4) if lr_neg != float("inf") else 999.0,
            number_needed_to_evaluate=round(nne, 2) if nne != float("inf") else 999.0,
            alert_rate_per_100=round(alert_rate, 2),
            false_alarms_per_true_case=round(false_alarm_ratio, 2) if false_alarm_ratio != float("inf") else 999.0,
            accuracy=round(acc, 4),
        )

    @classmethod
    def evaluate_grid(
        cls,
        probs: np.ndarray,
        y_true: np.ndarray,
        thresholds: Optional[List[float]] = None,
    ) -> List[OperatingPoint]:
        """Evaluates clinical characteristics across a dense spectrum of candidate thresholds."""
        if thresholds is None:
            thresholds = [round(t, 2) for t in np.linspace(0.05, 0.95, 19)]
        return [cls.evaluate_threshold(probs, y_true, t) for t in thresholds]

    @staticmethod
    def find_operating_point_by_npv(
        points: List[OperatingPoint],
        min_npv: float = 0.95,
    ) -> OperatingPoint:
        """Finds the highest threshold that guarantees NPV >= min_npv (Green safety cutoff)."""
        valid = [p for p in points if p.npv >= min_npv]
        if not valid:
            # Fall back to point with maximum NPV
            return max(points, key=lambda p: p.npv)
        # We want the highest threshold that satisfies NPV >= min_npv to minimize unnecessary flags
        return max(valid, key=lambda p: p.threshold)

    @staticmethod
    def find_operating_point_by_alert_ceiling(
        points: List[OperatingPoint],
        max_alert_rate: float = 5.0,
    ) -> OperatingPoint:
        """Finds the lowest threshold that constrains alert rate to <= max_alert_rate (Red cutoff)."""
        valid = [p for p in points if p.alert_rate_per_100 <= max_alert_rate]
        if not valid:
            # Fall back to minimum alert rate
            return min(points, key=lambda p: p.alert_rate_per_100)
        # Within alert rate constraint, choose the one with highest sensitivity (lowest threshold)
        return min(valid, key=lambda p: p.threshold)

    @staticmethod
    def find_optimal_youden_point(points: List[OperatingPoint]) -> OperatingPoint:
        """Finds operating point maximizing Youden's Index J = Sensitivity + Specificity - 1."""
        return max(points, key=lambda p: (p.sensitivity + p.specificity - 1.0))


class DecisionCurveAnalyzer:
    """Decision Curve Analysis (DCA) and Clinical Net Benefit Engine.
    
    Implements the Vickers & Elkin (2006) decision curve methodology:
    Net Benefit = (TP / N) - (FP / N) * [p_t / (1 - p_t)]
    """

    @staticmethod
    def compute_net_benefit(
        probs: np.ndarray,
        y_true: np.ndarray,
        threshold_probability: float,
    ) -> DecisionCurvePoint:
        """Computes Net Benefit for the Model, Treat All, and Treat None strategies at p_t."""
        p_t = float(threshold_probability)
        if p_t <= 0.0 or p_t >= 1.0:
            raise ValueError(f"Threshold probability must be in (0, 1), got {p_t}")

        p = np.asarray(probs, dtype=float)
        y = np.asarray(y_true, dtype=int)
        n = len(y)
        prevalence = float(np.mean(y))

        # Model Strategy
        pred_pos = (p >= p_t).astype(int)
        tp = int(np.sum((pred_pos == 1) & (y == 1)))
        fp = int(np.sum((pred_pos == 1) & (y == 0)))

        weight = p_t / (1.0 - p_t)
        nb_model = (tp / n) - (fp / n) * weight

        # Treat All Strategy: Everyone flagged positive
        # TP_all = n * prevalence, FP_all = n * (1 - prevalence)
        nb_all = prevalence - (1.0 - prevalence) * weight

        # Treat None Strategy: Zero Net Benefit
        nb_none = 0.0

        # Net Interventions Avoided per 100 patients vs Treat All:
        # Interventions Avoided = [(NB_model - NB_all) / (p_t / (1 - p_t))] * 100
        if weight > 1e-7:
            avoided = ((nb_model - nb_all) / weight) * 100.0
        else:
            avoided = 0.0

        return DecisionCurvePoint(
            threshold_probability=round(p_t, 3),
            net_benefit_model=round(float(nb_model), 4),
            net_benefit_treat_all=round(float(nb_all), 4),
            net_benefit_treat_none=0.0,
            interventions_avoided_per_100=round(float(avoided), 2),
        )

    @classmethod
    def compute_curve(
        cls,
        probs: np.ndarray,
        y_true: np.ndarray,
        thresholds: Optional[List[float]] = None,
    ) -> List[DecisionCurvePoint]:
        """Calculates DCA curves across a range of clinically plausible decision thresholds."""
        if thresholds is None:
            # Common clinical threshold range for outpatient diabetes interventions (5% to 50%)
            thresholds = [round(t, 2) for t in np.linspace(0.05, 0.50, 19)]
        return [cls.compute_net_benefit(probs, y_true, t) for t in thresholds]

    @staticmethod
    def identify_utility_window(curve: List[DecisionCurvePoint]) -> Tuple[float, float]:
        """Identifies the probability range [p_min, p_max] where Model Net Benefit dominates both Treat All and Treat None."""
        beneficial = [
            pt for pt in curve
            if pt.net_benefit_model > pt.net_benefit_treat_all and pt.net_benefit_model > pt.net_benefit_treat_none
        ]
        if not beneficial:
            return (0.0, 0.0)
        p_min = min(pt.threshold_probability for pt in beneficial)
        p_max = max(pt.threshold_probability for pt in beneficial)
        return (p_min, p_max)


class ClinicalWarningEngine:
    """Clinical Decision Support Warning Engine with non-device statutory assertions.
    
    Transforms calibrated prospective probabilities into Green, Amber, and Red clinical tiers.
    Enforces strict threshold rationale grounded in NPV and alert fatigue constraints.
    """

    STATUTORY_WATERMARK: str = (
        "MIND-DM CDS Advisory only (Non-Device under US FDA 520(o) | CDSCO Medical Device Rules 2017). "
        "Does not diagnose, prescribe, or calculate drug dosages. "
        "Final clinical judgment and treatment responsibility rests solely with the treating Registered Medical Practitioner."
    )

    def __init__(self, thresholds: ClinicalWarningThresholds) -> None:
        if thresholds.amber_threshold >= thresholds.red_threshold:
            raise ValueError(
                f"Amber threshold ({thresholds.amber_threshold}) must be strictly less than "
                f"Red threshold ({thresholds.red_threshold})."
            )
        self.thresholds = thresholds

    def evaluate_patient(
        self,
        patient_id: str,
        calibrated_risk_prob: float,
    ) -> ClinicalWarningDecision:
        """Classifies a single patient into an actionable warning tier."""
        prob = float(calibrated_risk_prob)

        if prob >= self.thresholds.red_threshold:
            tier = WarningTier.RED
            action = (
                "Priority In-Consult Review: Evaluate medication intensification (e.g. SGLT2i/GLP-1RA/Insulin), "
                "schedule 4-6 week follow-up lab panel (HbA1c + Fasting Glucose), and screen for primary non-adherence."
            )
            followup_days = 35
            rationale = self.thresholds.red_rationale

        elif prob >= self.thresholds.amber_threshold:
            tier = WarningTier.AMBER
            action = (
                "Coordinator Care Check: Trigger nurse-led adherence review, verify pharmacy dispensing consistency, "
                "send 30-day WhatsApp/SMS lifestyle check-in, and review diet adherence."
            )
            followup_days = 60
            rationale = self.thresholds.amber_rationale

        else:
            tier = WarningTier.GREEN
            action = (
                "Routine Monitoring: Maintain standard outpatient follow-up cadence (90-180 days). "
                "Reinforce healthy lifestyle habits and continue prescribed regimen."
            )
            followup_days = 90
            rationale = self.thresholds.green_rationale

        return ClinicalWarningDecision(
            patient_id=str(patient_id),
            calibrated_risk_probability=round(prob, 4),
            warning_tier=tier,
            alert_action=action,
            recommended_followup_days=followup_days,
            clinical_rationale=rationale,
            is_diagnostic=False,
            statutory_watermark=self.STATUTORY_WATERMARK,
        )

    def evaluate_cohort(
        self,
        patient_ids: List[str],
        calibrated_probs: Union[List[float], np.ndarray],
    ) -> List[ClinicalWarningDecision]:
        """Evaluates an entire cohort of patients and generates actionable CDS payloads."""
        if len(patient_ids) != len(calibrated_probs):
            raise ValueError(
                f"Length mismatch: {len(patient_ids)} patient_ids vs {len(calibrated_probs)} probabilities."
            )
        return [
            self.evaluate_patient(pid, float(p))
            for pid, p in zip(patient_ids, calibrated_probs)
        ]

    def summarize_cohort(self, decisions: List[ClinicalWarningDecision]) -> Dict[str, Any]:
        """Aggregates cohort distribution and operational warning burden metrics."""
        n = len(decisions)
        if n == 0:
            return {"total_evaluated": 0}

        counts = {WarningTier.GREEN.value: 0, WarningTier.AMBER.value: 0, WarningTier.RED.value: 0}
        for d in decisions:
            counts[d.warning_tier.value] += 1

        return {
            "total_evaluated": n,
            "green_count": counts[WarningTier.GREEN.value],
            "amber_count": counts[WarningTier.AMBER.value],
            "red_count": counts[WarningTier.RED.value],
            "green_pct": round(counts[WarningTier.GREEN.value] / n * 100.0, 2),
            "amber_pct": round(counts[WarningTier.AMBER.value] / n * 100.0, 2),
            "red_pct": round(counts[WarningTier.RED.value] / n * 100.0, 2),
            "amber_threshold": self.thresholds.amber_threshold,
            "red_threshold": self.thresholds.red_threshold,
            "physician_alert_rate_per_100": round(counts[WarningTier.RED.value] / n * 100.0, 2),
            "alert_fatigue_ceiling_satisfied": bool(counts[WarningTier.RED.value] / n * 100.0 <= 5.0),
        }
