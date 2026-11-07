# MIND-DM: Data Lineage, Cryptographic Provenance & Temporal Invariants
## Stage V2-P18 — Ingestion and Canonical Event Pipeline Specification

**Document Identifier:** `MIND-SPEC-P18-PROV-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, ISO/IEEE 11073  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Core Architectural Invariants

The **MIND-DM Canonical Event Pipeline** bridges heterogeneous source datasets (Shanghai CGM telemetry, UCI 130 inpatient encounters, and Indian outpatient EMR tables) into a unified, cryptographically verifiable longitudinal clinical event store.

Four non-negotiable architectural invariants govern all data transitions:
1. **Cryptographic Lineage:** Every committed clinical event possesses an immutable SHA-256 provenance hash linking it directly to its originating source file, batch ID, and source row index.
2. **Decoupled 4-Tier Timestamps:** Enforces strict temporal ordering to prevent lookahead data leakage in retrospective AI experiments and prospective clinician CDS.
3. **5-Tier Medication Semantic Hierarchy:** Rigorously preserves the boundary between what was prescribed, dispensed, administered, self-reported, and digitally verified.
4. **Dual Representation:** Preserves the verbatim source assay string and original unit alongside standardized metric numbers and UCUM units.

---

## 2. End-to-End Lineage Flow

```mermaid
flowchart LR
    subgraph Raw_Layer ["Raw Source Files (data/raw/)"]
        S1["Shanghai CGM (Excel/CSV)"]
        S2["UCI 130 Encounters (CSV)"]
        S3["Synthetic Indian Outpatient (Parquet)"]
    end

    subgraph Adapter_Layer ["Ingestion Adapters"]
        A1["CGMAdapter"]
        A2["EHRAdapter"]
    end

    subgraph Pipeline_Layer ["Canonical Event Pipeline"]
        P1["Idempotency Filter (SHA-256)"]
        P2["Biological Bounds & Format Validator"]
        P3["Decoupled Timestamp Normalizer"]
        P4["Unit Harmonizer & Terminology Mapper"]
    end

    subgraph Destination_Layer ["Committed Canonical Registry"]
        D1["CanonicalObservation Store"]
        D2["CanonicalMedication Store"]
        D3["Quarantine Store (Reason Coded)"]
    end

    S1 --> A1
    S2 --> A2
    S3 --> A2
    A1 & A2 --> P1
    P1 --> P2
    P2 -- Pass --> P3
    P3 --> P4
    P4 --> D1 & D2
    P2 -- Fail --> D3
```

---

## 3. Decoupled 4-Tier Timestamps Model

In clinical informatics, timestamps frequently represent radically different moments in time. Failing to decouple them creates artificial time-travel leakage where retrospective models train on laboratory results that clinicians did not actually have access to at the time of consultation.

MIND-DM enforces four distinct temporal dimensions:

$$\text{effective\_time} \le \text{recorded\_time} \le \text{received\_time} \le \text{available\_time}$$

| Timestamp Dimension | Definition | Clinical & Operational Reality | Pipeline Enforcement |
|:---|:---|:---|:---|
| **1. `effective_time`** | Moment when physiological event occurred or specimen was drawn. | Interstitial glucose reading, venipuncture time, or patient ingestion. | Anchors clinical time-series features. |
| **2. `recorded_time`** | Moment when record was entered into the local clinic/EHR/sensor system. | Nurse documentation time, lab analyzer machine completion timestamp. | Captures source charting delays. |
| **3. `received_time`** | Moment when payload reached MIND-DM ingestion gateway. | HTTP POST arrival or bulk CSV upload timestamp. | Gateway audit trail under DPDP Act. |
| **4. `available_time`** | Moment when normalized data was validated and made available for display/inference. | Gateway processing latency ($\approx +10\text{ms}$). | Strict cutoff for model inference; prevents feature leakage. |

---

## 4. 5-Tier Medication Semantic Hierarchy (ADR-005)

A frequent flaw in clinical machine learning models is treating an outpatient prescription order as evidence that the patient swallowed the pill. MIND-DM prohibits this conflation by enforcing five discrete semantic tiers:

```
[Tier 1: PRESCRIPTION]  --> Documented physician order (e.g. Rx: Metformin 500mg BID)
         |
         v
[Tier 2: DISPENSING]    --> Pharmacy fulfillment / claims adjudication (PDC calculation baseline)
         |
         v
[Tier 3: ADMINISTRATION] --> Clinician / nurse bedside injection / verified institutional dose
         |
         v
[Tier 4: SELF-REPORT]   --> Patient recall, pill diary, or survey response
         |
         v
[Tier 5: VERIFIED_INGESTION] --> Digital smart-cap / ingestible sensor telemetry (Ground Truth)
```

**Clinical Safety Rule:** Outpatient EHR orders are categorized as `TIER_1_PRESCRIPTION`. Models predicting glycemic deterioration must account for medication tier uncertainty rather than hallucinating 100% adherence.

---

## 5. Dual Representation Invariant

To satisfy clinical auditability and defend against rounding or unit interpretation errors:
- **Verbatim Raw Strings:** Always preserved in `raw_value` and `raw_unit` (e.g. `"10.0"`, `"mmol/L"`, `"<0.1"`, `"Hemolyzed"`).
- **Harmonized Metric Floats:** Stored in `canonical_value` and `canonical_unit` (e.g. `180.18`, `"mg/dL"`).
- **Traceability:** Clinicians inspecting CDS alerts can view the original laboratory slip values directly on the user interface.

---

## 6. Atomic Batch Transactions and Rollback Guarantees

Bulk clinical ingestion is susceptible to network interruptions, power failure, or corrupt records mid-stream. To maintain relational and temporal integrity:
1. **Staging Buffer:** All records in an ingestion batch are processed into isolated in-memory staging buffers.
2. **All-or-Nothing Commit:** The batch is only committed to the persistent canonical store if all validation steps complete without unhandled pipeline exceptions.
3. **Explicit Rollback (`rollback_batch`):** If a batch requires retraction due to an upstream clinic alert (e.g. sample swap at lab), invoking rollback atomically purges all observations, medications, and quarantine entries associated with that `batch_id`.
