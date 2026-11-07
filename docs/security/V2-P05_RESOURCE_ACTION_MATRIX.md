# MIND-DM — Resource & Action Authorization Matrix

**Document Identifier:** `V2-P05-RES-01`  
**Security Standard:** POSIX/NIST Granular Permission Mapping  
**Access Legend:**  
- **C** = Create  
- **R** = Read / View  
- **U** = Update / Edit  
- **D** = Delete / Purge  
- **S** = Clinical Sign-Off / Finalize  
- **B** = Batch Rollback  
- **E** = Export / Download  
- **X** = Execute / Run Inference  
- **—** = Denied (No Access)  

---

## 1. Matrix by Resource and Role

| Resource Category | Resource Entity | Clinic Admin (`ADM`) | Clinician RMP (`RMP`) | Care Coordinator (`CRD`) | Patient Viewer (`PAT`) | Research Steward (`RES`) | Platform Operator (`OPS`) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Identity & Tenant** | `TenantProfile` | C, R, U | R | R | — | — | R, U (Infra) |
| | `UserMembership` | C, R, U, D | R | R | — | — | — |
| | `TenantAuditLog` | R, E | — | — | — | — | R (Audited) |
| **Patient Core** | `PatientDemographics` | R (Demog) | C, R, U | C, R, U | R (Own) | — (De-id only) | — |
| | `PatientConsent` | R | R | C, R | R, U (Own) | — | — |
| | `DuplicateCandidate` | R | R, U (Merge) | R | — | — | — |
| **Clinical Records** | `ClinicalObservation` | — | C, R, U | C, R | R (Own) | R (De-id only) | — |
| | `MedicationEvent` | — | C, R, U | C, R (Intake) | R (Own) | R (De-id only) | — |
| | `TimelineView` | — | R | R (Vitals) | R (Own) | — | — |
| | `EncounterNote` | — | C, R, S | R (Summary) | R (Patient copy)| — | — |
| | `SignedEncounter` | — | R (Immutable) | — | R | — | — |
| **Data Platform** | `ImportBatch` | R | R | C, R, B | — | — | — |
| | `QuarantinedRecord` | — | R | C, R, U | — | — | — |
| | `ProvenanceLink` | — | R | R | — | R (Research) | — |
| **Decision Support** | `CDSRiskCard` (Assistive) | — | R (Gated) | — | — | — | — |
| | `ShadowModeLog` | — | — | — | — | R | R (Telemetry) |
| **Research & ML** | `DeIdentifiedCohort` | — | — | — | — | C, R, E | — |
| | `ModelArtifact` | — | — | — | — | C, R, X | R (Deployment) |
| | `OptunaStudy` | — | — | — | — | C, R, X | — |

---

## 2. Invariant Action Restrictions (Non-Negotiable Guardrails)

1. **Signed Note Immutability:** Once an `EncounterNote` is executed with action `S` (Sign-Off by an RMP), its status transitions to `SignedEncounter`. Actions `U` (Update) and `D` (Delete) are **permanently disabled for all roles including System Administrator**. Any correction requires an explicit addendum (`AddendumNote`) linked to the original encounter UUID.
2. **Batch Rollback Scope:** Action `B` (Batch Rollback) is restricted to `ImportBatch` instances within 48 hours of ingestion that have not yet had individual observations incorporated into a finalized clinical encounter note.
3. **Audit Log Read-Only:** Audit logs cannot be modified (`U`) or deleted (`D`) under any circumstances by any role; they are stored on append-only, tamper-evident object storage with WORM (Write Once, Read Many) retention policies.
4. **Research Isolation Barrier:** The `DeIdentifiedCohort` resource can only be generated via the automated anonymization pipeline; research stewards cannot execute queries against cleartext production tables.
