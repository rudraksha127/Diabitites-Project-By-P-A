# V2-P44: NRCeS NDHM FHIR R4 Interoperability & ABDM Bridge Specification

**Document Version:** 1.0.0  
**Phase:** Phase 6 — Application Foundation, QA & Pilot Launch  
**Stage:** Stage 45 of 49  
**Decision Reference:** ADR-029 (Decision **D-040**)  
**Statutory Acceptance Gate:** Gate INV-ABDM-CERT (*"Skip if no partner or conformance requirement; never claim ABDM certification from a mapping-only test"*)

---

## 1. Architectural Scope & Overview

The MIND-DM Interoperability Module provides a bidirectional integration layer aligning internal longitudinal diabetes electronic health records with India's Ayushman Bharat Digital Mission (ABDM) and the National Resource Centre for EHR Standards (NRCeS) NDHM FHIR R4 Implementation Guide v0.1.0.

### Key Capabilities
1. **NRCeS Profile Conformance Engine:** Validates and exports Patient, Observation, MedicationStatement, Provenance, and Document Bundle resources.
2. **Clinical Terminology Harmonization:** Maps LOINC codes for laboratory vitals, RxNorm and SNOMED CT for antidiabetic medications, and UCUM for measurement units.
3. **5-Tier Medication Semantic Preservation:** Enforces the invariant `is_inferred_ingestion = False` across all exported MedicationStatements via custom FHIR extensions.
4. **4-Tier Decoupled Timestamps:** Decouples biological draw time (`effectiveDateTime`), laboratory sign-off time (`issued`), server ingestion time (`Provenance.recorded`), and query visibility time (`available-time` extension).
5. **ABDM Milestones M1, M2, and M3 Simulation Gateway:** Simulates ABHA number/address verification (M1), Health Information Provider patient discovery and care context generation (M2), and Health Information User consent-gated document transfer (M3).
6. **Sovereign Indian Cloud Architecture:** 100% decoupled from AWS; edge routing via Cloudflare Pages & CDN, backend services hosted on Zoho Catalyst / Zoho Cloud sovereign Indian data centers (Chennai & Mumbai).

---

## 2. Resource Mapping Specification

### 2.1 NRCeS NDHM Patient Profile
- **Profile URL:** `https://nrces.in/ndhm/fhir/r4/StructureDefinition/Patient`
- **Identifier Systems:**
  - UHID: `https://healthid.ndhm.gov.in/uhid` (Medical Record Number `MR`)
  - ABHA ID / Address: `https://healthid.ndhm.gov.in` (`NDHM_PATIENT_ID`)
- **Demographics:** Full name (`name[0].text`, split into `given` and `family`), masked mobile phone (`telecom[0].value`), biological sex mapped to FHIR administrative gender (`male`, `female`, `other`, `unknown`), and year of birth (`birthDate`).

### 2.2 NRCeS NDHM Observation Profile
- **Profile URL:** `https://nrces.in/ndhm/fhir/r4/StructureDefinition/Observation`
- **LOINC Terminology Mappings:**
  - HbA1c: `4548-4` (`Hemoglobin A1c/Hemoglobin.total in Blood`, UCUM: `%`)
  - Fasting Glucose: `1558-6` (`Fasting glucose [Mass/volume] in Blood`, UCUM: `mg/dL`)
  - Postprandial Glucose: `2839-9` (`Postprandial glucose [Mass/volume] in Blood`, UCUM: `mg/dL`)
  - Random Blood Sugar: `2339-0` (`Glucose [Mass/volume] in Blood`, UCUM: `mg/dL`)
  - Systolic BP: `8480-6` (`Systolic blood pressure`, UCUM: `mm[Hg]`)
  - Diastolic BP: `8462-4` (`Diastolic blood pressure`, UCUM: `mm[Hg]`)
- **Decoupled Timestamps:**
  - `effectiveDateTime`: Specimen collection / draw time (Tier 1).
  - `issued`: Laboratory technical and medical director sign-off time (Tier 2).
- **Preserved Provenance Extensions:**
  - `http://minddm.in/fhir/StructureDefinition/source-lab-name`: Accredited testing facility name (e.g. NABL certified lab).
  - `http://minddm.in/fhir/StructureDefinition/original-raw-value`: Original unparsed laboratory report string.
  - `http://minddm.in/fhir/StructureDefinition/non-device-disclaimer`: Permanent statutory non-device notice.

### 2.3 NRCeS NDHM MedicationStatement Profile
- **Profile URL:** `https://nrces.in/ndhm/fhir/r4/StructureDefinition/MedicationStatement`
- **Antidiabetic Terminology Mappings:**
  - Metformin: RxNorm `6809`, SNOMED CT `372567009`
  - Empagliflozin: RxNorm `1545653`, SNOMED CT `703123005`
  - Dapagliflozin: RxNorm `1488564`, SNOMED CT `703121007`
  - Glimepiride: RxNorm `25789`, SNOMED CT `386965005`
  - Sitagliptin: RxNorm `593411`, SNOMED CT `423406005`
  - Insulin Glargine: RxNorm `274783`, SNOMED CT `411529004`
- **5-Tier Semantic Invariant Extension:**
  - `http://minddm.in/fhir/StructureDefinition/is-inferred-ingestion`: Strictly `Boolean = False`.
  - `http://minddm.in/fhir/StructureDefinition/medication-evidence-tier`: Carries evidence tier (`1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`).

### 2.4 NRCeS NDHM Document Bundle & Provenance
- **Profile URL:** `https://nrces.in/ndhm/fhir/r4/StructureDefinition/Bundle`
- **Bundle Type:** `document` (OPConsultNote document bundle).
- **Provenance Profile:** `https://nrces.in/ndhm/fhir/r4/StructureDefinition/Provenance`
- **Cryptographic Signoff:** Embedded SHA-256 digest of patient timeline and medication ledger signed by the treating Registered Medical Practitioner.

---

## 3. ABDM Gateway REST API Endpoints

| Method | Endpoint | Description | Auth Roles |
|---|---|---|---|
| `GET` | `/api/v1/interop/abdm/status` | Milestone readiness & statutory non-certification disclaimer | All Authenticated |
| `GET` | `/api/v1/interop/fhir/patient/{id}` | Export patient demographic resource (NRCeS FHIR R4) | Clinician, Admin, Patient (Self) |
| `GET` | `/api/v1/interop/fhir/patient/{id}/bundle` | Export longitudinal history document bundle | Clinician, Admin, Patient (Self) |
| `POST` | `/api/v1/interop/fhir/validate` | Validate resource against NRCeS NDHM profiles | Clinician, Admin |
| `POST` | `/api/v1/interop/abdm/m1/verify-abha` | Milestone 1 ABHA ID & KYC verification simulator | Clinician, Admin, Coordinator |
| `POST` | `/api/v1/interop/abdm/m2/hip/discover` | Milestone 2 HIP patient discovery & care context linking | Clinician, Admin |

---

## 4. Statutory Acceptance Gates & Verification Evidence

1. **INV-ABDM-CERT Non-Certification Gate:**
   - Assertion: `is_official_nha_certified == False` and `conformance_status == "MAPPING_AND_CONFORMANCE_READY"`.
   - Verified by `test_abdm_status_and_non_certification_gate`.
2. **Medication Semantic Integrity:**
   - Invariant: `is_inferred_ingestion == False` carried through all FHIR statements.
   - Verified by `test_export_medication_statement_5tier_semantics`.
3. **4-Tier Decoupled Timestamps:**
   - Invariant: `effectiveDateTime != issued`.
   - Verified by `test_export_observation_loinc_and_timestamp_decoupling`.
4. **Non-Causal Vocabulary Screening:**
   - Invariant: Zero causal assertions in interop narratives.
   - Verified by `test_non_causal_vocabulary_contract`.

---

## 5. Test Coverage Metrics

- **Backend Integration Tests:** 10 tests in `tests/interop/test_v2_p44_fhir_abdm_interop.py` (10/10 PASS).
- **Repository Python Tests:** 610/610 PASS (zero failures).
- **Frontend Vitest Tests:** 6 tests in `frontend/src/tests/AbdmFhirConsole.test.tsx` (6/6 PASS).
- **Repository Frontend Tests:** 37/37 PASS.
- **Frontend Production Build:** `tsc && vite build` completed in 2.38s with zero errors.
