# MIND-DM — Unresolved & Ambiguous Field Report

**Document Identifier:** `V2-P17-UNR-01`  
**Classification:** Data Quality & Engineering Exception Report  
**Target Datasets:** `SHANGHAI_T2DM`, `UCI_130_HOSPITALS`, Indian Clinic Imports  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Philosophy

In clinical data processing, guessing the meaning of ambiguous variables or performing naive imputation on unmeasured features introduces severe clinical hazard. The MIND-DM Data Platform enforces an uncompromising policy: **every unmapped or ambiguous variable is explicitly documented, classified, and either assigned a strict engineering rule or routed to quarantine**.

---

## 2. Unresolved & High-Missingness Fields Registry

### 2.1 Diabetes 130-US Hospitals (`UCI_130_HOSPITALS`)

| Source Field Name | Missingness (%) | Ambiguity / Quirk Description | Engineering Disposition & Safety Rule |
|:---|:---:|:---|:---|
| `weight` | **96.8%** | Documented as `'?'` in 98,569 of 101,766 admissions. | **EXCLUDED FROM MODELING.** Imputing weight across 97% missingness would fabricate non-existent patient physiology. BMI is collected during outpatient visits instead. |
| `payer_code` | **39.6%** | Documented as `'?'` in 40,256 admissions. Administrative billing code (e.g. MC, MD, SP, BC). | **EXCLUDED FROM CLINICAL MODELS.** Billing intermediary holds zero biological relevance for glycemic trajectory or readmission prediction. |
| `medical_specialty`| **49.1%** | Documented as `'?'` in 49,949 admissions. Over 70 distinct specialty strings. | **EXPLICIT CATEGORICAL BINNING.** Mapped to top 10 specialties (Cardiology, Internal Medicine, Surgery, etc.) with a discrete token `'UNKNOWN_SPECIALTY'`. |
| `citoglipton` | **100.0%** | Monotherapy recorded as `'No'` for all 101,766 rows. | **DROPPED ZERO-VARIANCE FEATURE.** Citagliptin had zero positive exposures in the study cohort. |
| `examide` | **100.0%** | Monotherapy recorded as `'No'` for all 101,766 rows. | **DROPPED ZERO-VARIANCE FEATURE.** Zero positive exposures. |

---

## 2.2 Shanghai Continuous Glucose Monitoring (`SHANGHAI_T2DM` / `T1DM`)

| Source Field Name | Sparsity Pattern | Clinical Interpretation Quirk | Canonical Handling Rule |
|:---|:---:|:---|:---|
| `Bolus (U)` | **88.4% Null** | Null values occur on timestamps when no subcutaneous bolus injection was administered. | **POINT PROCESS TRANSFORMATION.** Null does NOT represent missing sensor telemetry; it represents zero dose ($0.0\text{ U}$). Mapped to `dose = 0.0` with binary indicator `is_bolus_administered = 0`. |
| `Basal (U)` | **94.1% Null** | Administered once or twice daily (e.g. at 22:00 bedtime). | **POINT PROCESS TRANSFORMATION.** Mapped to `dose = 0.0` between injections with step-decay feature tracking time since last basal injection ($\Delta t_{\text{basal}}$). |
| `Meal (g)` | **85.2% Null** | Documented only during meal consumption (breakfast, lunch, dinner). | **DISCRETE EVENT ANNOTATION.** Mapped to `carbs = 0.0` with separate meal onset flag and circadian harmonic encoding. |
| `Date` (Timezone) | **No UTC Offset** | Timestamps formatted as `'YYYY-MM-DD HH:MM:SS'` without explicit timezone offset. | **EXPLICIT TIMEZONE ANCHORING.** Pydantic parser forces `Asia/Shanghai` (+08:00) before normalizing to UTC ISO 8601 strings. |

---

## 3. Laboratory Non-Numeric Text Strings & Quarantine Rules

In outpatient clinical laboratories, qualitative result strings frequently appear in quantitative result fields:

```
+----------------------------------------------------------------------------------------------------+
|                         QUALITATIVE LAB RESULT HANDLING TAXONOMY                                   |
+--------------------------+---------------------------------+---------------------------------------+
| Raw Laboratory String    | Clinical Meaning                | Canonical Quarantine Action           |
+--------------------------+---------------------------------+---------------------------------------+
| '< 0.1 mg/dL'            | Below detection limit (LOD)     | Stored as canonical_value = 0.05      |
|                          |                                 | with flag: 'BELOW_DETECTION_LIMIT'    |
+--------------------------+---------------------------------+---------------------------------------+
| '> 1500 mg/dL'           | Above instrument linearity limit| Stored as canonical_value = 1500.0    |
|                          |                                 | with flag: 'ABOVE_LINEARITY_LIMIT'    |
+--------------------------+---------------------------------+---------------------------------------+
| 'Hemolyzed'              | Specimen corrupted in transit   | Quarantined: record_status = 'REJECT' |
|                          | (Inaccurate potassium/glucose)  | Row excluded from modeling trajectory |
+--------------------------+---------------------------------+---------------------------------------+
| 'QNS'                    | Quantity Not Sufficient         | Quarantined: record_status = 'REJECT' |
+--------------------------+---------------------------------+---------------------------------------+
| 'Specimen Clotted'       | Coagulated blood sample         | Quarantined: record_status = 'REJECT' |
+--------------------------+---------------------------------+---------------------------------------+
```

### Quarantine Invariant
> No corrupted, clotted, or hemolyzed lab result is ever converted to a numerical value or fed into machine learning time-series models. All such occurrences are diverted to `quarantined_observations` and highlighted for clinical coordinator re-draw notification.
