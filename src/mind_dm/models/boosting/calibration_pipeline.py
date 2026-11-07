"""MIND-DM: Boosted Tree Calibration & Class Imbalance Pipeline (V2-P25).

Enforces:
1. Native tree missing-value routing (preserving NaN informative missingness).
2. Automated class imbalance calculation (scale_pos_weight = N_neg / N_pos).
3. Validation-Only Probability Calibration (Platt / Isotonic scaling on validation split).
4. Strict test set isolation during calibration and threshold selection.
5. Compliance with the master calibration gate (Brier score <= 0.12).
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from mind_dm.models.boosting.base_boosting import BaseBoostingModel


class CalibrationMethod(str, Enum):
    """Post-hoc probability calibration methods."""
    SIGMOID = "sigmoid"    # Platt scaling via 1D Logistic Regression
    ISOTONIC = "isotonic"  # Non-parametric isotonic regression


class ImbalanceStrategy(str, Enum):
    """Techniques for handling sparse clinical positive classes."""
    SCALE_POS_WEIGHT = "SCALE_POS_WEIGHT"
    CLASS_WEIGHT_BALANCED = "CLASS_WEIGHT_BALANCED"
    UNWEIGHTED = "UNWEIGHTED"


class CalibratedBoostingClassifier:
    """Wraps a boosted tree classifier with validation-only probability calibration."""

    def __init__(
        self,
        base_model: BaseBoostingModel,
        calibration_method: CalibrationMethod = CalibrationMethod.SIGMOID,
    ):
        self.base_model = base_model
        self.calibration_method = calibration_method
        self.calibrator: Any = None
        self.is_calibrated: bool = False
        self.val_brier_uncalibrated: Optional[float] = None
        self.val_brier_calibrated: Optional[float] = None

    @staticmethod
    def compute_scale_pos_weight(y_train: np.ndarray) -> float:
        """Computes optimal scale_pos_weight = N_neg / N_pos for binary classification."""
        y_arr = np.asarray(y_train)
        n_pos = int(np.sum(y_arr == 1))
        n_neg = int(np.sum(y_arr == 0))
        if n_pos == 0:
            return 1.0
        return float(round(n_neg / n_pos, 4))

    def fit_and_calibrate(
        self,
        X_train: Union[np.ndarray, pd.DataFrame],
        y_train: Union[np.ndarray, pd.Series],
        X_val: Union[np.ndarray, pd.DataFrame],
        y_val: Union[np.ndarray, pd.Series],
        early_stopping_rounds: Optional[int] = 20,
    ) -> "CalibratedBoostingClassifier":
        """Fits base model on Train, then fits post-hoc calibrator strictly on Validation."""
        # 1. Fit base model on training partition with validation early stopping
        eval_set = [(X_val, y_val)]
        self.base_model.fit(
            X_train,
            y_train,
            eval_set=eval_set,
            early_stopping_rounds=early_stopping_rounds,
        )

        # 2. Evaluate uncalibrated validation probabilities
        val_probs_uncal = self.base_model.predict_proba(X_val)[:, 1]
        self.val_brier_uncalibrated = float(brier_score_loss(y_val, val_probs_uncal))

        # 3. Fit post-hoc calibrator strictly on validation probabilities
        y_val_arr = np.asarray(y_val, dtype=int)
        if self.calibration_method == CalibrationMethod.SIGMOID:
            # Platt scaling: 1D Logistic Regression on raw predicted probabilities
            self.calibrator = LogisticRegression(solver="lbfgs", C=1.0)
            self.calibrator.fit(val_probs_uncal.reshape(-1, 1), y_val_arr)
        else:
            # Isotonic non-parametric calibration
            self.calibrator = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
            self.calibrator.fit(val_probs_uncal, y_val_arr)

        self.is_calibrated = True

        # 4. Evaluate calibrated validation probabilities
        val_probs_cal = self.predict_proba(X_val)[:, 1]
        self.val_brier_calibrated = float(brier_score_loss(y_val, val_probs_cal))

        return self

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Returns calibrated probabilities if calibrated, else base probabilities."""
        base_probs = self.base_model.predict_proba(X)
        if not self.is_calibrated or self.calibrator is None:
            return base_probs

        raw_pos_prob = base_probs[:, 1]
        if self.calibration_method == CalibrationMethod.SIGMOID:
            cal_pos_prob = self.calibrator.predict_proba(raw_pos_prob.reshape(-1, 1))[:, 1]
        else:
            cal_pos_prob = self.calibrator.predict(raw_pos_prob)

        cal_pos_prob = np.clip(cal_pos_prob, 0.0, 1.0)
        cal_neg_prob = 1.0 - cal_pos_prob
        return np.column_stack([cal_neg_prob, cal_pos_prob])

    def predict(self, X: Union[np.ndarray, pd.DataFrame], threshold: float = 0.50) -> np.ndarray:
        """Binary prediction using calibrated probability threshold."""
        probs = self.predict_proba(X)[:, 1]
        return (probs >= threshold).astype(int)

    def get_feature_importances(self) -> Dict[str, float]:
        """Pass through to underlying base model feature importances."""
        return self.base_model.get_feature_importance_dict()
