# Objective 03: Medication Response Analysis

## Research Question
**Which early patterns may indicate a poor or uncertain response to ongoing medication?**

## Overview
This objective connects medication events (Objective 01) with cleaned clinical observations (Objective 02) to detect response patterns, adherence-effect relationships, and early signals of treatment failure or success.

## Problem Statement
Clinicians adjust medications based on limited visit data. MIND-DM uses longitudinal data to detect response patterns earlier and more objectively, distinguishing true non-response from non-adherence, delayed response, or data quality issues.

## Inputs
| Source | Content |
|--------|---------|
| Objective 01 | Medication ledger, adherence reports, medication change events |
| Objective 02 | Cleaned glucose sequences, quality flags, uncertainty estimates |
| Patient Context | Demographics, comorbidities, diabetes duration, baseline HbA1c |
| Medication Reference | Expected onset, peak effect, duration per drug class |

## Processing Pipeline

### 1. Feature Engineering (`feature_engineering/`)
- **Glucose Trajectory Features**: Mean, SD, CV, TIR, TBR, TAR in pre/post windows
- **Variability Metrics**: MAGE, MODD, CONGA, LBGI/HBGI
- **Temporal Features**: Time since medication change, circadian patterns
- **Adherence Features**: Current PDC, recent gaps, persistence
- **Medication Features**: Drug class, dose, combination count, change type
- **Patient Features**: Age, sex, BMI, diabetes duration, comorbidities, baseline

### 2. Response Analysis (`response_analysis/`)
- **Pre/Post Comparison**: Controlled comparison accounting for autocorrelation
- **Effect Size Estimation**: Mean glucose change, TIR change with confidence intervals
- **Responder Classification**: 
  - **Responder**: Clinically meaningful improvement + statistical significance
  - **Non-responder**: No improvement or worsening
  - **Uncertain**: Insufficient data, high variability, conflicting signals
- **Statistical Methods**: Mixed-effects models, permutation tests, Bayesian estimation

### 3. Adherence Analysis (`adherence_analysis/`)
- **Adherence-Response Correlation**: PDC vs. glucose improvement
- **Threshold Effects**: Minimum adherence for detectable response
- **Adherence Patterns**: Consistent vs. intermittent vs. declining
- **Confounding Control**: Adjust for dose changes, concomitant meds

### 4. Temporal Patterns (`temporal_patterns/`)
- **Response Latency**: Time from change to detectable effect (drug-class specific)
- **Early Predictors**: Week 1-2 patterns predicting Week 12 outcome
- **Waning Effect**: Gradual loss of efficacy over time
- **Seasonal/Cyclical**: Periodic patterns unrelated to medication
- **Circadian Interaction**: Medication timing vs. glucose patterns

### 5. Before-After Analysis (`before_after_analysis/`)
- **Interrupted Time Series**: Segmented regression at change point
- **Synthetic Controls**: Matched patients without medication change
- **Confounding Adjustment**: Propensity weighting, difference-in-differences
- **Sensitivity Analysis**: Vary pre/post window, exclude transition period

## Outputs
| Artifact | Description |
|----------|-------------|
| `ResponseAssessment` | Per medication change: responder status, effect size, confidence |
| `AdherenceResponseReport` | Adherence-response correlation, thresholds |
| `TemporalPatternProfile` | Latency, early predictors, waning signals |
| `ResponseFeatures` | Engineered features for Objective 04 risk models |

## Response Classification Schema
```python
class ResponseStatus(Enum):
    RESPONDER = "responder"           # Clear improvement
    NON_RESPONDER = "non_responder"   # No improvement/worsening
    UNCERTAIN = "uncertain"           # Insufficient/conflicting data
    NOT_ASSESSABLE = "not_assessable" # < minimum data requirement

class ResponseAssessment:
    patient_id: str
    medication_change_event_id: str
    drug_class: str
    change_type: ChangeType  # INITIATION | DOSE_UP | DOSE_DOWN | SWITCH | ADD_ON | DISCONTINUATION
    status: ResponseStatus
    effect_size: float  # e.g., mean glucose change (mg/dL)
    effect_size_ci: Tuple[float, float]
    tir_change: float   # Time in Range change (%)
    tir_change_ci: Tuple[float, float]
    assessment_window_days: int
    data_sufficiency: DataSufficiency  # SUFFICIENT | LIMITED | INSUFFICIENT
    adherence_at_assessment: float  # PDC
    confounding_flags: List[str]
    evidence_quality: EvidenceQuality  # HIGH | MODERATE | LOW
```

## Shared Modules Used
- `mind_dm.objectives.objective_01_medication_monitoring` - Medication ledger, adherence
- `mind_dm.objectives.objective_02_data_quality` - Cleaned sequences, quality flags
- `mind_dm.feature_engineering` - Reusable clinical time series features
- `mind_dm.medications` - Drug-specific onset/peak/duration expectations
- `mind_dm.clinical` - Patient context, consultation data

## Integration Points
- **← Objective 01**: Medication change events trigger analysis windows
- **← Objective 02**: Cleaned sequences with uncertainty for robust analysis
- **→ Objective 04**: Response features as risk model inputs
- **→ Objective 05**: Response assessments displayed in Medication & Response page

## Minimum Data Requirements
| Assessment Type | Minimum Pre Window | Minimum Post Window | Minimum Observations |
|-----------------|-------------------|---------------------|---------------------|
| CGM-based | 14 days | 14 days | 70% coverage |
| SMBG-based | 30 days | 30 days | 20 readings |
| HbA1c-based | 90 days | 90 days | 2 values |

## Limitations
- Observational data: cannot establish causality
- Confounding by indication: sicker patients get more aggressive therapy
- Adherence measurement error attenuates adherence-response correlations
- Short follow-up may miss delayed responses or late adverse effects
- Heterogeneous patient populations limit generalizability

## Related Documents
- Backend implementation: `backend/src/mind_dm/objectives/objective_03_medication_response/`
- Feature engineering: `backend/src/mind_dm/feature_engineering/`
- Frontend display: `docs/05_FRONTEND/PATIENT_WORKSPACE.md` (Medication & Response page)