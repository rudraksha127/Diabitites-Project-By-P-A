# Clinical Use-Case Diagram

This GitHub-rendered diagram is a compact overview. The editable UML source is [03_CLINICAL_USE_CASES.puml](03_CLINICAL_USE_CASES.puml), and the detailed business paths and acceptance criteria remain in the [authoritative use-case catalogue](../workflows/V2-P06_USE_CASE_CATALOG.md).

```mermaid
flowchart LR
  subgraph Actors["Actors"]
    RMP(["Clinician / RMP"])
    CC(["Care Coordinator"])
    PAT(["Patient / Caregiver"])
    ADM(["Clinic Administrator"])
    RES(["Research Steward"])
    OPS(["Platform Operator"])
  end

  subgraph MINDDM["MIND-DM use cases"]
    AUTH["Authenticate and access workspace"]
    REG["Register patient and resolve identity"]
    CONSENT["Capture and manage consent"]
    INGEST["Import and validate clinical data"]
    MED["Record medication event evidence"]
    TIME["Assemble longitudinal timeline"]
    REVIEW["Review patient summary"]
    RISK["Inspect risk, explanation and uncertainty"]
    WARN["Review and disposition warning"]
    CARE["Record follow-up and clinical review"]
    RESEARCH["Access governed research outputs"]
    ADMIN["Manage staff, roles and audit"]
    PLATFORM["Operate platform controls"]
  end

  RMP --> AUTH
  RMP --> TIME
  RMP --> REVIEW
  RMP --> RISK
  RMP --> WARN
  RMP --> CARE

  CC --> AUTH
  CC --> REG
  CC --> CONSENT
  CC --> INGEST
  CC --> MED
  CC --> TIME

  PAT --> CONSENT
  PAT --> MED
  ADM --> ADMIN
  RES --> RESEARCH
  OPS --> PLATFORM
```

## Actor boundaries

| Actor | Primary responsibilities |
|---|---|
| Clinician / RMP | Review longitudinal history, inspect decision-support outputs and record clinical disposition |
| Care Coordinator | Register patients, capture consent, import records and maintain medication evidence |
| Patient / Caregiver | Contribute permitted information and manage consent preferences |
| Clinic Administrator | Manage clinic staff, permissions and audit controls |
| Research Steward | Access only governed and appropriately de-identified research material |
| Platform Operator | Operate platform-level infrastructure and support controls |

**Safety boundary:** A model output can support a review, but it does not independently diagnose, prescribe or change treatment.
