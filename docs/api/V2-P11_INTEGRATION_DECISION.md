# MIND-DM — Integration Architecture & Sequencing Decision

**Document Identifier:** `V2-P11-DEC-01`  
**Decision Reference:** ADR-010 / Follows Decision Register D-016  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Context

A critical strategic risk in Indian digital health deployment is premature over-engineering of interoperability adapters prior to establishing operational workflows with clinical partners. While standards like **HL7 FHIR R4** and the **Ayushman Bharat Digital Mission (ABDM)** ecosystem are foundational to long-term national health infrastructure, field research and clinical partnership discovery (V2-P04, V2-P05) reveal that typical Tier-1/Tier-2 Indian outpatient diabetes clinics operate primarily on:
1. Ad-hoc desktop clinic management software or proprietary localized SQL databases without standard FHIR APIs.
2. WhatsApp exports, lab PDF attachments, and physical paper prescription slips.
3. Structured or semi-structured Microsoft Excel / CSV spreadsheets maintained by care coordinators for longitudinal patient tracking.

Attempting to enforce direct EMR API integration or full ABDM Milestone 1–3 integration at initial MVP pilot launch creates severe adoption friction, costly sandbox certification delays, and integration fragility.

---

## 2. Evaluation Matrix: Ingestion Approaches

| Dimension | Option A: Structured File Ingestion (CSV / XLSX) | Option B: Direct EMR / Clinic System APIs | Option C: HL7 FHIR R4 & ABDM Gateway (M1/M2/M3) |
|:---|:---|:---|:---|
| **Partner Technical Readiness** | **High (100% of clinics can export or maintain spreadsheets)** | Low (requires custom bespoke connectors per vendor) | Low-to-Medium (clinics rarely have active ABDM Bridges configured) |
| **Development & Maintenance Effort** | **Low-to-Medium (Pydantic validation, atomic rollback)** | High (dozens of custom REST/SOAP vendor adapters) | Very High (NHA sandbox certification, PKI, consent manager) |
| **Data Quality & Traceability** | High (Batch upload provenance, checksums, rollback) | Medium (EMR schemas vary wildly in unit and timestamp semantics) | Very High (Standardized resource profiles and coding systems) |
| **Time to Pilot Deployment** | **Immediate (Weeks)** | Prolonged (Months per clinic) | Gated (6+ months certification & compliance audit) |
| **Regulatory & Compliance Burden** | Standard DPDP Act 2023 compliance | B2B Data Processing Agreements per clinic | Extensive NHA ABDM compliance, periodic re-audits |

---

## 3. The Sequenced Decision

### Phase 1 (MVP & Early Pilot — Current Scope): File-First Integration
- **Primary Mechanism:** Multi-format file ingestion engine supporting:
  - Strict CSV schemas (`patient_demographics.csv`, `lab_observations.csv`, `medication_events.csv`).
  - Standardized Excel workbook (`MIND_DM_Clinical_Batch_Template_v1.xlsx`) with embedded validation rules and dropdowns.
- **Secondary Mechanism:** Web UI manual data entry forms with real-time biological bounds checking and duplicate resolution.
- **Integrity Guarantee:** Every ingested row retains full lineage (`batch_id`, raw filename, SHA-256 hash, uploaded-by, uploaded-at) and can be rolled back atomically without leaving orphan records.

### Phase 2 (Clinical Scalability — Target Q2 2027): Direct Partner Connectors
- Webhook and REST API ingestion endpoints (`/api/v1/ingestion/webhooks/{source}`) for authorized partner clinic management systems.
- Shared HMAC-SHA256 signature verification and dedicated API tokens per partner clinic tenant.
- Adapter translation layer mapping partner proprietary schemas into MIND-DM Canonical Data Architecture (CDA).

### Phase 3 (Ecosystem Integration — Target Q4 2027): FHIR R4 & ABDM Gateway
- **FHIR R4 Adapter:** Expose standard FHIR endpoints (`/fhir/Patient`, `/fhir/Observation`, `/fhir/MedicationStatement`) mapped to internal Postgres tables.
- **ABDM Compliance:**
  - **Milestone 1 (M1):** ABHA creation, verification, and linkage to patient records.
  - **Milestone 2 (M2):** Health Information Provider (HIP) capabilities to discover and share records via the ABDM Consent Manager.
  - **Milestone 3 (M3):** Health Information User (HIU) capabilities to view consented records from external providers.

---

## 4. Architectural Abstraction: The Ingestion Pipeline

To ensure that prioritizing CSV/XLSX does not create architectural debt when moving to FHIR or ABDM, all ingestion flows terminate at a common internal interface:

```
+---------------------------------------------------------------------------------+
|                                 Ingestion Sources                               |
|   +-----------------------+   +----------------------+   +------------------+   |
|   | CSV / XLSX Uploads    |   | Partner REST/Webhook |   | FHIR / ABDM HIP  |   |
|   | (Phase 1 - Active)    |   | (Phase 2 - Planned)  |   | (Phase 3 - Road) |   |
+---+-----------+-----------+---+----------+-----------+---+--------+---------+---+
                |                          |                        |
                +--------------------------+------------------------+
                                           |
                                           v
               +-------------------------------------------------------+
               |        Canonical Ingestion Normalizer Interface       |
               |                                                       |
               |  - Unit Harmonization (mg/dL <-> mmol/L)              |
               |  - 4-Tier Timestamp Resolution (recorded, effective)  |
               |  - 5-Tier Medication Semantic Classification          |
               |  - Biological Plausibility Checks                     |
               |  - SHA-256 Checksumming & Batch Audit Lineage         |
               +---------------------------+---------------------------+
                                           |
                                           v
               +-------------------------------------------------------+
               |        PostgreSQL Persistence (RLS Protected)         |
               +-------------------------------------------------------+
```

---

## 5. Risk Assessment & Mitigations

1. **Risk:** Manual CSV entry error by clinic data entry staff.
   - *Mitigation:* Strict schema validation on upload. Rejection of entire batch if row error rate > 5%; detailed row-by-row error report generated in seconds; staging table preview prior to final commit.
2. **Risk:** Clinic reluctance to prepare CSV files manually.
   - *Mitigation:* Pre-formatted Excel templates provided with embedded Excel validation macros; support for auto-parsing standard lab test formats; single-patient rapid UI entry for acute visits.
3. **Risk:** Future rework when ABDM becomes mandatory for clinics.
   - *Mitigation:* Internal canonical schema is aligned 1:1 with FHIR R4 profiles (e.g. LOINC codes for HbA1c `4548-4`, glucose `2339-0`, RxNorm/SNOMED CT for antidiabetics), guaranteeing zero schema rewrite when bridging to ABDM.
