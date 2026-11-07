# MIND-DM — Canonical Data Dictionary

**Document Identifier:** `V2-P10-DICT-01`  
**Version:** 1.0 (Authoritative Physical Schema Specification)  
**Target RDBMS:** PostgreSQL 16 (Multi-AZ Aurora compatible)  
**Standard Compliance:** ISO/IEC 11179, DPDP Act 2023, HL7 FHIR R4  
**Status:** Approved for Implementation  

---

## 1. Schema Design Conventions

- **Primary Keys:** UUIDv4 generated via `gen_random_uuid()` for distributed safety, except `audit_blocks` which uses monotonic `BIGSERIAL` to enforce hash-chained sequence ordering.
- **Timestamp Precision:** All timestamps use `TIMESTAMP WITH TIME ZONE` stored internally in UTC (`UTC+00:00`) and rendered to clients in Indian Standard Time (`Asia/Kolkata` / `UTC+05:30`).
- **Four Timestamp Semantic Invariant:**
  - `effective_time`: Time of biological draw or clinical encounter.
  - `recorded_time`: Time of diagnostic laboratory sign-off or doctor charting.
  - `received_time`: Time of ingestion into the MIND-DM database.
  - `available_time`: Time when verification completed and record unlocked for UI queries.
- **Tenant Isolation Invariant:** Every multi-tenant table enforces `tenant_id UUID NOT NULL REFERENCES tenants(tenant_id)`.

---

## 2. Table-by-Table Schema Specifications

### 2.1 Table: `tenants`
Stores organizational metadata for independent clinic practices and hospital outpatient departments.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `tenant_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Global unique identifier for the clinic organization. |
| `org_name` | `VARCHAR(150)` | No | — | `CHECK (length(org_name) >= 3)` | Legal name of clinic or hospital department. |
| `clinic_registration_no` | `VARCHAR(100)` | No | — | `UNIQUE` | State Clinical Establishment Act registration number. |
| `address` | `TEXT` | No | — | — | Physical clinic premises address. |
| `default_timezone` | `VARCHAR(50)` | No | `'Asia/Kolkata'` | — | Default timezone for appointment scheduling. |
| `is_active` | `BOOLEAN` | No | `TRUE` | — | Administrative operational status. |
| `created_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Tenant creation audit timestamp. |

---

### 2.2 Table: `users`
Global user identities authenticated across one or more clinic tenants.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `user_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Global user identity UUID. |
| `email` | `VARCHAR(255)` | No | — | `UNIQUE, CHECK (email ~* '^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$')` | Normalized lowercase email address. |
| `full_name` | `VARCHAR(150)` | No | — | `CHECK (length(full_name) >= 2)` | User legal full name. |
| `password_hash` | `VARCHAR(255)` | No | — | — | Argon2id / bcrypt password hash. |
| `mfa_enabled` | `BOOLEAN` | No | `FALSE` | — | Whether TOTP MFA has been verified. |
| `mfa_secret_encrypted` | `TEXT` | Yes | `NULL` | — | AES-256-GCM encrypted TOTP secret key. |
| `created_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Account creation timestamp. |
| `last_login_at` | `TIMESTAMPTZ` | Yes | `NULL` | — | Most recent successful authentication timestamp. |

---

### 2.3 Table: `tenant_memberships`
Binds an authenticated user identity to an organization tenant with an assigned role.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `membership_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Membership record UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id) ON DELETE RESTRICT` | Clinic organization ID. |
| `user_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES users(user_id) ON DELETE CASCADE` | User identity ID. |
| `role_name` | `VARCHAR(50)` | No | — | `CHECK (role_name IN ('ROLE_CLINIC_ADMIN', 'ROLE_CLINICIAN_RMP', 'ROLE_CARE_COORDINATOR', 'ROLE_PATIENT_VIEWER', 'ROLE_RESEARCH_STEWARD', 'ROLE_PLATFORM_OPERATOR'))` | Role assigned within this tenant. |
| `medical_council_id` | `VARCHAR(100)` | Yes | `NULL` | — | NMC/State Medical Council registration number for doctors. |
| `status` | `VARCHAR(30)` | No | `'ACTIVE'` | `CHECK (status IN ('PENDING_INVITE', 'PENDING_MFA', 'ACTIVE', 'SUSPENDED'))` | Membership lifecycle state. |
| `granted_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Role provisioning timestamp. |

---

### 2.4 Table: `patients`
Master patient records scoped strictly to an organization tenant.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `patient_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Patient internal identifier UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id) ON DELETE RESTRICT` | Tenant owning this patient record. |
| `full_name` | `VARCHAR(150)` | No | — | `CHECK (length(full_name) >= 2)` | Patient full legal name. |
| `year_of_birth` | `INTEGER` | No | — | `CHECK (year_of_birth BETWEEN 1900 AND 2026)` | Patient birth year (data minimization standard). |
| `biological_sex` | `VARCHAR(20)` | No | — | `CHECK (biological_sex IN ('MALE', 'FEMALE', 'OTHER', 'UNKNOWN'))` | Biological sex for lab reference equations. |
| `phone_hash` | `CHAR(64)` | No | — | — | Salted HMAC-SHA256 hash of clean 10-digit mobile number. |
| `status` | `VARCHAR(30)` | No | `'ACTIVE'` | `CHECK (status IN ('DRAFT', 'ACTIVE', 'FLAGGED_FOR_MERGE', 'MERGED', 'SUSPENDED', 'ANONYMIZED'))` | Patient entity lifecycle state. |
| `merged_into_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES patients(patient_id)` | Pointer to surviving primary record if status is MERGED. |
| `created_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Registration creation timestamp. |
| `updated_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Record update timestamp. |

---

### 2.5 Table: `patient_consents`
Granular privacy consent records conforming to DPDP Act 2023 Section 5 & 6.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `consent_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Consent record UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant organization ID. |
| `patient_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES patients(patient_id) ON DELETE CASCADE` | Consenting patient UUID. |
| `purpose_a_clinical` | `BOOLEAN` | No | `TRUE` | `CHECK (purpose_a_clinical IS TRUE)` | Mandatory consent for clinical outpatient treatment. |
| `purpose_b_reminders` | `BOOLEAN` | No | `FALSE` | — | Optional consent for SMS/WhatsApp follow-up reminders. |
| `purpose_c_research` | `BOOLEAN` | No | `FALSE` | — | Optional consent for de-identified research extract inclusion. |
| `consent_mode` | `VARCHAR(30)` | No | `'PHYSICAL_FORM'` | `CHECK (consent_mode IN ('PHYSICAL_FORM', 'DIGITAL_OTP', 'VERBAL_ASSENT'))` | Evidentiary mode of consent capture. |
| `consent_artifact_hash`| `CHAR(64)` | No | — | — | SHA-256 hash of signed physical form or OTP grant proof. |
| `granted_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Grant timestamp. |
| `expires_at` | `TIMESTAMPTZ` | No | `NOW() + INTERVAL '36 months'` | — | Consent expiry timestamp. |
| `revoked_at` | `TIMESTAMPTZ` | Yes | `NULL` | — | Revocation timestamp if withdrawn under DPDP Sec 6. |

---

### 2.6 Table: `observations`
Longitudinal laboratory observations, point-of-care vitals, and home measurements.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `observation_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Observation record UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `patient_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES patients(patient_id)` | Target patient UUID. |
| `encounter_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES encounters(encounter_id)` | Optional linking to a clinical consultation. |
| `batch_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES ingestion_batches(batch_id)` | Linking to batch ingestion job if imported. |
| `artifact_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES source_artifacts(artifact_id)` | Link to raw lab PDF/CSV for one-click provenance. |
| `observation_code` | `VARCHAR(50)` | No | — | `CHECK (observation_code IN ('HBA1C', 'GLUCOSE_FASTING', 'GLUCOSE_PP', 'GLUCOSE_RANDOM', 'SERUM_CREATININE', 'EGFR', 'URINE_ACR', 'BP_SYSTOLIC', 'BP_DIASTOLIC', 'BODY_WEIGHT', 'BODY_HEIGHT', 'BMI'))` | Standardized canonical clinical observation code. |
| `observation_name` | `VARCHAR(100)` | No | — | — | Human-readable test name. |
| `raw_value` | `VARCHAR(50)` | No | — | — | Original string from lab report (e.g. "8.4", "10.2"). |
| `raw_unit` | `VARCHAR(30)` | No | — | — | Original unit string from lab report (e.g. "%", "mg/dL"). |
| `source_lab_name` | `VARCHAR(150)` | No | `'MANUAL_ENTRY'` | — | Certified laboratory center name (e.g. "Dr. Lal PathLabs"). |
| `canonical_value` | `NUMERIC(10,3)`| No | — | — | Normalized quantitative value in standard SI units. |
| `canonical_unit` | `VARCHAR(30)` | No | — | — | Standard canonical SI unit (e.g. "%", "mg/dL", "mL/min"). |
| `status` | `VARCHAR(30)` | No | `'ACTIVE'` | `CHECK (status IN ('ACTIVE', 'DISPUTED', 'SUPERSEDED', 'DELETED_ROLLBACK'))` | Lifecycle state. |
| `effective_time` | `TIMESTAMPTZ` | No | — | — | **Biological / Specimen collection time.** |
| `recorded_time` | `TIMESTAMPTZ` | No | — | — | Diagnostic laboratory reporting / signing time. |
| `received_time` | `TIMESTAMPTZ` | No | `NOW()` | — | Platform database ingestion timestamp. |
| `available_time` | `TIMESTAMPTZ` | No | `NOW()` | — | Timestamp when row became queryable on timeline UI. |

---

### 2.7 Table: `quarantined_observations`
Quarantine staging table isolating corrupt rows or biological outliers from batch uploads.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `quarantine_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Quarantine item UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `batch_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES ingestion_batches(batch_id) ON DELETE CASCADE` | Parent batch import UUID. |
| `file_row_index` | `INTEGER` | No | — | `CHECK (file_row_index >= 1)` | Zero-indexed line number in uploaded file. |
| `raw_record_payload` | `JSONB` | No | — | — | Complete raw row JSON extracted from file. |
| `error_code` | `VARCHAR(50)` | No | — | — | Error code (e.g. `ERR_BOUNDS_OUTLIER`, `ERR_UNMAPPED_UNIT`). |
| `error_message` | `TEXT` | No | — | — | Descriptive guidance for operator reconciliation. |
| `status` | `VARCHAR(30)` | No | `'PENDING'` | `CHECK (status IN ('PENDING', 'PROMOTED', 'DISCARDED'))` | Curation status in quarantine queue. |
| `quarantined_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Isolation timestamp. |

---

### 2.8 Table: `medication_concepts`
Master clinical pharmacy catalog harmonizing Indian commercial brands to RxNorm concepts.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `concept_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Medication concept UUID. |
| `commercial_brand_name` | `VARCHAR(150)` | No | — | — | Indian brand name (e.g. "Galvus Met 50/500", "Janumet"). |
| `manufacturer_name` | `VARCHAR(150)` | Yes | `NULL` | — | Pharmaceutical company (e.g. "Novartis", "MSD"). |
| `generic_molecule_name` | `VARCHAR(255)` | No | — | — | Active molecules (e.g. "Vildagliptin + Metformin"). |
| `rxnorm_cui` | `VARCHAR(30)` | Yes | `NULL` | — | Standardized NLM RxNorm Concept Unique Identifier. |
| `pharmacological_class` | `VARCHAR(100)` | No | — | — | Drug class (e.g. "DPP-4 inhibitor + Biguanide"). |
| `standard_dose_form` | `VARCHAR(50)` | No | `'TABLET'` | — | Form (e.g. "TABLET", "CAPSULE", "INJECTION"). |

---

### 2.9 Table: `medication_events`
5-tier medication records tracking prescriptions, dispensing, intake, and self-reports without conflation.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `event_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Medication event UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `patient_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES patients(patient_id)` | Target patient UUID. |
| `concept_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES medication_concepts(concept_id)` | Linked generic/brand concept. |
| `encounter_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES encounters(encounter_id)` | Prescribing consultation if Tier 1. |
| `event_tier` | `VARCHAR(30)` | No | — | `CHECK (event_tier IN ('1_PRESCRIPTION', '2_DISPENSING', '3_ADMINISTRATION', '4_SELF_REPORT', '5_VERIFIED_INGESTION'))` | **Mandatory 5-tier semantic hierarchy.** |
| `dosage_instruction` | `VARCHAR(150)` | No | — | — | Free-text directions (e.g. "1 tablet BD after food"). |
| `dose_amount` | `NUMERIC(8,2)` | No | — | — | Numerical dose per intake (e.g. 500.00). |
| `dose_unit` | `VARCHAR(30)` | No | `'mg'` | — | Unit (e.g. "mg", "mcg", "units"). |
| `frequency` | `VARCHAR(30)` | No | — | `CHECK (frequency IN ('OD', 'BD', 'TDS', 'QDS', 'HS', 'PRN', 'WEEKLY'))` | Standardized clinical frequency code. |
| `days_of_supply` | `INTEGER` | Yes | `NULL` | `CHECK (days_of_supply >= 1)` | Days covered (mandatory for Tier 2 Dispensing). |
| `start_date` | `DATE` | No | — | — | Effective start date of medication supply. |
| `end_date` | `DATE` | Yes | `NULL` | — | Discontinuation date or supply exhaustion date. |
| `status` | `VARCHAR(30)` | No | `'ACTIVE'` | `CHECK (status IN ('ACTIVE', 'DISCONTINUED', 'COMPLETED', 'SUPERSEDED'))` | Therapy lifecycle state. |
| `effective_time` | `TIMESTAMPTZ` | No | — | — | Clinical event time (time prescribed, dispensed, or reported). |
| `recorded_time` | `TIMESTAMPTZ` | No | `NOW()` | — | System documentation timestamp. |

---

### 2.10 Table: `adherence_metrics`
Objective adherence metrics (Proportion of Days Covered) calculated strictly over Tier 2 dispensing events.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `metric_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Metric calculation record UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `patient_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES patients(patient_id)` | Target patient UUID. |
| `concept_id` | `UUID` | Yes | `NULL` | `FOREIGN KEY REFERENCES medication_concepts(concept_id)` | Specific drug molecule (or NULL for class aggregate). |
| `window_days` | `INTEGER` | No | `180` | `CHECK (window_days IN (90, 180, 365))` | Rolling evaluation window length. |
| `pdc_ratio` | `NUMERIC(5,4)` | No | — | `CHECK (pdc_ratio BETWEEN 0.0000 AND 1.0000)` | Proportion of Days Covered ratio ($0.0 \to 1.0$). |
| `refill_gap_days` | `INTEGER` | No | `0` | `CHECK (refill_gap_days >= 0)` | Total un-covered gap days within window. |
| `window_start` | `DATE` | No | — | — | Rolling window start boundary date. |
| `window_end` | `DATE` | No | — | — | Rolling window end boundary date. |
| `calculated_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Metric calculation timestamp. |

---

### 2.11 Table: `source_artifacts`
Cryptographic register of all uploaded laboratory files, CSVs, and diagnostic PDFs.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `artifact_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Artifact record UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `file_name` | `VARCHAR(255)` | No | — | — | Sanitized original uploaded filename. |
| `mime_type` | `VARCHAR(100)` | No | — | `CHECK (mime_type IN ('application/pdf', 'text/csv', 'application/json', 'image/png', 'image/jpeg'))` | MIME content type. |
| `file_size_bytes` | `BIGINT` | No | — | `CHECK (file_size_bytes > 0 AND file_size_bytes <= 26214400)` | File size in bytes (max 25MB). |
| `file_sha256` | `CHAR(64)` | No | — | `UNIQUE` | Cryptographic SHA-256 checksum of raw file bytes. |
| `storage_uri_encrypted`| `TEXT` | No | — | — | AES-256-GCM encrypted S3 storage object URI. |
| `uploaded_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Upload timestamp. |
| `uploaded_by_user_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES users(user_id)` | User who uploaded the file. |

---

### 2.12 Table: `ingestion_batches`
Atomic batch transaction tracking for file parsing and ingestion.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `batch_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Batch job UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `artifact_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES source_artifacts(artifact_id)` | Raw file source foreign key. |
| `batch_status` | `VARCHAR(30)` | No | `'STAGED'` | `CHECK (batch_status IN ('STAGED', 'VALIDATING', 'COMMITTED', 'PARTIALLY_QUARANTINED', 'REVERTED', 'FAILED'))` | Ingestion batch lifecycle state. |
| `total_rows_parsed` | `INTEGER` | No | `0` | `CHECK (total_rows_parsed >= 0)` | Total rows extracted from file. |
| `clean_rows_committed`| `INTEGER` | No | `0` | `CHECK (clean_rows_committed >= 0)` | Rows successfully committed to `observations`. |
| `quarantined_rows_count`| `INTEGER`| No | `0` | `CHECK (quarantined_rows_count >= 0)`| Rows routed to `quarantined_observations`. |
| `started_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Worker job initiation timestamp. |
| `committed_at` | `TIMESTAMPTZ` | Yes | `NULL` | — | Database commit timestamp. |
| `reverted_at` | `TIMESTAMPTZ` | Yes | `NULL` | — | Rollback execution timestamp. |

---

### 2.13 Table: `cds_warnings`
Non-device Clinical Decision Support trajectory alerts with conformal prediction bounds.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `warning_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | CDS alert UUID. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `patient_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES patients(patient_id)` | Target patient UUID. |
| `model_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES model_registry(model_id)` | Generating model version. |
| `projected_metric` | `VARCHAR(50)` | No | `'HBA1C_90D'` | — | Target forecast metric. |
| `conformal_lower_bound`| `NUMERIC(6,2)`| No | — | — | Lower bound of 90% conformal interval (e.g. 8.60). |
| `conformal_upper_bound`| `NUMERIC(6,2)`| No | — | — | Upper bound of 90% conformal interval (e.g. 9.30). |
| `coverage_level` | `NUMERIC(4,3)` | No | `0.900` | `CHECK (coverage_level >= 0.900)` | Guaranteed marginal coverage guarantee ($\ge 90\%$). |
| `contributing_risk_factors`| `JSONB` | No | `'[]'` | — | Array of contributing feature attributions. |
| `warning_status` | `VARCHAR(30)` | No | `'GENERATED'` | `CHECK (warning_status IN ('GENERATED', 'DISPLAYED', 'ACKNOWLEDGED', 'DISMISSED'))` | Alert lifecycle state. |
| `generated_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Prediction computation timestamp. |
| `displayed_at` | `TIMESTAMPTZ` | Yes | `NULL` | — | Timestamp rendered to doctor on UI. |

---

### 2.14 Table: `cds_acknowledgments`
Physician review records, acknowledgments, and clinical overrides.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `ack_id` | `UUID` | No | `gen_random_uuid()` | `PRIMARY KEY` | Acknowledgment record UUID. |
| `warning_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES cds_warnings(warning_id) ON DELETE CASCADE` | Target CDS warning UUID. |
| `acknowledged_by_clinician_id`| `UUID` | No | — | `FOREIGN KEY REFERENCES users(user_id)` | Reviewing physician identity. |
| `action_taken` | `VARCHAR(50)` | No | — | `CHECK (action_taken IN ('ACKNOWLEDGED_REGIMEN_ADJUSTED', 'ACKNOWLEDGED_COUNSELING_REINFORCED', 'DISMISSED_CLINICAL_DISAGREEMENT', 'DISMISSED_ACUTE_ILLNESS'))` | Action descriptor. |
| `override_rationale` | `TEXT` | Yes | `NULL` | — | Mandatory explanation if alert was dismissed. |
| `acknowledged_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Doctor sign-off timestamp. |

---

### 2.15 Table: `audit_blocks`
Tamper-evident, HMAC-chained audit ledger logging all PHI access, edits, and exports.

| Column | Data Type | Nullable | Default | Constraints / References | Description |
|:---|:---|:---:|:---:|:---|:---|
| `block_id` | `BIGSERIAL` | No | — | `PRIMARY KEY` | Monotonically incrementing block sequence number. |
| `tenant_id` | `UUID` | No | — | `FOREIGN KEY REFERENCES tenants(tenant_id)` | Tenant isolation foreign key. |
| `previous_block_hash`| `CHAR(64)` | No | — | — | SHA-256 hash of block $n-1$ (genesis block is all zeroes). |
| `block_hash` | `CHAR(64)` | No | — | `UNIQUE` | SHA-256 HMAC hash of this block's chained contents. |
| `event_count` | `INTEGER` | No | — | `CHECK (event_count >= 1)` | Number of events encapsulated in block. |
| `chained_events_payload`| `JSONB` | No | — | — | Array of individual audit events (User, Action, Patient, IP). |
| `sealed_at` | `TIMESTAMPTZ` | No | `NOW()` | — | Cryptographic block sealing timestamp. |
