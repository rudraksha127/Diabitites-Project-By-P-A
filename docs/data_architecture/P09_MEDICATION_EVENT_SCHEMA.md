# MIND-DM: Medication Event Architecture & Pharmacotherapy Schema (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-005`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** Pharmacotherapy Event Model, Clinical Semantics & Anti-Conflation Invariants  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Implements core research pillars from [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) and [P06_CANONICAL_VARIABLE_MAPPING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_CANONICAL_VARIABLE_MAPPING.md).

---

## 1. Executive Rationale & Clinical Semantics

The "Medication-Aware" component of **MIND-DM** represents a central scientific innovation. In typical observational healthcare datasets, medication information is frequently corrupted by naive conflation of distinct clinical actions:
- A physician **prescribes** a medication.
- A pharmacy **dispenses** the drug.
- A patient **takes** (or neglects to take) the tablet.
- A hospital nurse **administers** an intravenous or subcutaneous dose.
- A clinician **titrates** or alters the regimen.

Treating these distinct actions as interchangeable leads to severe confounding, immortal time bias, and invalid causal inferences. MIND-DM introduces an architecture with **6 explicitly isolated medication event entities**.

---

## 2. The Six Medication Event Entities

```
MEDICATION EVENT TAXONOMY:
┌────────────────────────────────────────────────────────────────────────┐
│ CLINICAL PHARMACOTHERAPY LIFECYCLE                                     │
├───────────────────────────────┬────────────────────────────────────────┤
│ Entity Name                   │ Real-World Action & Data Source        │
├───────────────────────────────┼────────────────────────────────────────┤
│ 1. PrescriptionEvent          │ Physician order written in EHR         │
│ 2. MedicationAdministrationEvent│ Bedside injection or logged dose intake│
│ 3. MedicationDispensingEvent  │ Pharmacy fulfillment / insurance claim │
│ 4. RefillEvent                │ Prescription refill sequence           │
│ 5. AdherenceEvidenceEvent     │ Calculated adherence (PDC, MPR)        │
│ 6. RegimenChangeEvent         │ Inpatient titration (Up, Down, Steady) │
└───────────────────────────────┴────────────────────────────────────────┘
```

### 2.1 `PrescriptionEvent`
Represents the intention and legal order of a licensed prescriber:
- Fields: `medication_concept`, `active_ingredient`, `drug_class`, `atc_code`, `prescribed_dose`, `dose_unit`, `route`, `frequency`, `prescribing_source`.
- *Clinical Rule*: Does **not** prove the patient ever acquired or consumed the medication.

### 2.2 `MedicationAdministrationEvent`
Represents confirmed, timestamped physical delivery of a pharmaceutical agent:
- Fields: `medication_concept`, `administered_dose`, `dose_unit`, `route`, `administration_site`, `administered_by` (`NURSE_BEDSIDE`, `PATIENT_SELF`, `CSII_PUMP`).
- *Acquired Usage*: Captures subcutaneous insulin injections and CSII pump boluses in Shanghai T1D/T2D cohorts.

### 2.3 `MedicationDispensingEvent`
Represents transactional pharmacy fulfillment:
- Fields: `medication_concept`, `dispensed_quantity`, `days_supply`, `ndc_code`, `pharmacy_identifier`.
- *Clinical Rule*: Proves the patient possessed the drug, but does not prove physiological ingestion.

### 2.4 `RefillEvent`
Represents recurring longitudinal pharmacy refills:
- Fields: `medication_concept`, `refill_number`, `days_since_prior_refill`.

### 2.5 `AdherenceEvidenceEvent`
Represents formal mathematical adherence calculations across an observation window:
- Fields: `medication_concept`, `adherence_metric_name` (`PDC`, `MPR`), `adherence_value` ($0.0 \le \text{PDC} \le 1.0$), `surveillance_window_days`.
- *Mandatory Rule*: Adherence is **never inferred automatically** in datasets that lack pharmacy refill dates (e.g. UCI 130).

### 2.6 `RegimenChangeEvent`
Represents alterations made to a patient's therapeutic regimen during an encounter:
- Fields: `medication_concept`, `change_type` (`INITIATION`, `DISCONTINUATION`, `DOSE_INCREASE`, `DOSE_DECREASE`, `MAINTAINED_STEADY`), `prior_status`, `new_status`, `clinical_rationale`.
- *Acquired Usage*: Maps the 23 antidiabetic agents in UCI 130 (`change == 'Ch'`, 46.2% of encounters).

---

## 3. Five Mandatory Pharmacological Invariants

All feature pipelines, data transformations, and machine learning models in MIND-DM must adhere strictly to these principles:

1. **A Prescription Does Not Establish Consumption**:
   - The presence of an active prescription order in an EHR cannot be used as ground truth that the drug was active in the patient's bloodstream at time $t$.
2. **Dispensing Does Not Establish Ingestion**:
   - A dispensed pharmacy claim proves possession, not physiological compliance.
3. **Missing Medication Records Do Not Establish Absence of Treatment**:
   - If an outpatient dataset contains no insulin records, the model must not assume the patient was unmedicated; the patient may have filled prescriptions outside the reporting health system.
4. **Planned Treatment Is Distinct From Actual Administration**:
   - In inpatient settings, orders may be held due to acute hypoglycemia or impending surgery.
5. **Observed Treatment Response Is Not Causal Effectiveness**:
   - Patients receiving intensified insulin regimens often exhibit worse glycemic control due to severe underlying disease (confounding by indication).
