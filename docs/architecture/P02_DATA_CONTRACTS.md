# MIND-DM: Data Contracts & Canonical Schema Specification
## Document ID: `P02_DATA_CONTRACTS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Data Contract Philosophy & Integrity Rules

Data contracts in MIND-DM serve as formal, immutable agreements between system layers. To prevent silent data corruption, subtle units mismatch, and clinical data leakage, the following invariants are enforced:

1. **Source Immutability:** Raw ingested clinical records are immutable. Normalization, imputation, and derivative calculation produce new explicit fields or derived records; original raw readings are never overwritten.
2. **Provenance & Provenance State:** Every numerical measurement carries an explicit `provenance_type` tag distinguishing:
   - `OBSERVED`: Ground-truth physical measurement from sensor or laboratory assay.
   - `IMPUTED`: Algorithmic estimation during missingness handling.
   - `DERIVED`: Mathematical transformation (e.g., rate of change, rolling mean).
   - `SIMULATED_CORRUPTION`: Synthetic noise or mask injected for stress testing.
3. **Prescription vs. Dispensing vs. Adherence:** Medication records must explicitly differentiate physician intention (`PRESCRIPTION`), pharmacy transaction (`DISPENSING`), and patient-reported or digital ingestion (`DOCUMENTED_ADHERENCE`).

---

## 2. Core Enumerations & Metadata Models

```python
from enum import Enum
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

class DataProvenanceType(str, Enum):
    OBSERVED = "OBSERVED"
    IMPUTED = "IMPUTED"
    DERIVED = "DERIVED"
    SIMULATED_CORRUPTION = "SIMULATED_CORRUPTION"

class GlucoseUnit(str, Enum):
    MG_DL = "mg/dL"
    MMOL_L = "mmol/L"

class HbA1cUnit(str, Enum):
    PERCENT = "%"
    MMOL_MOL = "mmol/mol"

class SensorHardware(str, Enum):
    DEXCOM_G6 = "Dexcom G6"
    DEXCOM_G7 = "Dexcom G7"
    FREESTYLE_LIBRE_1 = "FreeStyle Libre 1"
    FREESTYLE_LIBRE_2 = "FreeStyle Libre 2"
    FREESTYLE_LIBRE_3 = "FreeStyle Libre 3"
    MEDTRONIC_GUARDIAN = "Medtronic Guardian"
    UNKNOWN = "Unknown Sensor"

class QualityTier(str, Enum):
    TIER_1_HIGH = "TIER_1_HIGH"          # Clean, continuous, verified signal
    TIER_2_MODERATE = "TIER_2_MODERATE"  # Minor gaps, acceptable noise
    TIER_3_UNRELIABLE = "TIER_3_UNRELIABLE" # Sensor detachment, PISA, extreme gaps

class AlertSeverity(str, Enum):
    GREEN = "GREEN"  # Stable / Normal euglycemic control
    AMBER = "AMBER"  # Caution / Moderate deterioration / Routine follow-up
    RED = "RED"      # Critical / Severe hypoglycemia / Immediate clinical intervention

class MedicationRecordType(str, Enum):
    PRESCRIPTION = "PRESCRIPTION"                    # Physician order / Electronic health record entry
    DISPENSING = "DISPENSING"                        # Pharmacy claim / Medication fill
    DOCUMENTED_ADHERENCE = "DOCUMENTED_ADHERENCE"    # Patient log, pill count, smart pen ingestion
```

---

## 3. Ingestion & Observation Data Contracts

### 3.1 Patient Identity & Pseudonymization Schema
```python
class PatientIdentityRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="HMAC-SHA256 salted research identifier (PID-<hash>)")
    dataset_source: str = Field(..., description="Originating dataset (e.g., ShanghaiT1DM, SIDIAP)")
    cohort_type: str = Field(..., description="Type 1 Diabetes, Type 2 Diabetes, or Healthy Control")
    baseline_age: Optional[float] = Field(None, ge=0, le=125, description="Age at cohort enrollment")
    sex: Optional[str] = Field(None, description="Reported biological sex (M/F/Unknown)")
    enrollment_timestamp: Optional[datetime] = Field(None, description="Timestamp of first recorded event")
```

### 3.2 Continuous Glucose Monitoring (CGM) Observation Schema
```python
class CanonicalCGMRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="UTC timestamp of the sensor measurement")
    glucose_mg_dl: float = Field(..., ge=20.0, le=600.0, description="Standardized glucose in mg/dL")
    glucose_raw_value: float = Field(..., description="Original raw recorded numerical value")
    raw_unit: GlucoseUnit = Field(..., description="Original unit recorded in the dataset source")
    provenance_type: DataProvenanceType = Field(DataProvenanceType.OBSERVED, description="Observed vs Imputed")
    sensor_hardware: SensorHardware = Field(SensorHardware.UNKNOWN, description="Hardware manufacturer")
    
    # Differential Kinetics & Artefact Annotations
    rate_of_change: Optional[float] = Field(None, description="First numerical derivative (dG/dt) in mg/dL/min")
    acceleration: Optional[float] = Field(None, description="Second derivative (d^2G/dt^2) in mg/dL/min^2")
    is_pisa_artefact: bool = Field(False, description="Flag indicating nocturnal compression attenuation")
    is_warmup_period: bool = Field(False, description="Flag indicating first 12 hours post-sensor insertion")
    quality_tier: QualityTier = Field(QualityTier.TIER_1_HIGH, description="Sensor signal reliability tier")
```

### 3.3 Longitudinal Clinical Laboratory Schema
```python
class CanonicalLabRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="Encounter or specimen collection timestamp")
    loinc_code: str = Field(..., description="Logical Observation Identifier Names and Codes")
    test_name: str = Field(..., description="Standardized laboratory analyte name (e.g., HbA1c, eGFR, Creatinine)")
    value_numeric: float = Field(..., description="Harmonized laboratory numerical value")
    standard_unit: str = Field(..., description="Harmonized clinical unit (e.g., %, mL/min/1.73m^2)")
    raw_value: str = Field(..., description="Original raw value string from EHR")
    provenance_type: DataProvenanceType = Field(DataProvenanceType.OBSERVED)
```

### 3.4 Longitudinal Medication Event Schema
```python
class CanonicalMedicationEvent(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Salted research patient identifier")
    timestamp: datetime = Field(..., description="Event timestamp (order date, dispensing date, ingestion)")
    record_type: MedicationRecordType = Field(..., description="Prescription vs Dispensing vs Adherence")
    atc_code: str = Field(..., description="WHO Anatomical Therapeutic Chemical code (e.g., A10BA02 for Metformin)")
    rxnorm_cui: Optional[str] = Field(None, description="RxNorm Concept Unique Identifier")
    drug_class: str = Field(..., description="Standardized pharmacological class (e.g., SGLT2i, GLP-1 RA, Basal Insulin)")
    drug_name: str = Field(..., description="Generic pharmaceutical name")
    daily_dose_mg: Optional[float] = Field(None, ge=0.0, description="Estimated total daily dose in mg or units")
    days_supply: Optional[int] = Field(None, ge=0, description="Days of medication supply dispensed")
    possession_ratio_pdc: Optional[float] = Field(None, ge=0.0, le=1.0, description="Proportion of Days Covered")
```

---

## 4. Modeling, Evaluation & Intelligence Contracts

### 4.1 Prediction Output Schema (Task A: Glucose Forecast)
```python
class GlucoseForecastOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Patient identifier")
    prediction_timestamp: datetime = Field(..., description="Index time t0 when prediction was generated")
    horizon_minutes: int = Field(..., description="Forward forecast horizon (e.g., 30, 45, 60 minutes)")
    target_timestamp: datetime = Field(..., description="Forecast target timestamp (t0 + horizon)")
    
    # Point Estimates & Uncertainty Intervals
    predicted_glucose_mg_dl: float = Field(..., description="Point forecast in mg/dL")
    conformal_lower_bound: float = Field(..., description="Lower bound of 90% conformal predictive interval")
    conformal_upper_bound: float = Field(..., description="Upper bound of 90% conformal predictive interval")
    epistemic_uncertainty: float = Field(..., description="Model epistemic uncertainty variance")
    aleatoric_uncertainty: float = Field(..., description="Estimated sensor/physiological noise variance")
    
    # Quality & Abstention Gating
    task_e_abstained: bool = Field(False, description="True if Metacognitive Gate suppressed the forecast")
    abstention_reason: Optional[str] = Field(None, description="Reason for model refusal (e.g., excessive gap, high uncertainty)")
    model_version_id: str = Field(..., description="Unique MLflow run or model identifier")
```

### 4.2 Prediction Output Schema (Task C: T2D Deterioration)
```python
class DeteriorationPredictionOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    pseudonym_id: str = Field(..., description="Patient identifier")
    index_date: datetime = Field(..., description="Clinical encounter date of risk evaluation")
    forecast_horizon_months: int = Field(..., description="Target horizon: 6 or 12 months")
    probability_deterioration: float = Field(..., ge=0.0, le=1.0, description="Calibrated risk of delta HbA1c >= 0.5%")
    risk_severity_tier: AlertSeverity = Field(..., description="Green, Amber, or Red classification")
    top_feature_attributions: Dict[str, float] = Field(default_factory=dict, description="Top SHAP feature drivers")
    model_version_id: str = Field(..., description="Model registry version identifier")
```

### 4.3 Actionable Warning Event Schema (Task B, C, & Risk Engine)
```python
class ActionableWarningEvent(BaseModel):
    model_config = ConfigDict(frozen=True)

    warning_id: str = Field(..., description="Unique UUID for this warning event")
    pseudonym_id: str = Field(..., description="Patient identifier")
    created_timestamp: datetime = Field(..., description="Timestamp warning was issued")
    predicted_event_timestamp: datetime = Field(..., description="Predicted time of event threshold breach")
    warning_lead_time_minutes: float = Field(..., ge=0.0, description="Lead time (predicted_event - created)")
    severity: AlertSeverity = Field(..., description="Clinical triage severity")
    clinical_event_type: str = Field(..., description="LEVEL_1_HYPO, LEVEL_2_HYPO, HBA1C_DETERIORATION")
    trigger_rule: str = Field(..., description="Algorithmic rule or threshold that fired the warning")
    contributing_factors: List[str] = Field(default_factory=list, description="Human-readable explanation summary")
    acknowledged_by_clinician: bool = Field(False, description="Human-in-the-loop review status")
    clinician_action_taken: Optional[str] = Field(None, description="Confirmed action (e.g., patient contacted, dose adjusted)")
```

### 4.4 Model Evaluation Results Schema
```python
class ModelEvaluationReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    evaluation_id: str = Field(..., description="Unique UUID for this evaluation run")
    model_name: str = Field(..., description="Architecture name (e.g., PatchTST, CatBoost)")
    task_name: str = Field(..., description="TASK_A, TASK_B, TASK_C, or TASK_D")
    test_cohort_name: str = Field(..., description="Dataset split evaluated (e.g., ShanghaiT1DM_Test)")
    
    # Regression Metrics
    mae: Optional[float] = None
    rmse: Optional[float] = None
    cega_zone_a_percent: Optional[float] = Field(None, description="Percentage of points in CEGA Zone A")
    cega_zone_b_percent: Optional[float] = Field(None, description="Percentage of points in CEGA Zone B")
    cega_zone_d_e_percent: Optional[float] = Field(None, description="Dangerous failure percentage (must be <= 0.5%)")
    
    # Classification Metrics
    auroc: Optional[float] = None
    auprc: Optional[float] = None
    brier_score: Optional[float] = None
    expected_calibration_error: Optional[float] = Field(None, description="ECE (must be <= 0.05)")
    
    # Early Warning Metrics
    median_lead_time_minutes: Optional[float] = None
    alert_density_per_day: Optional[float] = None
    
    pass_acceptance_gate: bool = Field(..., description="True if all stage criteria are met")
```
