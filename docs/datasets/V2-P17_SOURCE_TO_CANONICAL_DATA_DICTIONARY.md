# MIND-DM — Source-to-Canonical Data Dictionary

**Document Identifier:** `V2-P17-DIC-01`  
**Classification:** Canonical Data Platform Architecture Dictionary  
**Target Entities:** Multi-Tenant Core, Clinical Observations, 5-Tier Medication Ledger  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Data Dictionary Architecture

This dictionary formally specifies every canonical attribute in the MIND-DM Data Platform, linking external raw source columns to internal database representations and biological constraints.

---

## 2. Master Canonical Variable Specifications

### Category 1: Temporal & Multi-Tenant Core
| Canonical Attribute | Target Table.Column | Data Type | Vocabulary / Format | Biological Constraints | Clinical Definition |
|:---|:---|:---:|:---:|:---:|:---|
| `tenant_id` | All tables (`tenant_id`) | UUID (v4) | ISO UUID | Non-null, FK to `tenants` | Multi-tenant clinic organization partition ID. |
| `patient_id` | All tables (`patient_id`) | UUID (v4/v5) | ISO UUID | Non-null, FK to `patients` | Tenant-isolated master patient surrogate ID. |
| `effective_time` | `observations`, `medication_events` | TIMESTAMPTZ | ISO 8601 UTC | Valid historical datetime | Biological event time (blood sample collection or clinic consult). |
| `recorded_time` | `observations`, `medication_events` | TIMESTAMPTZ | ISO 8601 UTC | `recorded_time >= effective_time` | Formal verification or laboratory sign-off timestamp. |
| `received_time` | `observations`, `medication_events` | TIMESTAMPTZ | ISO 8601 UTC | `received_time >= recorded_time` | Database server ingestion timestamp. |
| `available_time`| `observations`, `medication_events` | TIMESTAMPTZ | ISO 8601 UTC | `available_time >= received_time`| Clinician query visibility timestamp. |

### Category 2: Laboratory Chemistry & Biomarkers
| Canonical Attribute | Table.Column | Data Type | Standard Code | Canonical Unit | Biological Plausibility | Clinical Rationale & Mapping |
|:---|:---|:---:|:---:|:---:|:---:|:---|
| `hba1c` | `observations.canonical_value` | Float64 | **LOINC 4548-4** | `%` | $3.0 \le x \le 25.0\%$ | Glycated hemoglobin over preceding 90 days. Primary endpoint for glycemic control. |
| `fasting_glucose` | `observations.canonical_value` | Float64 | **LOINC 1558-6** | `mg/dL` | $10 \le x \le 1500\text{ mg/dL}$ | Fasting plasma glucose ($\ge 8\text{ hr}$ fast). Standardized from `mmol/L` via $\times 18.0182$. |
| `postprandial_glucose`| `observations.canonical_value` | Float64 | **LOINC 20436-2** | `mg/dL` | $10 \le x \le 1500\text{ mg/dL}$ | 2-hour postprandial glucose challenge. |
| `cgm_glucose` | `observations.canonical_value` | Float64 | **LOINC 2339-0** | `mg/dL` | $10 \le x \le 1500\text{ mg/dL}$ | Interstitial continuous glucose telemetry reading (5m or 15m intervals). |
| `serum_creatinine` | `observations.canonical_value` | Float64 | **LOINC 2160-0** | `mg/dL` | $0.2 \le x \le 25.0\text{ mg/dL}$ | Renal biomarker. Converted from $\mu\text{mol/L}$ via $/ 88.4$. |
| `total_cholesterol`| `observations.canonical_value` | Float64 | **LOINC 2093-3** | `mg/dL` | $30 \le x \le 1000\text{ mg/dL}$ | Fasting lipid panel component. Converted from `mmol/L` via $\times 38.67$. |

### Category 3: Vital Signs
| Canonical Attribute | Table.Column | Data Type | Standard Code | Canonical Unit | Biological Plausibility | Clinical Rationale |
|:---|:---|:---:|:---:|:---:|:---:|:---|
| `systolic_bp` | `observations.canonical_value` | Int64 | **LOINC 8480-6** | `mmHg` | $40 \le x \le 300\text{ mmHg}$ | Systolic arterial blood pressure. |
| `diastolic_bp` | `observations.canonical_value` | Int64 | **LOINC 8462-4** | `mmHg` | $20 \le x \le 200\text{ mmHg}$ | Diastolic arterial blood pressure ($< \text{Systolic}$). |
| `bmi` | `observations.canonical_value` | Float64 | **LOINC 39156-5** | `kg/m2` | $10.0 \le x \le 80.0\text{ kg/m}^2$ | Body Mass Index. |

### Category 4: 5-Tier Medication Semantic Ledger
| Canonical Attribute | Table.Column | Data Type | Standard Code / Enum | Allowed Domain Values | Clinical Semantics |
|:---|:---|:---:|:---:|:---:|:---|
| `semantic_tier` | `medication_events.semantic_tier`| Enum | 5-Tier Taxonomy | `1_PRESCRIPTION`<br>`2_DISPENSING`<br>`3_ADMINISTRATION`<br>`4_SELF_REPORT`<br>`5_VERIFIED_INGESTION`| Inviolable hierarchy distinguishing order, fulfillment, nursing admin, patient recall, and digital sensor verification. |
| `rxnorm_cui` | `medication_events.rxnorm_cui` | String | **RxNorm CUI** | 6809 (Metformin), 274783 (Insulin), 25789 (Glimepiride), etc. | Normalized active pharmacological ingredient concept. |
| `brand_name` | `medication_events.brand_name` | String | Text | E.g. "Glycomet 500", "Ziten 20", "Amaryl 1" | Verbatim commercial brand name prescribed in Indian clinic. |
| `pdc_score` | `adherence_metrics.pdc_score` | Float64 | Proportion | $0.000 \le x \le 1.000$ | Proportion of Days Covered over 180-day lookback window. |

### Category 5: Statutory & Safety Envelopes
| Canonical Attribute | Envelope Key | Data Type | Default Value | Clinical Safety Purpose |
|:---|:---|:---:|:---:|:---|
| `is_diagnostic` | `root.is_diagnostic` | Boolean | `False` (Immutable) | Guarantees non-diagnostic Clinical Decision Support status under US FDA 520(o). |
| `statutory_disclaimer` | `root.statutory_disclaimer`| String | Non-empty text | Renders mandatory statutory disclaimer that RMP retains full medical authority. |
