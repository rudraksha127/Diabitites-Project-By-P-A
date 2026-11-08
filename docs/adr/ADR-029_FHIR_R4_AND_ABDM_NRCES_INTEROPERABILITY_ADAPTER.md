# ADR-029: NRCeS NDHM FHIR R4 Interoperability Adapter and ABDM Milestone Bridge

**Status:** APPROVED  
**Date:** 2026-11-08  
**Context:** Prompt V2-P44 (Optional FHIR and ABDM Interoperability), Phase 6 (Application Foundation, QA & Pilot Launch)  
**Deciders:** Lead Systems Architect, Chief Medical Information Officer, Interoperability Lead, Compliance & Data Protection Officer  
**Cross-References:** ADR-002 (Non-Device CDS Boundaries), ADR-005 (5-Tier Medication Semantic Hierarchy), ADR-022 (Patient Registry & Longitudinal Timeline), ADR-023 (Medication Ledger & Controlled Imports), ADR-024 (Sovereign Topology), Decision **D-040**

---

## 1. Context and Problem Statement

To participate in India's Ayushman Bharat Digital Mission (ABDM) national health data ecosystem and facilitate standards-based data exchange with partner hospital information systems (HIS), laboratories, and EHRs, MIND-DM requires bidirectional interoperability conforming to the National Resource Centre for EHR Standards (NRCeS) NDHM FHIR R4 Implementation Guide (IG).

However, clinical safety, semantic precision, and statutory regulations impose critical constraints:
1. **Statutory Acceptance Gate (INV-ABDM-CERT):** *"Skip if no partner or conformance requirement; never claim ABDM certification from a mapping-only test."* Official ABDM certification requires formal NHA sandbox bridge testing and partner institutional MOUs. The system must declare its standing as `MAPPING_AND_CONFORMANCE_READY` while explicitly asserting `is_official_nha_certified = False`.
2. **Inviolable 5-Tier Medication Semantics:** Standard FHIR R4 `MedicationStatement` records what medication a patient is reported to take, but natively collapses clinical orders, dispensing, administration, and verified ingestion. In MIND-DM, prescription must never equal ingestion (`BR-MED-001`). This semantic distinction must be preserved across FHIR boundaries with the invariant `is_inferred_ingestion = False` carried in custom FHIR extensions.
3. **4-Tier Decoupled Timestamps:** FHIR exports must decouple biological specimen draw time (`effectiveDateTime`), laboratory sign-off time (`issued`), server ingestion time (`Provenance.recorded`), and query availability time (`available-time` extension) to prevent temporal leakage and preserve legal auditability.
4. **Sovereign Indian Cloud Mandate (ADR-024):** Zero AWS dependencies. Interoperability edge endpoints hosted on Cloudflare Pages/Workers, and adapter services hosted in Zoho Cloud sovereign Indian data centers (Chennai & Mumbai).
5. **Non-Device CDS Disclaimers:** All exported FHIR bundles, observation resources, and milestone responses must carry statutory disclaimers declaring non-device status under CDSCO MDR 2017 and US FDA 520(o).

---

## 2. Decision: Decision D-040

We formally adopt the **NRCeS FHIR R4 Adapter Engine and ABDM Milestone Bridge**:

### Component 1: Statutory Acceptance Gate & Non-Certification Guard
- Conformance status is strictly initialized to `MAPPING_AND_CONFORMANCE_READY`.
- `is_official_nha_certified` is fixed to `False`.
- All milestone responses and status endpoints display the statutory gate disclaimer:
  *"STATUTORY ACCEPTANCE GATE: Mappings and conformance tests verified against NRCeS schemas. Official ABDM Stage 1-3 certification requires formal NHA Sandbox Bridge testing and clinical partner MOU. Never claim ABDM certification from a mapping-only test."*

### Component 2: Standardized Clinical Vocabulary & Mapping Engine
- **Laboratory & Vitals Mapping (LOINC Standard):**
  - Hemoglobin A1c (HbA1c) $\to$ `4548-4` (`Hemoglobin A1c/Hemoglobin.total in Blood`)
  - Fasting Blood Sugar (FBS) $\to$ `1558-6` (`Fasting glucose [Mass/volume] in Blood`)
  - Postprandial Blood Sugar (PPBS) $\to$ `2839-9` (`Postprandial glucose [Mass/volume] in Blood`)
  - Random Blood Sugar (RBS) $\to$ `2339-0` (`Glucose [Mass/volume] in Blood`)
  - Systolic Blood Pressure $\to$ `8480-6` (`Systolic blood pressure`)
  - Diastolic Blood Pressure $\to$ `8462-4` (`Diastolic blood pressure`)
  - Body Weight $\to$ `29463-7` (`Body weight`)
  - Pulse Rate $\to$ `8867-4` (`Heart rate`)
- **Antidiabetic Medication Mapping (RxNorm & SNOMED CT):**
  - Metformin $\to$ RxNorm `6809` / SNOMED CT `372567009`
  - Empagliflozin $\to$ RxNorm `1545653` / SNOMED CT `703123005`
  - Dapagliflozin $\to$ RxNorm `1488564` / SNOMED CT `703121007`
  - Glimepiride $\to$ RxNorm `25789` / SNOMED CT `386965005`
  - Sitagliptin $\to$ RxNorm `593411` / SNOMED CT `423406005`
  - Insulin Glargine $\to$ RxNorm `274783` / SNOMED CT `411529004`
- **Units:** Unified Codes for Units of Measure (UCUM) (`%`, `mg/dL`, `mm[Hg]`, `kg`, `/min`).

### Component 3: 5-Tier Semantic Preservation & Decoupled Timestamps in FHIR R4
- **Preserving 5-Tier Hierarchy:**
  Custom extension `http://minddm.in/fhir/StructureDefinition/medication-evidence-tier` carries the tier (`1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`).
- **Anti-Prescription-as-Ingestion:**
  Custom extension `http://minddm.in/fhir/StructureDefinition/is-inferred-ingestion` is explicitly set to `False` across all exported MedicationStatements.
- **4-Tier Decoupled Timestamps:**
  - `effectiveDateTime`: Tier 1 biological specimen draw time.
  - `issued`: Tier 2 accredited laboratory sign-off time.
  - `Provenance.recorded`: Tier 3 server arrival / ingestion time.
  - `http://minddm.in/fhir/StructureDefinition/available-time`: Tier 4 query availability timestamp.
- **Original Source Preservation:**
  `http://minddm.in/fhir/StructureDefinition/original-raw-value` preserves the verbatim laboratory text (e.g. `"8.4 % (Bio-Rad D-10 HPLC, NABL)"`).

### Component 4: ABDM Milestones Simulation Engine
- **Milestone 1 (M1 - ABHA Authentication):** Format validator and sandbox KYC resolver for 14-digit ABHA numbers (`91-1234-5678-9012`) and `username@abdm` handles.
- **Milestone 2 (M2 - HIP Discovery & Linking):** Health Information Provider patient discovery resolving matching patients via SHA-256 hashed phone index and generating outpatient care contexts (`CC-T2DM-<UHID>`).
- **Milestone 3 (M3 - HIU Consent & Exchange):** Document bundle assembly (`OPConsultNote` document bundle) packaging Patient, Observations, MedicationStatements, and Provenance with SHA-256 cryptographic signatures.

### Component 5: Sovereign Indian Cloud Topology
- Decoupled 100% from AWS.
- Frontend: Hosted on Cloudflare Pages & Edge Workers.
- Backend: Hosted on Zoho Catalyst / Zoho Cloud Sovereign Data Centers (Chennai & Mumbai).
- Zero cross-border data transfer complying with DPDP Act 2023.

---

## 3. Consequences and Verification

### Positive Consequences
- Guarantees standards-based longitudinal data exchange with external Indian healthcare systems.
- Strictly upholds clinical semantic integrity: no external system can misinterpret a prescribed medication as ingested.
- Transparently alerts all stakeholders of non-certification status until formal NHA testing is executed.
- Verified by 10 pytest integration tests and 6 vitest frontend tests.

### Neutral / Trade-offs
- Custom extensions are required to carry 5-tier medication evidence and raw lab provenance since standard FHIR R4 base profiles omit these fields.
- Official NHA Sandbox Bridge testing remains pending external pilot partner onboarding.
