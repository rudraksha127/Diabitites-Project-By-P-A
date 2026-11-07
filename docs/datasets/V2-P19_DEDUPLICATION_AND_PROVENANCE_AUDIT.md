# MIND-DM: Clinical Deduplication Rules & Provenance Audit
## Stage V2-P19 — Deduplication Strategy and Invariant Specifications

**Document Identifier:** `MIND-SPEC-P19-DEDUP-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, ISO 27799  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Clinical Distinction

A common defect in naive engineering pipelines is deduplicating by `(patient_id, measurement_type, value)`. In clinical medicine, this is disastrous:
- If a patient has an $\text{HbA1c} = 7.8\%$ on January 15 and returns on April 15 with another $\text{HbA1c} = 7.8\%$, dropping the second record as a "duplicate" erases critical clinical proof of stable glycemic control across a 90-day surveillance interval.
- Conversely, if a hospital network packet is transmitted three times over an unacknowledged TCP socket, failing to deduplicate inflates consultation frequency and skews ML models.

The **MIND-DM Deduplication Engine** strictly differentiates between **network transmission duplicates** and **clinically meaningful repeated measurements**.

---

## 2. Record Classification Taxonomy

```mermaid
flowchart TD
    A["Incoming Record Pair (Rec A, Rec B)"] --> B{"Same Patient ID?"}
    B -- No --> C["DISTINCT_PATIENT_RECORDS (Keep Both)"]
    B -- Yes --> D{"Same Effective Timestamp?"}
    D -- No --> E["VALID_REPEATED_MEASUREMENT (Keep Both)"]
    D -- Yes --> F{"Same Analyte / Medication Concept?"}
    F -- No --> G["CONCURRENT_DISTINCT_MEASUREMENTS (Keep Both)"]
    F -- Yes --> H{"Same Canonical Value?"}
    H -- Yes --> I["EXACT_TRANSMISSION_DUPLICATE (Filter Duplicate)"]
    H -- No --> J["CONFLICTING_SIMULTANEOUS_OBSERVATION (Flag for Audit)"]
```

### 2.1 Detailed Rule Definitions

| Classification Category | Clinical Scenario | Decision & Action | Audit / Lineage Outcome |
|:---|:---|:---:|:---|
| **`EXACT_TRANSMISSION_DUPLICATE`** | Same patient, identical timestamp, identical test, identical value, originating from re-sent payload or duplicate CSV row. | **FILTER** | Dropped from ingestion commit; duplicate counter incremented; logged with signature. |
| **`VALID_REPEATED_MEASUREMENT`** | Patient undergoes repeated diagnostic testing (e.g. quarterly HbA1c, 15-minute CGM readings, daily fasting fingersticks). | **RETAIN** | Committed as independent canonical observation; advances longitudinal time-series. |
| **`CONCURRENT_DISTINCT_MEASUREMENTS`** | Venipuncture blood draw yields multiple assays simultaneously (e.g. Glucose, HbA1c, and Creatinine at 09:00 AM). | **RETAIN** | Committed as separate canonical observations linked by identical `effective_time`. |
| **`CONFLICTING_SIMULTANEOUS_OBSERVATION`** | Two contradictory results reported for the same patient at the exact same timestamp (e.g. Glucose $140$ vs $185$ mg/dL). | **AUDIT / QUARANTINE** | Staged for data steward review; neither value silently overwrites the other. |

---

## 3. Discrepancy & Conflict Resolution Protocol

When a `CONFLICTING_SIMULTANEOUS_OBSERVATION` is detected:
1. **Zero Silent Overwrite:** The pipeline is forbidden from adopting a "last-write-wins" policy.
2. **Quarantine Routing:** The contradictory incoming record is directed to the quarantine store with reason code `CONFLICTING_OBSERVATION`.
3. **Clinical Alert:** An audit flag is generated notifying the supervising clinician that two differing results exist for the same timestamp, allowing clinician judgment to adjudicate the official clinical record.

---

## 4. Provenance Auditing Checklist

Every committed canonical entity must pass four provenance verification gates:
- [x] **Gate 1 (Origin):** Valid `source_file` and non-negative `source_row_index`.
- [x] **Gate 2 (Cryptographic Lineage):** Immutable 64-character SHA-256 `provenance_hash`.
- [x] **Gate 3 (Temporal Traceability):** Decoupled timestamps satisfy $\text{effective} \le \text{recorded} \le \text{received} \le \text{available}$.
- [x] **Gate 4 (Dual Representation):** Both verbatim source string (`raw_value`, `raw_unit`) and standard metric float (`canonical_value`, `canonical_unit`) exist and match mathematically.
