# Longitudinal Data Model — Conceptual ERD

This is a compact conceptual view for readers. The database implementation and migration history remain authoritative.

```mermaid
erDiagram
  TENANT ||--o{ USER : has
  TENANT ||--o{ PATIENT : contains
  PATIENT ||--o{ ENCOUNTER : attends
  PATIENT ||--o{ OBSERVATION : has
  PATIENT ||--o{ MEDICATION_EVENT : has
  PATIENT ||--o{ CONSENT : grants
  ENCOUNTER ||--o{ CLINICAL_REVIEW : includes
  CLINICAL_REVIEW ||--o{ MODEL_SNAPSHOT : references
  PATIENT ||--o{ WARNING : receives
  USER ||--o{ AUDIT_EVENT : performs

  TENANT {
    string tenant_id PK
    string name
    string status
  }
  USER {
    string user_id PK
    string tenant_id FK
    string role
    string status
  }
  PATIENT {
    string patient_id PK
    string tenant_id FK
    string identity_reference
    string status
  }
  OBSERVATION {
    string observation_id PK
    string patient_id FK
    string code
    float raw_value
    string raw_unit
    float canonical_value
    string canonical_unit
    datetime effective_time
    datetime recorded_time
    datetime received_time
    datetime available_time
    string provenance_reference
  }
  MEDICATION_EVENT {
    string medication_event_id PK
    string patient_id FK
    string drug_code
    string dose
    string evidence_tier
    datetime effective_time
    string status
  }
  ENCOUNTER {
    string encounter_id PK
    string patient_id FK
    datetime started_at
    string status
  }
  CLINICAL_REVIEW {
    string review_id PK
    string encounter_id FK
    string clinician_id
    string disposition
    datetime reviewed_at
  }
  MODEL_SNAPSHOT {
    string snapshot_id PK
    string review_id FK
    string model_version
    float estimate
    string uncertainty
  }
  WARNING {
    string warning_id PK
    string patient_id FK
    string warning_type
    string state
    datetime generated_at
  }
  CONSENT {
    string consent_id PK
    string patient_id FK
    string purpose
    string status
    datetime recorded_at
  }
  AUDIT_EVENT {
    string audit_event_id PK
    string user_id FK
    string action
    datetime occurred_at
  }
```

## Important temporal distinction

An observation may have more than one relevant timestamp:

- `effective_time`: when the clinical event actually occurred.
- `recorded_time`: when it was recorded or signed off by the source.
- `received_time`: when the platform received it.
- `available_time`: when it became available for use by the system.

Do not substitute one timestamp for another during longitudinal modelling or evaluation.
