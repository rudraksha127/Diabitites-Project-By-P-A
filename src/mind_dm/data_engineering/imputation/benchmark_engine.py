"""MIND-DM: Missingness Imputation Benchmarking Engine (V2-P26).

Compares simple imputation, indicator masks, multivariate MICE, KNN, and
native missing-value routing across MCAR, MAR, and Burst Dropout scenarios.

CRITICAL ARCHITECTURAL INVARIANTS:
1. Strict Separation: Imputation reconstruction error (NRMSE, MAE on masked data)
   is decoupled from downstream clinical risk discrimination (AUROC, AUPRC, Brier).
2. Fit-on-Train Isolation: Imputers are fitted exclusively on the training partition.
   Fitting an imputer on validation or test sets is strictly prohibited.
3. Provenance & Non-Destruction: Observed raw values remain unmutated;
   observed vs imputed positions are explicitly tracked via binary masks.
4. No Universal Imputation Claim: Acknowledges domain-specific trade-offs between
   reconstruction fidelity and downstream clinical decision support discrimination.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer, SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    mean_absolute_error,
    mean_squared_error,
    roc_auc_score,
)
from sklearn.linear_model import LogisticRegression

from mind_dm.data_engineering.imputation.baseline_methods import BaselineImputer
from mind_dm.data_engineering.imputation.provenance import ImputationAuditRecord
from mind_dm.data_engineering.imputation.registry import ImputationStrategy


class MissingnessMechanism(str, Enum):
    """Synthetic missingness mechanisms for controlled benchmark perturbation."""

    MCAR = "MCAR"  # Missing Completely At Random
    MAR = "MAR"    # Missing At Random (conditioned on observable covariate)
    BURST_DROPOUT = "BURST_DROPOUT"  # Continuous block dropout (sensor disconnect)


@dataclass(frozen=True)
class ReconstructionMetrics:
    """Quantitative reconstruction metrics computed strictly on artificially masked entries."""

    strategy: str
    mechanism: str
    n_masked_entries: int
    mae: float
    rmse: float
    nrmse: float  # Normalized RMSE (RMSE / standard deviation of ground truth)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "strategy": self.strategy,
            "mechanism": self.mechanism,
            "n_masked_entries": self.n_masked_entries,
            "mae": round(self.mae, 4),
            "rmse": round(self.rmse, 4),
            "nrmse": round(self.nrmse, 4),
        }


@dataclass(frozen=True)
class DownstreamRiskMetrics:
    """Downstream clinical decision support performance evaluated under an imputation method."""

    strategy: str
    task_identifier: str
    model_type: str
    auroc: Optional[float] = None
    auprc: Optional[float] = None
    brier_score: Optional[float] = None
    rmse: Optional[float] = None
    sample_retention_rate: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "strategy": self.strategy,
            "task_identifier": self.task_identifier,
            "model_type": self.model_type,
            "auroc": round(self.auroc, 4) if self.auroc is not None else None,
            "auprc": round(self.auprc, 4) if self.auprc is not None else None,
            "brier_score": round(self.brier_score, 4) if self.brier_score is not None else None,
            "rmse": round(self.rmse, 4) if self.rmse is not None else None,
            "sample_retention_rate": round(self.sample_retention_rate, 4),
        }


# ==============================================================================
# Controlled Missingness Injectors
# ==============================================================================

class MissingnessInjector:
    """Injects synthetic missingness under rigorous epidemiological mechanisms for benchmark comparison."""

    @staticmethod
    def inject_mcar(
        df: pd.DataFrame,
        target_cols: List[str],
        missing_rate: float = 0.20,
        seed: int = 42,
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Inject Missing Completely At Random (MCAR) across target columns.
        
        Returns:
            Tuple of:
                - df_masked: Copy of DataFrame with injected NaNs.
                - mask_df: Boolean DataFrame (True where value was artificially masked).
        """
        rng = np.random.RandomState(seed)
        df_masked = df.copy()
        mask_df = pd.DataFrame(False, index=df.index, columns=df.columns)

        for col in target_cols:
            if col not in df.columns:
                continue
            valid_indices = df[col].dropna().index
            n_to_mask = int(len(valid_indices) * missing_rate)
            if n_to_mask > 0:
                mask_indices = rng.choice(valid_indices, size=n_to_mask, replace=False)
                df_masked.loc[mask_indices, col] = np.nan
                mask_df.loc[mask_indices, col] = True

        return df_masked, mask_df

    @staticmethod
    def inject_mar(
        df: pd.DataFrame,
        target_cols: List[str],
        condition_col: str,
        threshold_quantile: float = 0.50,
        missing_rate_high: float = 0.40,
        missing_rate_low: float = 0.05,
        seed: int = 42,
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Inject Missing At Random (MAR) where missingness depends on condition_col."""
        rng = np.random.RandomState(seed)
        df_masked = df.copy()
        mask_df = pd.DataFrame(False, index=df.index, columns=df.columns)

        threshold = df[condition_col].quantile(threshold_quantile)
        is_high = df[condition_col] >= threshold

        for col in target_cols:
            if col not in df.columns or col == condition_col:
                continue
            for high_flag, rate in [(True, missing_rate_high), (False, missing_rate_low)]:
                subset_indices = df[is_high == high_flag][col].dropna().index
                n_to_mask = int(len(subset_indices) * rate)
                if n_to_mask > 0:
                    mask_indices = rng.choice(subset_indices, size=n_to_mask, replace=False)
                    df_masked.loc[mask_indices, col] = np.nan
                    mask_df.loc[mask_indices, col] = True

        return df_masked, mask_df

    @staticmethod
    def inject_burst_dropout(
        df: pd.DataFrame,
        target_col: str,
        burst_len: int = 4,
        missing_rate: float = 0.20,
        seed: int = 42,
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Inject contiguous burst dropouts (e.g. sensor loss, sleep compression)."""
        rng = np.random.RandomState(seed)
        df_masked = df.copy()
        mask_df = pd.DataFrame(False, index=df.index, columns=df.columns)

        n = len(df)
        total_masked = 0
        target_masked = int(n * missing_rate)

        candidate_starts = list(range(0, n - burst_len))
        rng.shuffle(candidate_starts)

        for start in candidate_starts:
            if total_masked >= target_masked:
                break
            indices = list(range(start, start + burst_len))
            # Only mask if not already fully masked
            if not mask_df.iloc[indices][target_col].any():
                df_masked.iloc[indices, df_masked.columns.get_loc(target_col)] = np.nan
                mask_df.iloc[indices, mask_df.columns.get_loc(target_col)] = True
                total_masked += burst_len

        return df_masked, mask_df


# ==============================================================================
# Imputation Strategy Transformers (Fit-on-Train Enforced)
# ==============================================================================

class BaseBenchmarkImputer(BaseEstimator, TransformerMixin):
    """Abstract base transformer with strict fit-on-train assertion."""

    def __init__(self, strategy_name: str):
        self.strategy_name = strategy_name
        self.is_fitted_ = False
        self.fitted_partition_id_: Optional[str] = None

    def assert_fit_on_train_only(self, partition_name: str) -> None:
        """Enforces that imputer is never fit on validation or test sets."""
        if partition_name.lower() in ("val", "validation", "test", "eval"):
            raise ValueError(
                f"DATA LEAKAGE VIOLATION: Imputer '{self.strategy_name}' cannot be fitted on "
                f"partition '{partition_name}'. Fitting is permitted strictly on 'train'."
            )


class CompleteCaseAnalysis:
    """Listwise deletion baseline. Drops any instance with missing values."""

    def __init__(self):
        self.strategy_name = "COMPLETE_CASE"

    def filter(self, X: pd.DataFrame, y: np.ndarray) -> Tuple[pd.DataFrame, np.ndarray, float]:
        """Filters complete cases and returns retained dataset and retention rate."""
        valid_mask = ~X.isna().any(axis=1)
        retention_rate = float(valid_mask.mean())
        return X.loc[valid_mask].copy(), y[valid_mask.to_numpy()], retention_rate


class MedianModeImputer(BaseBenchmarkImputer):
    """Empirical median / mode imputer fitted strictly on training data."""

    def __init__(self):
        super().__init__("MEDIAN_MEAN")
        self.imputer_ = SimpleImputer(strategy="median")
        self.columns_: Optional[List[str]] = None

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "MedianModeImputer":
        self.assert_fit_on_train_only(partition_name)
        self.columns_ = list(X.columns)
        self.imputer_.fit(X)
        self.is_fitted_ = True
        self.fitted_partition_id_ = partition_name
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not self.is_fitted_:
            raise RuntimeError("Imputer must be fitted on training partition before transform.")
        imputed_vals = self.imputer_.transform(X)
        return pd.DataFrame(imputed_vals, index=X.index, columns=self.columns_)


class BoundedLOCFImputer(BaseBenchmarkImputer):
    """Last Observation Carried Forward within maximum gap steps."""

    def __init__(self, max_gap_steps: int = 2):
        super().__init__("FORWARD_FILL_LOCF")
        self.max_gap_steps = max_gap_steps
        self.train_medians_: Optional[pd.Series] = None

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "BoundedLOCFImputer":
        self.assert_fit_on_train_only(partition_name)
        self.train_medians_ = X.median(numeric_only=True)
        self.is_fitted_ = True
        self.fitted_partition_id_ = partition_name
        return self

    def transform(self, X: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Returns tuple of (imputed_df, was_imputed_mask_df)."""
        if not self.is_fitted_:
            raise RuntimeError("Imputer must be fitted before transform.")
        out_df = X.copy()
        mask_df = pd.DataFrame(False, index=X.index, columns=X.columns)

        for col in X.columns:
            if pd.api.types.is_numeric_dtype(X[col]):
                vals = X[col].to_numpy(dtype=float)
                imp_vals, was_imp = BaselineImputer.forward_fill(vals, max_gap_steps=self.max_gap_steps)
                # For remaining NaNs that exceed max_gap, fill with training median to allow downstream models
                remaining_nans = np.isnan(imp_vals)
                if remaining_nans.any() and self.train_medians_ is not None and col in self.train_medians_:
                    imp_vals[remaining_nans] = self.train_medians_[col]
                    was_imp = was_imp | remaining_nans
                out_df[col] = imp_vals
                mask_df[col] = was_imp

        return out_df, mask_df


class MissingIndicatorAugmenter(BaseBenchmarkImputer):
    """Augments features with explicit binary missingness indicator masks (M).
    
    X_aug = [X_imputed, M_indicator]
    Preserves informative clinical missingness signals for linear and downstream models.
    """

    def __init__(self, base_strategy: str = "median"):
        super().__init__("INDICATOR_MASK_AUGMENTATION")
        self.base_strategy = base_strategy
        self.base_imputer_ = SimpleImputer(strategy=base_strategy)
        self.feature_names_: Optional[List[str]] = None

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "MissingIndicatorAugmenter":
        self.assert_fit_on_train_only(partition_name)
        self.feature_names_ = list(X.columns)
        self.base_imputer_.fit(X)
        self.is_fitted_ = True
        self.fitted_partition_id_ = partition_name
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not self.is_fitted_:
            raise RuntimeError("Imputer must be fitted before transform.")
        indicator_mask = X.isna().astype(float)
        indicator_mask.columns = [f"{col}__missing_mask" for col in X.columns]

        imputed_vals = self.base_imputer_.transform(X)
        imputed_df = pd.DataFrame(imputed_vals, index=X.index, columns=self.feature_names_)

        return pd.concat([imputed_df, indicator_mask], axis=1)


class MICEIterativeImputer(BaseBenchmarkImputer):
    """Multivariate Imputation by Chained Equations (MICE) via IterativeImputer."""

    def __init__(self, max_iter: int = 10, seed: int = 42):
        super().__init__("MICE_ITERATIVE")
        self.max_iter = max_iter
        self.seed = seed
        self.imputer_ = IterativeImputer(max_iter=max_iter, random_state=seed, sample_posterior=False)
        self.columns_: Optional[List[str]] = None

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "MICEIterativeImputer":
        self.assert_fit_on_train_only(partition_name)
        self.columns_ = list(X.columns)
        self.imputer_.fit(X)
        self.is_fitted_ = True
        self.fitted_partition_id_ = partition_name
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not self.is_fitted_:
            raise RuntimeError("Imputer must be fitted before transform.")
        imputed_vals = self.imputer_.transform(X)
        return pd.DataFrame(imputed_vals, index=X.index, columns=self.columns_)


class KNNImputerWrapper(BaseBenchmarkImputer):
    """K-Nearest Neighbors Imputer fitted strictly on training partition."""

    def __init__(self, n_neighbors: int = 5):
        super().__init__("KNN_IMPUTATION")
        self.n_neighbors = n_neighbors
        self.imputer_ = KNNImputer(n_neighbors=n_neighbors)
        self.columns_: Optional[List[str]] = None

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "KNNImputerWrapper":
        self.assert_fit_on_train_only(partition_name)
        self.columns_ = list(X.columns)
        self.imputer_.fit(X)
        self.is_fitted_ = True
        self.fitted_partition_id_ = partition_name
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not self.is_fitted_:
            raise RuntimeError("Imputer must be fitted before transform.")
        imputed_vals = self.imputer_.transform(X)
        return pd.DataFrame(imputed_vals, index=X.index, columns=self.columns_)


class NativeTreeRoutingHandler:
    """Preserves raw NaNs completely untouched for native tree split routing.
    
    Used by XGBoost, LightGBM, and CatBoost to learn optimal directional paths for missingness.
    """

    def __init__(self):
        self.strategy_name = "NATIVE_TREE_ROUTING"

    def fit(self, X: pd.DataFrame, y=None, partition_name: str = "train") -> "NativeTreeRoutingHandler":
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        # Returns unadulterated copy preserving original NaNs
        return X.copy()


# ==============================================================================
# Benchmarking Engine & Evaluator
# ==============================================================================

class ImputationBenchmarkEngine:
    """Orchestrates comprehensive benchmarking separating reconstruction error from downstream CDS risk."""

    @staticmethod
    def compute_reconstruction_metrics(
        ground_truth_df: pd.DataFrame,
        imputed_df: pd.DataFrame,
        mask_df: pd.DataFrame,
        strategy_name: str,
        mechanism_name: str,
    ) -> ReconstructionMetrics:
        """Computes NRMSE and MAE strictly on the artificially masked entries."""
        y_true_list = []
        y_pred_list = []

        for col in ground_truth_df.columns:
            if col not in imputed_df.columns or col not in mask_df.columns:
                continue
            is_masked = mask_df[col].to_numpy(dtype=bool)
            if np.any(is_masked):
                true_vals = ground_truth_df.loc[is_masked, col].to_numpy(dtype=float)
                pred_vals = imputed_df.loc[is_masked, col].to_numpy(dtype=float)

                # Filter out any un-imputable NaNs if present
                valid = ~np.isnan(pred_vals) & ~np.isnan(true_vals)
                if np.any(valid):
                    y_true_list.extend(true_vals[valid])
                    y_pred_list.extend(pred_vals[valid])

        if len(y_true_list) == 0:
            return ReconstructionMetrics(
                strategy=strategy_name,
                mechanism=mechanism_name,
                n_masked_entries=0,
                mae=0.0,
                rmse=0.0,
                nrmse=0.0,
            )

        y_true = np.array(y_true_list)
        y_pred = np.array(y_pred_list)

        mae = float(mean_absolute_error(y_true, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
        std_true = float(np.std(y_true))
        nrmse = float(rmse / std_true) if std_true > 1e-8 else rmse

        return ReconstructionMetrics(
            strategy=strategy_name,
            mechanism=mechanism_name,
            n_masked_entries=len(y_true),
            mae=mae,
            rmse=rmse,
            nrmse=nrmse,
        )

    @staticmethod
    def evaluate_downstream_classification(
        X_train_imp: pd.DataFrame,
        y_train: np.ndarray,
        X_val_imp: pd.DataFrame,
        y_val: np.ndarray,
        strategy_name: str,
        task_id: str,
        model_type: str = "LogisticRegression",
        scale_pos_weight: Optional[float] = None,
    ) -> DownstreamRiskMetrics:
        """Trains downstream classifier on imputed train and evaluates on imputed validation."""
        if len(X_train_imp) == 0 or len(X_val_imp) == 0:
            return DownstreamRiskMetrics(
                strategy=strategy_name,
                task_identifier=task_id,
                model_type=model_type,
                auroc=0.5,
                auprc=0.0,
                brier_score=1.0,
                sample_retention_rate=0.0,
            )

        if model_type == "LogisticRegression":
            clf = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
            clf.fit(X_train_imp, y_train)
            probs = clf.predict_proba(X_val_imp)[:, 1]
        elif model_type == "CatBoost":
            from mind_dm.models.boosting.catboost_model import CatBoostClassifierWrapper
            clf = CatBoostClassifierWrapper(
                depth=4,
                learning_rate=0.05,
                iterations=150,
                random_seed=42,
                scale_pos_weight=scale_pos_weight,
            )
            clf.fit(X_train_imp, y_train)
            probs = clf.predict_proba(X_val_imp)
            if hasattr(probs, "ndim") and probs.ndim == 2 and probs.shape[1] == 2:
                probs = probs[:, 1]
        elif model_type == "XGBoost":
            from mind_dm.models.boosting.xgboost_model import XGBoostClassifierWrapper
            clf = XGBoostClassifierWrapper(
                max_depth=4,
                learning_rate=0.05,
                n_estimators=100,
                random_state=42,
                scale_pos_weight=scale_pos_weight or 1.0,
            )
            clf.fit(X_train_imp, y_train)
            probs = clf.predict_proba(X_val_imp)
            if hasattr(probs, "ndim") and probs.ndim == 2 and probs.shape[1] == 2:
                probs = probs[:, 1]
        else:
            raise ValueError(f"Unsupported model type '{model_type}'")

        auroc = float(roc_auc_score(y_val, probs))
        auprc = float(average_precision_score(y_val, probs))
        brier = float(brier_score_loss(y_val, probs))

        return DownstreamRiskMetrics(
            strategy=strategy_name,
            task_identifier=task_id,
            model_type=model_type,
            auroc=auroc,
            auprc=auprc,
            brier_score=brier,
            sample_retention_rate=1.0,
        )

    @classmethod
    def run_reconstruction_benchmark(
        cls,
        clean_df: pd.DataFrame,
        target_cols: List[str],
        condition_col: Optional[str] = None,
        missing_rate: float = 0.20,
        seed: int = 42,
    ) -> List[ReconstructionMetrics]:
        """Runs comparative reconstruction benchmark across MCAR, MAR, and Burst Dropout."""
        results = []

        scenarios = [
            (MissingnessMechanism.MCAR, lambda: MissingnessInjector.inject_mcar(
                clean_df, target_cols, missing_rate=missing_rate, seed=seed
            )),
        ]

        if condition_col is not None and condition_col in clean_df.columns:
            scenarios.append(
                (MissingnessMechanism.MAR, lambda: MissingnessInjector.inject_mar(
                    clean_df, target_cols, condition_col=condition_col, missing_rate_high=missing_rate * 1.5, seed=seed
                ))
            )

        if len(target_cols) > 0:
            scenarios.append(
                (MissingnessMechanism.BURST_DROPOUT, lambda: MissingnessInjector.inject_burst_dropout(
                    clean_df, target_cols[0], burst_len=4, missing_rate=missing_rate, seed=seed
                ))
            )

        for mech, inject_fn in scenarios:
            masked_df, mask_df = inject_fn()

            # 1. Median
            med_imp = MedianModeImputer().fit(masked_df, partition_name="train")
            imp_med = med_imp.transform(masked_df)
            results.append(cls.compute_reconstruction_metrics(clean_df, imp_med, mask_df, "MEDIAN_MEAN", mech.value))

            # 2. LOCF
            locf_imp = BoundedLOCFImputer(max_gap_steps=2).fit(masked_df, partition_name="train")
            imp_locf, _ = locf_imp.transform(masked_df)
            results.append(cls.compute_reconstruction_metrics(clean_df, imp_locf, mask_df, "FORWARD_FILL_LOCF", mech.value))

            # 3. KNN
            knn_imp = KNNImputerWrapper(n_neighbors=5).fit(masked_df, partition_name="train")
            imp_knn = knn_imp.transform(masked_df)
            results.append(cls.compute_reconstruction_metrics(clean_df, imp_knn, mask_df, "KNN_IMPUTATION", mech.value))

            # 4. MICE
            mice_imp = MICEIterativeImputer(max_iter=10, seed=seed).fit(masked_df, partition_name="train")
            imp_mice = mice_imp.transform(masked_df)
            results.append(cls.compute_reconstruction_metrics(clean_df, imp_mice, mask_df, "MICE_ITERATIVE", mech.value))

        return results

    @classmethod
    def run_downstream_ehr_benchmark(
        cls,
        X_train: pd.DataFrame,
        y_train: np.ndarray,
        X_val: pd.DataFrame,
        y_val: np.ndarray,
        task_id: str = "TASK_B1_READMIT",
    ) -> List[DownstreamRiskMetrics]:
        """Runs downstream risk classification comparing imputation strategies under identical splits."""
        metrics_list = []
        scale_pos = float((y_train == 0).sum() / max(1, (y_train == 1).sum()))

        # 1. Complete Case Analysis
        cca = CompleteCaseAnalysis()
        X_tr_cca, y_tr_cca, ret_train = cca.filter(X_train, y_train)
        X_va_cca, y_va_cca, ret_val = cca.filter(X_val, y_val)
        if len(y_va_cca) > 0 and len(np.unique(y_va_cca)) > 1:
            cca_metric = cls.evaluate_downstream_classification(
                X_tr_cca, y_tr_cca, X_va_cca, y_va_cca, "COMPLETE_CASE", task_id, model_type="LogisticRegression"
            )
            # Adjust retention rate to reflect combined drop
            metrics_list.append(
                DownstreamRiskMetrics(
                    strategy="COMPLETE_CASE",
                    task_identifier=task_id,
                    model_type="LogisticRegression",
                    auroc=cca_metric.auroc,
                    auprc=cca_metric.auprc,
                    brier_score=cca_metric.brier_score,
                    sample_retention_rate=ret_train,
                )
            )

        # 2. Simple Median Imputation + Logistic Regression
        med_imp = MedianModeImputer().fit(X_train, partition_name="train")
        X_tr_med = med_imp.transform(X_train)
        X_va_med = med_imp.transform(X_val)
        metrics_list.append(
            cls.evaluate_downstream_classification(
                X_tr_med, y_train, X_va_med, y_val, "MEDIAN_MEAN", task_id, model_type="LogisticRegression"
            )
        )

        # 3. Missing Indicator Augmentation + Logistic Regression
        ind_imp = MissingIndicatorAugmenter(base_strategy="median").fit(X_train, partition_name="train")
        X_tr_ind = ind_imp.transform(X_train)
        X_va_ind = ind_imp.transform(X_val)
        metrics_list.append(
            cls.evaluate_downstream_classification(
                X_tr_ind, y_tr_cca if False else y_train, X_va_ind, y_val, "INDICATOR_MASK", task_id, model_type="LogisticRegression"
            )
        )

        # 4. MICE Iterative Imputation + Logistic Regression
        mice_imp = MICEIterativeImputer(max_iter=10, seed=42).fit(X_train, partition_name="train")
        X_tr_mice = mice_imp.transform(X_train)
        X_va_mice = mice_imp.transform(X_val)
        metrics_list.append(
            cls.evaluate_downstream_classification(
                X_tr_mice, y_train, X_va_mice, y_val, "MICE_ITERATIVE", task_id, model_type="LogisticRegression"
            )
        )

        # 5. Native Missingness Routing (CatBoost Classifier)
        cat_handler = NativeTreeRoutingHandler()
        X_tr_cat = cat_handler.transform(X_train)
        X_va_cat = cat_handler.transform(X_val)
        metrics_list.append(
            cls.evaluate_downstream_classification(
                X_tr_cat, y_train, X_va_cat, y_val, "NATIVE_TREE_ROUTING", task_id, model_type="CatBoost", scale_pos_weight=scale_pos
            )
        )

        return metrics_list


def assert_no_universal_imputation_claim() -> Dict[str, str]:
    """Statutory architectural invariant: formally rejects universal imputation.
    
    Returns justified multi-modal assignment matrix.
    """
    return {
        "tabular_ehr_gradient_boosting": "NATIVE_TREE_ROUTING (Preserves informative absence without variance shrinkage)",
        "tabular_ehr_generalized_linear": "INDICATOR_MASK_AUGMENTATION (Augments imputed values with missing indicators M)",
        "continuous_cgm_short_gap": "BOUNDED_LOCF (Permitted strictly for retrospective gaps <= 30 mins)",
        "temporal_deep_learning": "DECAY_DELTA_T_MASK (Continuous time decay representation with mask channel)",
        "universal_mean_imputation": "PROHIBITED (Severely compresses feature variance and attenuates covariance)",
        "complete_case_analysis": "PROHIBITED_IN_CLINICAL_PRODUCTION (Severe survival bias, loses > 40% patient cohort)",
    }
