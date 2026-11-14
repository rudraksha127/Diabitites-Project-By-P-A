# Objective 04: Risk Prediction

## Research Question
**Can sustained glucose instability and adverse clinical trends help estimate near-term risk?**

## Overview
This objective develops and evaluates predictive models for short-term diabetes risk escalation, encompassing baseline statistical models, machine learning, deep learning, and temporal fusion approaches.

## Problem Statement
Current risk scores (e.g., ADA risk categories) are static and based on sparse measurements. MIND-DM builds dynamic, personalized risk estimates that incorporate longitudinal glucose patterns, medication context, data quality, and individual trajectory.

## Inputs
| Source | Features |
|--------|----------|
| Objective 01 | Active medications, adherence, recent changes, drug classes |
| Objective 02 | Data quality metrics, signal quality, missingness patterns, imputation uncertainty |
| Objective 03 | Response assessments, adherence-response, temporal patterns |
| Patient Static | Demographics, comorbidities, diabetes duration, baseline HbA1c |
| Lab History | Latest HbA1c, lipids, renal function, hepatic function |
| Outcomes (Labels) | ER visits, hospitalizations, severe hypo/hyperglycemia, medication escalation |

## Prediction Targets
| Target | Horizon | Definition |
|--------|---------|------------|
| Severe Hypoglycemia | 7/30 days | Glucose < 54 mg/dL or requiring assistance |
| Severe Hyperglycemia | 7/30 days | Glucose > 250 mg/dL sustained or DKA/HHS |
| Sustained Instability | 14/30 days | CV > 36% or TIR < 50% for >7 consecutive days |
| Medication Escalation | 30/90 days | New drug class, dose increase, insulin initiation |
| Acute Care Utilization | 30 days | ER visit or hospitalization for diabetes |

## Modeling Approaches

### 1. Baselines (`baselines/`)
- **Logistic Regression**: Static features + summary statistics
- **Cox Proportional Hazards**: Time-to-event with time-varying covariates
- **Landmarking**: Re-fit at regular intervals (e.g., monthly)
- **Clinical Scores**: ADA risk categories, DCSI, Charlson Comorbidity Index

### 2. Machine Learning (`machine_learning/`)
- **XGBoost / LightGBM / CatBoost**: Gradient boosting with native missing handling
- **Feature Engineering**: Rolling windows, trend features, interaction terms
- **Calibration**: Isotonic regression, Platt scaling
- **Interpretability**: TreeSHAP for global and local explanations

### 3. Deep Learning (`deep_learning/`)
- **LSTM/GRU**: Sequential modeling of irregular time series
- **Attention Mechanisms**: Focus on clinically relevant time windows
- **Irregular Time Handling**: Time-aware gates, continuous-time models
- **Multi-task Learning**: Joint prediction of multiple risk targets

### 4. Temporal Fusion (`temporal_fusion/`)
- **Temporal Fusion Transformer (TFT)**: Static covariates, known future inputs, observed history
- **Multi-modal Fusion**: Glucose sequences + medication events + static features
- **Variable Selection**: Automatic feature importance per time step
- **Interpretability**: Attention weights, variable selection weights

## Training Pipeline (`training/`, `optimization/`)
- **Temporal Splits**: Train/val/test by time (no future leakage)
- **Patient-Level Splits**: No patient in multiple splits
- **Cross-Validation**: Nested CV with temporal inner loops
- **Hyperparameter Optimization**: Optuna with pruning
- **Class Imbalance**: Focal loss, weighted sampling, threshold optimization

## Calibration (`calibration/`)
- **Temperature Scaling**: Single parameter post-hoc (neural nets)
- **Isotonic Regression**: Non-parametric (tree models)
- **Conformal Prediction**: Distribution-free prediction sets with coverage guarantees
- **Data Sufficiency**: Abstain when effective sample size < threshold

## Explainability (`explainability/`)
- **Global**: Feature importance, SHAP summary plots
- **Local**: Per-prediction SHAP waterfall, temporal attention heatmaps
- **Counterfactual**: "What if medication adherence improved?"
- **Non-causal Linting**: Detect leakage, spurious correlations

## Evaluation (`evaluation/`)
| Metric Category | Metrics |
|-----------------|---------|
| Discrimination | AUROC, AUPRC, Sensitivity@FixedSpecificity |
| Calibration | ECE, MCE, Reliability diagrams, Calibration curves |
| Clinical Utility | Decision curves, Net benefit, NRI/IDI |
| Stability | Temporal stability, Population drift |
| Fairness | Subgroup performance (age, sex, comorbidities) |

## Outputs
| Artifact | Description |
|----------|-------------|
| `ModelArtifact` | Serialized model + preprocessing pipeline + metadata |
| `RiskScore` | Per-patient, per-horizon risk with confidence interval |
| `PredictionSet` | Conformal prediction set (if calibrated) |
| `ExplanationReport` | SHAP values, attention weights, key drivers |
| `ModelCard` | Performance, limitations, intended use, fairness |

## Risk Score Schema
```python
class RiskScore:
    patient_id: str
    prediction_time: datetime
    horizon_days: int  # 7, 14, 30
    targets: Dict[str, TargetRisk]  # key = target_name
    
class TargetRisk:
    risk_score: float  # 0-1 probability
    confidence_interval: Tuple[float, float]
    prediction_set: Optional[Tuple[float, float]]  # Conformal
    data_sufficiency: DataSufficiency
    key_drivers: List[Driver]  # Top features with direction
    abstained: bool  # True if insufficient data
    
class Driver:
    feature: str
    contribution: float  # SHAP value
    direction: str  # INCREASES_RISK | DECREASES_RISK
```

## Shared Modules Used
- `mind_dm.models` - Shared architectures (LSTM, GRU, TFT, boosting, baselines)
- `mind_dm.training` - Trainers, early stopping, checkpointing
- `mind_dm.optimization` - Optuna integration, search spaces
- `mind_dm.evaluation` - Metrics, calibration, conformal prediction
- `mind_dm.explainability` - SHAP, attribution, linting
- `mind_dm.feature_engineering` - Feature pipelines
- `mind_dm.data_engineering` - Data quality as features

## Integration Points
- **← Objectives 01-03**: All feed features into risk models
- **→ Objective 05**: Risk scores served via inference gateway, displayed in Risk Prediction page

## Validation Protocol
1. **Temporal Holdout**: Train on [2019-2021], validate 2022, test 2023
2. **External Validation**: UCI 130 (Track B) vs Shanghai (Track A)
3. **Prospective Simulation**: Simulate real-time prediction at each visit
4. **Clinician Review**: Expert assessment of prediction face validity
5. **Decision Impact**: Measure if predictions would change clinical decisions

## Limitations
- Observational labels: "risk" proxies (utilization) ≠ clinical outcomes
- Label noise: Coding errors, missing encounters
- Population shift: Training data may not match deployment population
- Actionability gap: Risk prediction ≠ intervention effectiveness
- Regulatory: Clinical validation required before clinical use

## Related Documents
- Backend implementation: `backend/src/mind_dm/objectives/objective_04_risk_prediction/`
- Model cards: `docs/04_AI_MODELS/`
- Evaluation metrics: `docs/07_VALIDATION_AND_RESULTS/EVALUATION_METRICS.md`
- Frontend display: `docs/05_FRONTEND/PATIENT_WORKSPACE.md` (Risk Prediction page)