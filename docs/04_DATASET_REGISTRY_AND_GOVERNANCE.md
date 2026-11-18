# MIND-DM: Clinical Dataset Registry & Data Governance (DOC-04)

**Governance Standards:** India DPDP Act 2023, US HIPAA Privacy Rule (45 CFR § 164.514), and ISO 27799  
**De-Identification Standard:** Expert Determination & Safe Harbor (18 Direct Identifiers Removed)  
**Schema Integrity:** Pandera & Pydantic V2 Runtime Type Enforcement  
**Data Storage:** Isolated Quarantined Lakehouse with SHA-256 Checksum Verification  

---

## 1. Master Dataset Registry

MIND-DM incorporates three primary clinical datasets curated to evaluate ambulatory continuous telemetry, longitudinal inpatient hospitalizations, and specialized outpatient cohorts:

```mermaid
flowchart LR
    subgraph INGESTION["Raw Clinical Sources"]
        S1["Shanghai T1D/T2D Cohort\n(Ambulatory CGM Telemetry)"]
        S2["UCI 130 US Hospitals\n(Longitudinal Inpatient EHR)"]
        S3["SYNTH_INDIA_T2D\n(Outpatient Cohort)"]
    end

    subgraph GOVERNANCE["Governance & Ingestion Pipeline"]
        G1["PII / PHI Scrubber\n(Regex, Hash, Shift)"]
        G2["Canonical Data Contract\n(Pydantic V2 / Pandera)"]
        G3["Quarantine & Integrity Gate\n(SHA-256 Checksums)"]
    end

    subgraph CANONICAL["Model-Ready Lakehouse"]
        C1["Track A: Canonical CGM (15m Grid)"]
        C2["Track B: Canonical EHR (Encounter Sequences)"]
    end

    S1 --> G1 --> G2 --> G3 --> C1
    S2 --> G1 --> G2 --> G3 --> C2
    S3 --> G1 --> G2 --> G3 --> C2
```

### Table 1: Primary Dataset Characteristics

| Dataset Identifier | Clinical Domain | Sample Size ($N$) | Longitudinal Horizon | Sampling Frequency | Primary Features | Target Endpoint |
|:---|:---|:---|:---|:---|:---|:---|
| **Shanghai CGM Cohort** | Ambulatory T1D / T2D | 112 patients (210,000+ records) | 14 days per patient | 15-minute continuous grid | Interstitial glucose, sensor temperature, meal markers | 60-min glucose regression ($y_{t+60}$), acute hypoglycemia ($<70\text{ mg/dL}$) |
| **UCI 130 US Hospitals** | Longitudinal Inpatient T2D | 101,766 encounters (71,518 unique patients) | 10 years (1999–2008) | Per-encounter discrete visits | 50 clinical features: 23 medications, diagnoses (ICD-9), lab panels | 30-day early readmission (`<30d`, `>30d`, `NO`) |
| **SYNTH_INDIA_T2D** | Outpatient T2D Surveillance | 10,000 synthetic patient trajectories | 3 years longitudinal depth | 30 to 90 days irregular visits | $\text{HbA}_{1\text{c}}$, fasting blood sugar, blood pressure, BMI, oral drug combinations | 90-day glycemic deterioration ($\text{HbA}_{1\text{c}} \ge 8.0\%$) |

---

## 2. Regulatory Privacy & Data Governance

### 2.1 HIPAA & DPDP Act Compliance Framework
All patient records ingested into the platform undergo automated scrub verification via `mind_dm.data.ingestion.pii_scrubber`:

1. **Direct Identifier Eradication:** Names, government identification numbers (Aadhaar, Social Security, National Health ID), phone numbers, email addresses, and full postal addresses are permanently expunged prior to lakehouse entry.
2. **Deterministic Pseudonymization:** Patient IDs are replaced with salted, cryptographically hashed pseudonyms:
   
   $$\text{PatientID}_{\text{anon}} = \text{HMAC-SHA256}(\text{PatientID}_{\text{raw}}, \mathcal{K}_{\text{secret}})$$

3. **Stochastic Date Shifting:** All absolute calendar dates undergo an irreversible patient-specific chronological shift $\Delta d \in [-30, +30]\text{ days}$. Crucially, **relative interval deltas** ($\Delta t = t_2 - t_1$) are strictly preserved down to the minute, maintaining longitudinal physiological fidelity.

---

## 3. Data Dictionary & Feature Taxonomy

### 3.1 Track A: CGM Telemetry Features (`mind_dm.track_a_cgm`)

| Field Name | Type | Unit | Range / Values | Physiological Description | Missingness Policy |
|:---|:---|:---|:---|:---|:---|
| `glucose_value` | Float | mg/dL | $[20.0, 600.0]$ | Interstitial continuous glucose reading | Flagged if null; no naive imputation |
| `rate_of_change` | Float | mg/dL/min | $[-5.0, +5.0]$ | First derivative slope: $\frac{G_t - G_{t-1}}{\Delta t}$ | Computed over last valid readings |
| `delta_t_minutes` | Integer | Minutes | $\ge 0$ | Elapsed time since preceding valid sensor packet | Encoded as explicit model feature |
| `pisa_flag` | Boolean | Binary | $\{0, 1\}$ | Pressure-Induced Sensor Attenuation indicator | Suppresses alert emission if active |
| `sensor_lag_comp` | Float | mg/dL | $[20.0, 600.0]$ | Physiological blood-to-interstitial lag compensated | Filtered via 2-stage state estimation |

### 3.2 Track B: Longitudinal Clinical EHR Features (`mind_dm.track_b_t2d`)

| Field Name | Type | Canonical Encoding | Clinical Categories | Modeling Strategy |
|:---|:---|:---|:---|:---|
| `admission_type` | Categorical | One-Hot / Target | Emergency, Urgent, Elective, Trauma | Tree split routing |
| `time_in_hospital`| Integer | Scaled $[1, 14]$ days | Inpatient length of stay | Direct continuous numeric |
| `num_medications` | Integer | Scaled count | Active unique pharmaceuticals dispensed | Polypharmacy complexity index |
| `hba1c_result` | Categorical | Ordinal | `None` (not tested), `Norm`, `>7`, `>8` | Preserves informative "not ordered" state |
| `metformin` | Categorical | Ordinal $[-1, +2]$ | `No`, `Steady`, `Up`, `Down` | Medication change signature feature |
| `insulin` | Categorical | Ordinal $[-1, +2]$ | `No`, `Steady`, `Up`, `Down` | Basal/Bolus escalation indicator |
| `comorbidity_score`| Float | Charlson Index $[0, 15]$| Weighted cardiovascular & renal disease burden | Risk multiplier |

---

## 4. Automated Quarantine & Ingestion Integrity

Any incoming dataset packet is validated against runtime schemas before being promoted to `data/canonical/`:
- **Quarantine Trigger:** If duplicate timestamps, negative time deltas, or unmapped medication codes exceed **0.5%** of records, the batch is automatically quarantined into `data/quarantine/`.
- **Integrity Manifest:** Every batch generates an audited ingestion receipt recording row counts, null distributions, schema version, and cryptographic hash, ensuring 100% data traceability.
