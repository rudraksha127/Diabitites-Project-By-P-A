# MIND-DM: Clinical Interoperability, FHIR & ABDM Integration (DOC-11)

**Healthcare Standards:** HL7 FHIR Release 4 (R4), US Core Implementation Guide, and India ABDM 2.0  
**Error Standard:** RFC 7807 Problem Details for HTTP APIs  
**Authentication:** OAuth 2.0 with JWT Bearer Tokens, Role-Based Access Control (RBAC), and mTLS  
**Implementation Modules:** `backend/src/mind_dm/interop/`, `backend/src/mind_dm/api/`  

---

## 1. HL7 FHIR R4 Resource Mapping

To integrate seamlessly with enterprise Electronic Health Record (EHR) systems (such as Epic, Cerner) and national health exchanges, MIND-DM translates internal models into canonical **HL7 FHIR R4** resources:

```mermaid
flowchart LR
    subgraph MIND_DM_DATA["MIND-DM Internal Schemas"]
        P["Patient Entity"]
        G["Glucose Reading / CGM"]
        M["Medication Event"]
        R["Risk Engine Output"]
    end

    subgraph FHIR_R4["HL7 FHIR R4 Canonical Resources"]
        F1["FHIR Patient"]
        F2["FHIR Observation\n(LOINC: 14745-4 / 4548-4)"]
        F3["FHIR MedicationRequest / MedicationDispense\n(RxNorm / ATC)"]
        F4["FHIR RiskAssessment"]
    end

    P --> F1
    G --> F2
    M --> F3
    R --> F4
```

### Table 1: FHIR R4 Mapping Specification

| Internal Data Entity | Target FHIR R4 Resource | Standard Coding System | Code Identifier & Description |
|:---|:---|:---|:---|
| **Patient Profile** | `Patient` | ABDM / National ID | `system: "https://healthid.abdm.gov.in"` |
| **CGM Glucose** | `Observation` | LOINC | `14745-4` (Glucose [Mass/volume] in Interstitial fluid) |
| **Venous $\text{HbA}_{1\text{c}}$** | `Observation` | LOINC | `4548-4` (Hemoglobin A1c/Hemoglobin.total in Blood) |
| **Prescription Event** | `MedicationRequest` | WHO ATC / RxNorm | ATC: `A10BA02` (Metformin), `A10BK01` (Dapagliflozin) |
| **Dispensing Claim** | `MedicationDispense`| WHO ATC / RxNorm | Converted with `status: completed` and quantity |
| **T2DM Diagnosis** | `Condition` | ICD-10-CM / SNOMED CT | ICD-10: `E11.9` (Type 2 diabetes mellitus without complications) |
| **Predicted Risk Score**| `RiskAssessment` | LOINC / SNOMED CT | SNOMED: `709010008` (Assessment of risk of condition) |

---

## 2. Ayushman Bharat Digital Mission (ABDM) Gateway

For deployment in India, MIND-DM is engineered to comply with the three core milestones of the **Ayushman Bharat Digital Mission (ABDM)**:

```mermaid
sequenceDiagram
    participant P as Patient (ABHA App)
    participant CM as ABDM Consent Manager
    participant MDM as MIND-DM (HIU / HIP)
    participant LIS as Hospital LIS / EHR (HIP)

    Note over MDM,CM: Milestone 1: ABHA Registration & Authentication
    MDM->>CM: Verify ABHA Address (e.g., patient@abdm)
    CM-->>MDM: ABHA Profile & Verified Public Key

    Note over MDM,CM: Milestone 2 & 3: Consent Artifact & Data Exchange
    MDM->>CM: Request Data Consent (HI Type: DiagnosticReport, Meds)
    CM->>P: Push Notification: Approve Consent Request?
    P-->>CM: Approves Consent with PIN
    CM-->>MDM: Emits Signed Consent Artifact
    MDM->>LIS: Request Encrypted Health Data (Consent Artifact + ECDH Key)
    LIS-->>MDM: Transfers Encrypted FHIR Bundle
    MDM->>MDM: Decrypts with Private Key & Normalizes to Canonical Ledger
```

- **Milestone 1 (M1):** Creation, validation, and resolution of 14-digit ABHA numbers and ABHA addresses.
- **Milestone 2 (HIP - Health Information Provider):** Discovering patient records, linking encounters, and serializing clinical data into signed FHIR bundles.
- **Milestone 3 (HIU - Health Information User):** Initiating structured electronic consent requests, verifying cryptographic consent artifacts, and decrypting clinical records via Diffie-Hellman (ECDH curve25519) key exchange.

---

## 3. Core API Endpoint Catalog (`/api/v1/`)

The FastAPI service exposes a RESTful interface documented via OpenAPI 3.1:

| Method | Endpoint Route | Request Payload / Params | Response Object | Description |
|:---:|:---|:---|:---|:---|
| `GET` | `/api/v1/patients/{id}` | Path: `id: UUID` | `PatientProfileResponse` | Retrieves demographics, active regimens, and high-level glycemic metrics. |
| `GET` | `/api/v1/patients/{id}/timeline`| Query: `start_date`, `end_date` | `LongitudinalTimelineResponse` | Streams unified chronological sequence of CGM, labs, and medications. |
| `POST`| `/api/v1/inference/risk` | Body: `RiskInferenceRequest` | `RiskPredictionResponse` | Evaluates 60m hypo, 30d readmit, with 90% conformal intervals and DQI. |
| `GET` | `/api/v1/medications/{id}/ledger`| Path: `id: UUID` | `MedicationLedgerResponse` | Returns evidence-graded active medication intervals, MPR, and PDC. |
| `GET` | `/api/v1/medications/{id}/response`| Query: `drug_class`, `event_date`| `MedicationResponseResponse` | Computes pre/post $[-90\text{d}, +90\text{d}]$ trajectory shift and delta metrics. |
| `POST`| `/api/v1/interop/fhir/bundle` | Body: `FHIRBundleJSON` | `IngestSummaryResponse` | Ingests external HL7 FHIR R4 bundle, cleanses PII, routes to canonical store. |

---

## 4. RFC 7807 Standardized Error Taxonomy

All API error responses strictly conform to **RFC 7807 (Problem Details for HTTP APIs)**, preventing ambiguous 500 crashes and providing actionable debugging information:

```json
{
  "type": "https://mind-dm.org/errors/insufficient-data-quality",
  "title": "Insufficient Data Quality for Prediction",
  "status": 422,
  "detail": "Data Quality Index (DQI: 0.52) is below minimum clinical validity threshold (0.60). High sensor noise ratio (0.42) detected.",
  "instance": "/api/v1/inference/risk/pat_892b1",
  "invalid_params": [
    {
      "name": "cgm_stream",
      "reason": "Excessive missingness in 3-hour lookback window (62% null)"
    }
  ],
  "is_diagnostic": false,
  "timestamp": "2026-11-18T16:42:00Z"
}
```
