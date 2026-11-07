# MIND-DM — RBAC & ABAC Policy Matrix

**Document Identifier:** `V2-P05-RBAC-01`  
**Security Framework:** NIST SP 800-162 (Guide to Attribute-Based Access Control) & XACML 3.0 Architecture  
**Default Stance:** **DEFAULT DENY (Zero Trust)** — Access is denied unless an explicit rule evaluates to ALLOW.

---

## 1. Architectural Model & Evaluation Pipeline

Access requests are evaluated through a four-stage authorization pipeline executed entirely server-side in API middleware:

```
[Incoming Request] ──> [1. JWT Token Verification] ──> [2. Tenant Context Binding] ──> [3. RBAC Role Gate] ──> [4. ABAC Attribute Evaluator] ──> [ALLOW / DENY]
```

### 1.1 Acceptance Gate Assertion
> **MANDATORY SECURITY INVARIANT:** Under no circumstances shall a client-side (frontend) role selector, cookie attribute, or user-submitted parameter serve as authorization authority. The user identity and tenant membership are extracted solely from the cryptographically signed JWT payload validated against the server-side revocation store.

---

## 2. Granular RBAC / ABAC Evaluation Matrix

| Rule ID | Role | Resource | Action | Subject Attributes | Resource Attributes | Environment Conditions | Decision | Deny Case Reference |
|:---|:---|:---|:---|:---|:---|:---|:---:|:---|
| **POL-01** | `CLINIC_ADMIN` | `TenantConfig` | `Read`, `Update` | `is_active=True`, `mfa=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-02** | `CLINIC_ADMIN` | `UserMembership` | `Create`, `Update`, `Revoke` | `is_active=True`, `mfa=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-03** | `CLINIC_ADMIN` | `PatientClinicalRecord` | `Read`, `Update` | Any | Any | Normal mode | **DENY** | **DENY-01: Admin barred from clinical records** |
| **POL-04** | `CLINICIAN_RMP` | `PatientRegistry` | `Read`, `Create` | `is_active=True`, `licensed_rmp=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-05** | `CLINICIAN_RMP` | `ClinicalTimeline` | `Read` | `is_active=True`, `licensed_rmp=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-06** | `CLINICIAN_RMP` | `EncounterNote` | `Create`, `Sign` | `is_active=True`, `licensed_rmp=True` | `resource.tenant_id == subject.tenant_id`, `is_finalized=False` | Any | **ALLOW** | — |
| **POL-07** | `CLINICIAN_RMP` | `EncounterNote` | `Update`, `Delete` | `licensed_rmp=True` | `is_finalized=True` (Signed note) | Any | **DENY** | **DENY-02: Signed clinical notes are immutable** |
| **POL-08** | `CLINICIAN_RMP` | `CrossTenantPatient` | `Read` | Any | `resource.tenant_id != subject.tenant_id` | Any | **DENY** | **DENY-03: Multi-tenant cross-boundary breach** |
| **POL-09** | `CARE_COORDINATOR`| `PatientMaster` | `Create`, `Update` | `is_active=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-10** | `CARE_COORDINATOR`| `VitalsIntake` | `Create` | `is_active=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-11** | `CARE_COORDINATOR`| `ImportBatch` | `Create`, `Rollback` | `is_active=True` | `resource.tenant_id == subject.tenant_id` | Any | **ALLOW** | — |
| **POL-12** | `CARE_COORDINATOR`| `EncounterNote` | `Sign`, `Finalize` | Any | Any | Any | **DENY** | **DENY-04: Non-clinical coordinator cannot sign notes** |
| **POL-13** | `CARE_COORDINATOR`| `ActiveMedication` | `Update`, `Discontinue` | Any | Any | Any | **DENY** | **DENY-05: Coordinator cannot alter drug therapy** |
| **POL-14** | `PATIENT_VIEWER` | `OwnTimeline` | `Read` | `is_active=True`, `patient_id == subject.patient_id` | `resource.patient_id == subject.patient_id` | Any | **ALLOW** | — |
| **POL-15** | `PATIENT_VIEWER` | `OtherPatient` | `Read` | Any | `resource.patient_id != subject.patient_id` | Any | **DENY** | **DENY-06: Patient cannot access another patient** |
| **POL-16** | `PATIENT_VIEWER` | `ClinicianPrivateNote` | `Read` | Any | `resource.is_confidential=True` | Any | **DENY** | **DENY-07: Patient barred from internal doctor notes** |
| **POL-17** | `RESEARCH_STEWARD` | `DeIdentifiedCohort` | `Read` | `is_active=True`, `research_scope=True` | `resource.is_deidentified=True` | In isolated research workspace | **ALLOW** | — |
| **POL-18** | `RESEARCH_STEWARD` | `ProductionPHI` | `Read` | Any | `resource.is_deidentified=False` | Any | **DENY** | **DENY-08: Research steward barred from live PHI** |
| **POL-19** | `PLATFORM_OPERATOR`| `TelemetryMetrics` | `Read` | `is_active=True` | `resource.contains_phi=False` | Any | **ALLOW** | — |
| **POL-20** | `PLATFORM_OPERATOR`| `ProductionDB` | `DirectQuery` | Any | Any | Without Break-Glass Token | **DENY** | **DENY-09: Operator direct SQL query blocked** |
| **POL-21** | `PLATFORM_OPERATOR`| `ProductionDB` | `BreakGlassRead` | `dual_approval=True`, `valid_token=True` | `break_glass_active=True` | Time-bounded ($<60$ mins), logged | **ALLOW** | — |

---

## 3. Explicit Deny Catalog & Enforcement Invariants

Every DENY case must generate a standardized security audit record and trigger an immediate rejection at the API boundary:

```json
{
  "error": "FORBIDDEN",
  "deny_code": "DENY-03",
  "message": "Access to requested resource is denied by tenant boundary isolation policy.",
  "incident_id": "sec-inc-84920491-b38f"
}
```

- **DENY-01:** Admin attempting to access clinical diagnostic records. (Enforces Separation of Duties).
- **DENY-02:** Attempt to edit or delete a signed/finalized clinical encounter. (Preserves Medicolegal Evidence).
- **DENY-03:** Any request where `subject.tenant_id != resource.tenant_id`. (Hard Multi-Tenant Wall).
- **DENY-04:** Care coordinator attempting to sign an encounter or prescribe medicine. (Preserves Medical Authority).
- **DENY-05:** Patient viewer attempting to read private clinician deliberations.
- **DENY-06:** Research steward attempting to query production databases without de-identification transform.
- **DENY-07:** Session token lacking verified Multi-Factor Authentication (MFA) attempting administrative actions.
