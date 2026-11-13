# Patient Review — Sequence Diagram

The diagram shows a successful review and the insufficient-data alternative. It is a logical interaction model; the exact endpoint names and payloads are defined in the API contracts.

```mermaid
sequenceDiagram
  autonumber
  actor Clinician
  participant UI as React Patient Workspace
  participant API as FastAPI API
  participant Auth as Auth / Tenant Policy
  participant Timeline as Patient Timeline Service
  participant Data as Data Quality Service
  participant Model as Inference Service
  participant Risk as Risk & Warning Engine
  participant Audit as Audit Ledger

  Clinician->>UI: Open selected patient
  UI->>API: Request patient summary and timeline
  API->>Auth: Authenticate, authorize and resolve tenant
  Auth-->>API: Permission decision and tenant scope
  API->>Timeline: Load observations and medication events
  Timeline-->>API: Longitudinal patient representation
  API->>Data: Assess freshness, missingness and signal quality
  Data-->>API: Data sufficiency and quality indicators

  alt Sufficient data for this model and horizon
    API->>Model: Request prediction with validated feature window
    Model-->>API: Estimate, horizon, version and uncertainty
    API->>Risk: Apply warning policy and evidence requirements
    Risk-->>API: Candidate indicators and review state
  else Insufficient or unsupported data
    API->>Model: Do not execute unsupported prediction
    API-->>UI: Abstention reason and missing evidence
  end

  API->>Audit: Record access and model/review event
  API-->>UI: Summary, timeline, quality and supported outputs
  UI-->>Clinician: Render evidence and review controls
  Clinician->>UI: Acknowledge, dismiss or request follow-up
  UI->>API: Submit clinician disposition
  API->>Auth: Re-check authorization
  API->>Audit: Persist disposition and audit event
  API-->>UI: Confirm recorded review
```

## Safety properties represented

- Authorization and tenant scope are checked before patient data is returned.
- Prediction is conditional on model-specific data sufficiency.
- An abstention is a valid outcome, not a failed prediction.
- Warnings are candidate review items, not autonomous diagnoses.
- Clinician disposition is separately recorded from model output.
