# System Context

This is a logical view of the MIND-DM system boundary. Exact deployment topology, tenancy controls and service contracts are defined in the architecture and ADR documents.

```mermaid
flowchart TB
  subgraph Actors["People"]
    RMP["Clinician / Registered Medical Practitioner"]
    CC["Care coordinator"]
    PT["Patient or caregiver"]
    RS["Research steward"]
  end

  subgraph Product["MIND-DM"]
    WEB["React clinician-facing application"]
    API["FastAPI application and API boundary"]
    REG["Patient registry and clinical services"]
    DATA["Data ingestion, normalization and quality"]
    MED["Medication event ledger"]
    MODEL["Model evaluation and inference"]
    CDS["Risk, warning and review services"]
  end

  subgraph Evidence["Persistence and evidence"]
    DB[("Clinical database")]
    FILES[("Protected files and data artifacts")]
    AUDIT["Audit and provenance records"]
  end

  RMP --> WEB
  CC --> WEB
  PT --> WEB
  RS --> WEB
  WEB --> API
  API --> REG
  API --> DATA
  API --> MED
  DATA --> DB
  DATA --> FILES
  REG --> DB
  MED --> DB
  API --> MODEL
  MODEL --> CDS
  CDS --> WEB
  API --> AUDIT
  CDS --> AUDIT
```

## Trust boundaries

1. Users access only the organization and patient records permitted by their role.
2. The API is responsible for authentication, authorization, validation and tenant scoping.
3. Dataset files and model artifacts are not treated as trusted instructions or executable content.
4. Model outputs are estimates with limitations, uncertainty and data sufficiency information.
5. Clinical interpretation and treatment decisions remain with qualified clinicians.

## Related specifications

- [Master system architecture](../architecture/FINAL_SYSTEM_ARCHITECTURE.md)
- [Security and privacy](../security/)
- [API contracts](../api/)
