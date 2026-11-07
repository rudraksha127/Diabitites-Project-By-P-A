# MIND-DM: Temporal Normalization, Decoupled Timestamps & Unit Standards
## Stage V2-P19 — Temporal Normalization, Units and Terminology Specification

**Document Identifier:** `MIND-SPEC-P19-TIME-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, UCUM, ISO 8601  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Acceptance Invariants

In diabetes clinical intelligence, temporal inaccuracy and unit confusion represent severe clinical failure modes. Misinterpreting an Indian outpatient lab's local time (`Asia/Kolkata` UTC+05:30) as UTC distorts circadian glycemic curves and postprandial intervals by 5.5 hours. Similarly, lossy floating-point unit conversions or converting IFCC HbA1c using naive approximations causes misdiagnosis and inappropriate medication titrations.

**Stage V2-P19 Acceptance Gate Invariants:**
1. **No Implicit Timezone Assumption:** Naive timestamps must never be assumed as UTC without explicit source-system verification.
2. **Decoupled 4-Tier Timestamps:** Strict preservation of four temporal axes ($\text{effective} \le \text{recorded} \le \text{received} \le \text{available}$).
3. **Lossless Dual Representation:** Verbatim original strings and units are preserved alongside standardized metric values.
4. **Standard Scientific Formulas:** Verified molecular weights and the Hoelzel Master Equation are mandated for all laboratory conversions.

---

## 2. Timezone Normalization Framework

Every clinical event ingested into MIND-DM is mapped to a standard UTC representation while permanently preserving the originating local timezone:

| Dataset / Source Environment | Designated Source Timezone | UTC Offset | DST Observed | Rationale & Clinical Context |
|:---|:---|:---:|:---:|:---|
| **Synthetic Indian Outpatient / Partner Clinics** | `Asia/Kolkata` | `+05:30` | No | Sovereign standard Indian Standard Time (IST). Enforces circadian breakfast/lunch/dinner alignment. |
| **Shanghai T2DM CGM Telemetry** | `Asia/Shanghai` | `+08:00` | No | China Standard Time (CST). Continuous sensor epochs registered against local Shanghai hospital time. |
| **UCI 130 US Hospitals** | `America/New_York` | `-05:00` / `-04:00` | Yes | Eastern Standard / Daylight Time across 130 participating US clinical centers. |
| **Central Ingestion Gateway** | `UTC` | `+00:00` | No | Universal canonical storage baseline. All internal database queries operate on UTC datetimes. |

### 2.1 Precision Classification
Source records possess differing temporal granularities. MIND-DM categorizes and tags each timestamp with its `PrecisionTier`:
- `EXACT_SECOND`: Second or millisecond resolution (e.g. `2026-11-01T08:14:22Z`).
- `MINUTE_ONLY`: Exact minute resolution (e.g. CGM 15-minute intervals: `2026-11-01 08:15`).
- `HOUR_ONLY`: Hour resolution (e.g. shift logs: `2026-11-01 08:00`).
- `DATE_ONLY`: Calendar date only (e.g. `2026-11-01`). Stored at midnight UTC with `PrecisionTier.DATE_ONLY`.

---

## 3. Clinical Laboratory Unit Conversion Master Formulas

All conversions use standardized physical and chemical constants:

### 3.1 Glucose Standardization (LOINC 2339-0, 1558-6, 1557-8)
- **Molecular Weight of D-Glucose ($C_6H_{12}O_6$):** $180.156\text{ g/mol}$.
- **Standard Formula:**
  $$\text{Glucose } (\text{mg/dL}) = \text{Glucose } (\text{mmol/L}) \times 18.0182$$
- **Reverse Conversion:**
  $$\text{Glucose } (\text{mmol/L}) = \frac{\text{Glucose } (\text{mg/dL})}{18.0182}$$

### 3.2 HbA1c Glycated Hemoglobin (LOINC 4548-4)
- **Hoelzel Master Equation (IFCC to NGSP/DCCT):**
  $$\text{NGSP } (\%) = (0.09148 \times \text{IFCC } [\text{mmol/mol}]) + 2.152$$
- **Reverse Equation (NGSP to IFCC):**
  $$\text{IFCC } (\text{mmol/mol}) = \frac{\text{NGSP } (\%) - 2.152}{0.09148}$$

### 3.3 Serum Creatinine (LOINC 2160-0)
- **Molecular Weight of Creatinine ($C_4H_7N_3O$):** $113.12\text{ g/mol}$.
- **Standard Formula:**
  $$\text{Creatinine } (\text{mg/dL}) = \frac{\text{Creatinine } (\mu\text{mol/L})}{88.4}$$

### 3.4 Lipid Profiles (LOINC 2093-3, 14647-2)
- **Total / HDL / LDL Cholesterol ($MW \approx 386.65\text{ g/mol}$):**
  $$\text{Cholesterol } (\text{mg/dL}) = \text{Cholesterol } (\text{mmol/L}) \times 38.67$$
- **Triglycerides ($MW \approx 885.4\text{ g/mol}$ triolein reference):**
  $$\text{Triglycerides } (\text{mg/dL}) = \text{Triglycerides } (\text{mmol/L}) \times 88.57$$

### 3.5 Blood Pressure (LOINC 8480-6, 8462-4)
- **Canonical Unit:** `mmHg`.
- **Kilopascal Conversion:**
  $$\text{Blood Pressure } (\text{mmHg}) = \text{Blood Pressure } (\text{kPa}) \times 7.50062$$
