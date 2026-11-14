# Objective 02: Data Quality

## Research Question
**How can models handle missing, noisy, irregular and patient-generated observations?**

## Overview
This objective provides a systematic framework for assessing, quantifying, and remediating data quality issues in longitudinal clinical data without silently discarding valuable information.

## Problem Statement
Real-world diabetes data exhibits:
- **Missingness**: Gaps in CGM, sporadic HbA1c, missing lab panels
- **Irregularity**: Variable sampling intervals, timezone issues, clock drift
- **Noise**: Sensor artifacts, compression artifacts, physiological implausibility
- **Inconsistency**: Unit mismatches (mg/dL vs mmol/L), reference range changes
- **Provenance uncertainty**: Unknown device, unclear collection protocol

## Inputs
| Data Type | Typical Issues |
|-----------|----------------|
| CGM Glucose | Gaps, compression artifacts, calibration drift, pressure-induced errors |
| SMBG | Sparse, timing bias (pre/post-prandial), unit confusion |
| HbA1c | Sparse (quarterly), lab method changes, conditions affecting validity |
| Lab Panels | Missing components, different units, reference range changes |
| Vitals | Irregular timing, device variability, position effects |
| Medications | See Objective 01 |

## Processing Pipeline

### 1. Preprocessing (`preprocessing/`)
- Schema validation against canonical observation schemas
- Basic type coercion, datetime parsing with timezone handling
- Duplicate detection (same timestamp, same value, same source)
- Initial provenance tagging

### 2. Missingness Analysis (`missingness/`)
- **Pattern Classification**: MCAR / MAR / MNAR assessment
- **Gap Characterization**: Duration, frequency, periodicity of gaps
- **Missingness Reports**: Per-patient, per-feature, per-time-period
- **Informative Missingness**: Flag when missingness correlates with outcomes

### 3. Timestamp Handling (`timestamp_handling/`)
- **Timezone Normalization**: Convert all to UTC, preserve original tz
- **Clock Drift Detection**: Compare device timestamps to server receipt time
- **Sampling Regularity**: Compute intervals, detect patterns (e.g., 5-min CGM vs irregular SMBG)
- **Temporal Alignment**: Resample to common grid with irregular-time preservation

### 4. Noise Detection (`noise_detection/`)
- **Physiological Bounds**: Hard limits (e.g., glucose 20-600 mg/dL)
- **Rate of Change**: Max physiological delta (e.g., 5 mg/dL/min for CGM)
- **Artifact Patterns**: Compression artifacts (flat lines), pressure-induced lows
- **Signal Quality Metrics**: SNR, artifact rate, percentage usable data

### 5. Normalization (`normalization/`)
- **Unit Conversion**: mg/dL ↔ mmol/L, standardize all to mg/dL internally
- **Reference Range Alignment**: Map to standard ranges, flag deviations
- **Device Calibration**: Apply known calibration factors per device model

### 6. Imputation (`imputation/`)
- **Strategies by Context**:
  - Short gaps (<30 min CGM): Linear interpolation
  - Medium gaps (30 min - 4 hr): Physiological model-based (glucose dynamics)
  - Long gaps (>4 hr): Carry-forward with uncertainty inflation
  - Sparse SMBG: No imputation (use as-is with sparsity flags)
- **Uncertainty Propagation**: Every imputed value carries uncertainty estimate
- **Missingness Masks**: Preserve original missingness pattern for models

### 7. Validation (`validation/`)
- **Cross-Field Consistency**: e.g., HbA1c ≈ 3-month glucose average
- **Temporal Logic**: No future dates, reasonable sequences
- **Clinical Plausibility**: e.g., insulin dose consistent with glucose trends
- **Provenance Integrity**: Trace every value to source

## Outputs
| Artifact | Description |
|----------|-------------|
| `CleanedObservationSequence` | Observations with quality flags, imputation flags, uncertainty |
| `DataQualityReport` | Per-patient: completeness, noise metrics, missingness patterns |
| `MissingnessMask` | Boolean mask aligning to observation timestamps |
| `ImputationUncertainty` | Per-imputed-value uncertainty estimates |
| `SignalQualityMetrics` | SNR, artifact rate, sampling regularity per patient/feature |

## Quality Flags (per observation)
```python
class QualityFlags:
    is_imputed: bool
    imputation_method: Optional[str]
    imputation_uncertainty: Optional[float]
    is_outlier: bool
    outlier_type: Optional[str]  # physiological | rate_of_change | artifact
    signal_quality: float  # 0-1
    provenance_confidence: float  # 0-1
    missing_before: bool  # gap before this observation
    missing_after: bool   # gap after this observation
```

## Shared Modules Used
- `mind_dm.data_engineering.missingness` - Pattern analysis, MAR/MNAR tests
- `mind_dm.data_engineering.signal_quality` - Artifact detection, SNR
- `mind_dm.data_engineering.temporal` - Timestamp alignment, irregular time
- `mind_dm.data_engineering.normalization` - Unit conversion, standardization
- `mind_dm.data_engineering.imputation` - Imputation strategies with uncertainty
- `mind_dm.data.validation` - Schema and cross-field validation

## Integration Points
- **→ Objective 01**: Medication events as temporal anchors for quality assessment
- **→ Objective 03**: Cleaned sequences with quality flags for response analysis
- **→ Objective 04**: Data quality metrics as model features (data sufficiency)
- **→ Objective 05**: Quality reports displayed in patient workspace (Data Quality page)

## Validation
- Synthetic data with known ground truth (gaps, noise, artifacts injected)
- Comparison against expert-annotated quality labels
- Downstream model performance with/without quality features

## Limitations
- MNAR detection fundamentally untestable without external data
- Imputation uncertainty estimates are themselves uncertain
- Device-specific artifact patterns require device-specific training data
- Patient-generated data provenance often unrecoverable

## Related Documents
- Backend implementation: `backend/src/mind_dm/objectives/objective_02_data_quality/`
- Data dictionary: `docs/03_DATASETS/DATA_DICTIONARY.md`
- Data quality metrics: `docs/07_VALIDATION_AND_RESULTS/EVALUATION_METRICS.md`