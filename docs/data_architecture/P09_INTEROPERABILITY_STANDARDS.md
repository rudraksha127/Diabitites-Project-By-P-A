# MIND-DM: Healthcare Interoperability Standards Evaluation (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-008`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** Evaluation of HL7 FHIR, OMOP CDM, LOINC, SNOMED CT, RxNorm, and UCUM Standards  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Extends architectural interoperability decisions from [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md).

---

## 1. Executive Summary & Design Decision

To ensure long-term clinical utility and regulatory compatibility, the MIND-DM data architecture was benchmarked against the major international healthcare interoperability standards:
1. **HL7 FHIR (Release 4B / Release 5)**
2. **OMOP Common Data Model (OHDSI v5.4)**
3. **LOINC (Logical Observation Identifiers Names and Codes)**
4. **SNOMED CT (Systematized Nomenclature of Medicine)**
5. **RxNorm & WHO ATC (Pharmacological Terminologies)**
6. **UCUM (Unified Code for Units of Measure)**

### Core Architectural Decision
$$\mathbf{DIRECT\ ADOPTION\ OF\ STANDARD\ TERMINOLOGIES\ +\ INDEPENDENT\ CANONICAL\ SCHEMA\ WITH\ FHIR/OMOP\ ADAPTERS}$$

Rather than forcing complex nested FHIR JSON or relational OMOP structures directly into high-frequency machine learning sequence pipelines (which creates enormous compute and memory overhead for 127,982 CGM points), MIND-DM implements:
1. A **streamlined, typed canonical columnar event schema** optimized for ML and tensor construction.
2. Standard **LOINC, ATC, and UCUM coding** embedded natively in every canonical record.
3. Explicit **bidirectional export adapters** to HL7 FHIR and OMOP CDM for clinical decision-support interoperability.

---

## 2. Standards Evaluation Matrix

| Standard / Vocabulary | Governing Body | Target Domain | Version Evaluated | Utility in MIND-DM | Adoption Paradigm |
|---|---|---|---|---|---|
| **HL7 FHIR** | Health Level Seven Int. | Clinical Exchange & API | R4B / R5 | **High for API/Triage**; Poor for dense ML tensors | Export adapter for clinician dashboard alerts |
| **OMOP CDM** | OHDSI Network | Observational EHR Research | v5.4 | **High for Track B**; Awkward for 15-min CGM streaming | Relational schema alignment for Track B inpatient data |
| **LOINC** | Regenstrief Institute | Laboratory & Chemistry | v2.76 | **Critical for Lab Harmonization** | **Directly Adopted** for all laboratory chemistry entities |
| **WHO ATC** | World Health Organization | Drug Classification | 2024 Index | **Critical for Medication Regimens** | **Directly Adopted** for antidiabetic drug classes |
| **RxNorm** | US National Library of Med | Clinical Drugs | 2024 Monthly | **High for US Inpatient Data** | Directly mapped to UCI 130 medications |
| **UCUM** | Regenstrief / HL7 | Standardized Units | v2.1 | **Critical for Unit Safety** | **Directly Adopted** for all physiological and lab units |

---

## 3. Entity-to-Standards Mapping Table

| Canonical Entity | HL7 FHIR Resource Equivalent | OMOP CDM v5.4 Table Equivalent | Primary Terminology Standard |
|---|---|---|---|
| **`PatientRecord`** | `Patient` | `PERSON` | Internal Pseudonym (`MIND-PAT-...`) |
| **`CGMObservationRecord`** | `Observation` (category: `vital-signs`) | `MEASUREMENT` | LOINC `14745-4` / UCUM `mg/dL` |
| **`ClinicalObservationRecord`**| `Observation` (category: `laboratory`) | `MEASUREMENT` | LOINC (`4548-4`, `2345-7`) / UCUM |
| **`PrescriptionEvent`** | `MedicationRequest` | `DRUG_EXPOSURE` | WHO ATC (`A10...`) / RxNorm |
| **`MedicationAdministrationEvent`**| `MedicationAdministration` | `DRUG_EXPOSURE` | WHO ATC / RxNorm |
| **`RegimenChangeEvent`** | `MedicationStatement` | `DRUG_EXPOSURE` | RxNorm / Custom Status (`Up`, `Down`) |
| **`DiagnosisRecord`** | `Condition` | `CONDITION_OCCURRENCE` | ICD-9-CM / ICD-10-CM / SNOMED CT |
| **`EncounterRecord`** | `Encounter` | `VISIT_OCCURRENCE` | CMS UB-04 / SNOMED CT |
| **`DeviceSensorRecord`** | `Device` | `DEVICE_EXPOSURE` | GMDN / FDA UDI |
| **`OutcomeRecord`** | `RiskAssessment` / Custom Flag | `COHORT` / `OBSERVATION` | SNOMED CT / Clinical Consensus |
| **`ProvenanceRecord`** | `Provenance` | Custom Metadata Table | W3C PROV-DM / SHA-256 |

---

## 4. Controlled Terminology Code Reference

### 4.1 LOINC Laboratory Codes
- `4548-4`: *Hemoglobin A1c/Hemoglobin.total in Blood*
- `2345-7`: *Glucose [Mass/volume] in Serum or Plasma*
- `1558-6`: *Fasting glucose [Moles/volume] in Blood*
- `2160-0`: *Creatinine [Mass/volume] in Serum or Plasma*
- `33914-3`: *Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area]*
- `2093-3`: *Cholesterol [Mass/volume] in Serum or Plasma*
- `2571-8`: *Triglyceride [Mass/volume] in Serum or Plasma*

### 4.2 WHO ATC Diabetes Drug Codes
- `A10BA02`: *Metformin*
- `A10BB01`: *Glibenclamide (Glyburide)*
- `A10BB07`: *Glipizide*
- `A10BB12`: *Glimepiride*
- `A10BG02`: *Rosiglitazone*
- `A10BG03`: *Pioglitazone*
- `A10AB`: *Insulins and analogues for injection, fast-acting*
- `A10AC`: *Insulins and analogues for injection, intermediate-acting*
- `A10AE`: *Insulins and analogues for injection, long-acting*
