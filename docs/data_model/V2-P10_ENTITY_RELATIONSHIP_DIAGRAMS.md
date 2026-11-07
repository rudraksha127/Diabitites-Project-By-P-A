# MIND-DM — Entity-Relationship Diagrams (ERD)

**Document Identifier:** `V2-P10-ERD-01`  
**Version:** 1.0 (Authoritative Relational Model)  
**Standard Compliance:** IDEF1X, ISO/IEC 11179, C4 Data Model  
**Status:** Approved for Implementation  

---

## 1. Relational Model Overview & Semantics

The MIND-DM data model is built around strict clinical event semantics and PostgreSQL Row-Level Security (RLS). Every clinical record is bounded by an immutable `tenant_id` foreign key.

### Core Relational Invariants Enforced
1. **5-Tier Medication Hierarchy:** Prescriptions, Dispensing events, Supervised Administrations, Patient Self-Reports, and Verified Ingestions are recorded as distinct, un-conflated records linked to standardized chemical concepts.
2. **De-coupled Four-Tier Time Semantics:** Every clinical event stores:
   - `effective_time`: Timestamp of physical biological draw or clinical measurement.
   - `recorded_time`: Timestamp when laboratory certified or clinician documented the value.
   - `received_time`: Timestamp when platform ingested the record.
   - `available_time`: Timestamp when record became queryable on the clinical timeline.
3. **Dual Value Representation:** Every laboratory observation preserves both the original un-transformed lab string (`raw_value`, `raw_unit`, `source_lab_name`) and the normalized canonical value in standard SI units (`canonical_value`, `canonical_unit`).
4. **Cryptographic Provenance:** Every observation links back to an immutable `source_artifacts` row containing the raw PDF/CSV SHA-256 hash.

---

## 2. Complete Entity-Relationship Diagram (Mermaid)

```mermaid
erDiagram
    TENANTS ||--o{ TENANT_MEMBERSHIPS : contains
    USERS ||--o{ TENANT_MEMBERSHIPS : holds
    TENANTS ||--o{ PATIENTS : isolates
    
    PATIENTS ||--o{ PATIENT_IDENTIFIERS : has
    PATIENTS ||--o{ PATIENT_CONSENTS : grants
    PATIENTS ||--o{ PATIENT_ALIASES : resolves
    PATIENTS ||--o{ ENCOUNTERS : attends
    PATIENTS ||--o{ OBSERVATIONS : exhibits
    PATIENTS ||--o{ MEDICATION_EVENTS : takes
    PATIENTS ||--o{ ADHERENCE_METRICS : evaluated
    PATIENTS ||--o{ CDS_WARNINGS : monitored

    SOURCE_ARTIFACTS ||--o{ INGESTION_BATCHES : parsed_in
    INGESTION_BATCHES ||--o{ OBSERVATIONS : produces
    INGESTION_BATCHES ||--o{ QUARANTINED_OBSERVATIONS : rejects
    
    ENCOUNTERS ||--o{ OBSERVATIONS : contextualizes
    ENCOUNTERS ||--o{ MEDICATION_EVENTS : prescribes

    MEDICATION_CONCEPTS ||--o{ MEDICATION_EVENTS : classifies
    
    MODEL_REGISTRY ||--o{ CDS_WARNINGS : generates
    CDS_WARNINGS ||--o| CDS_ACKNOWLEDGMENTS : reviewed_by

    TENANTS ||--o{ AUDIT_BLOCKS : records

    TENANTS {
        uuid tenant_id PK
        string org_name
        string clinic_registration_no
        string address
        string default_timezone
        timestamp created_at
        boolean is_active
    }

    USERS {
        uuid user_id PK
        string email UK
        string full_name
        string password_hash
        boolean mfa_enabled
        string mfa_secret_encrypted
        timestamp created_at
        timestamp last_login_at
    }

    TENANT_MEMBERSHIPS {
        uuid membership_id PK
        uuid tenant_id FK
        uuid user_id FK
        string role_name
        string medical_council_id
        string status
        timestamp granted_at
    }

    PATIENTS {
        uuid patient_id PK
        uuid tenant_id FK
        string full_name
        integer year_of_birth
        string biological_sex
        string phone_hash UK
        string status
        uuid merged_into_id FK
        timestamp created_at
        timestamp updated_at
    }

    PATIENT_IDENTIFIERS {
        uuid identifier_id PK
        uuid tenant_id FK
        uuid patient_id FK
        string id_type
        string id_value_encrypted
        string id_hash UK
        boolean is_verified
    }

    PATIENT_CONSENTS {
        uuid consent_id PK
        uuid tenant_id FK
        uuid patient_id FK
        boolean purpose_a_clinical
        boolean purpose_b_reminders
        boolean purpose_c_research
        string consent_mode
        string consent_artifact_hash
        timestamp granted_at
        timestamp expires_at
        timestamp revoked_at
    }

    ENCOUNTERS {
        uuid encounter_id PK
        uuid tenant_id FK
        uuid patient_id FK
        uuid clinician_id FK
        string encounter_type
        string clinical_impression
        text clinical_notes
        string status
        timestamp effective_time
        timestamp recorded_time
        timestamp signed_at
    }

    OBSERVATIONS {
        uuid observation_id PK
        uuid tenant_id FK
        uuid patient_id FK
        uuid encounter_id FK
        uuid batch_id FK
        uuid artifact_id FK
        string observation_code
        string observation_name
        string raw_value
        string raw_unit
        string source_lab_name
        float canonical_value
        string canonical_unit
        string status
        timestamp effective_time
        timestamp recorded_time
        timestamp received_time
        timestamp available_time
    }

    QUARANTINED_OBSERVATIONS {
        uuid quarantine_id PK
        uuid tenant_id FK
        uuid batch_id FK
        integer file_row_index
        jsonb raw_record_payload
        string error_code
        string error_message
        string status
        timestamp quarantined_at
    }

    MEDICATION_CONCEPTS {
        uuid concept_id PK
        string commercial_brand_name
        string manufacturer_name
        string generic_molecule_name
        string rxnorm_cui
        string pharmacological_class
        string standard_dose_form
    }

    MEDICATION_EVENTS {
        uuid event_id PK
        uuid tenant_id FK
        uuid patient_id FK
        uuid concept_id FK
        uuid encounter_id FK
        string event_tier
        string dosage_instruction
        float dose_amount
        string dose_unit
        string frequency
        integer days_of_supply
        timestamp start_date
        timestamp end_date
        string status
        timestamp effective_time
        timestamp recorded_time
    }

    ADHERENCE_METRICS {
        uuid metric_id PK
        uuid tenant_id FK
        uuid patient_id FK
        uuid concept_id FK
        integer window_days
        float pdc_ratio
        integer refill_gap_days
        timestamp window_start
        timestamp window_end
        timestamp calculated_at
    }

    SOURCE_ARTIFACTS {
        uuid artifact_id PK
        uuid tenant_id FK
        string file_name
        string mime_type
        integer file_size_bytes
        string file_sha256 UK
        string storage_uri_encrypted
        timestamp uploaded_at
        uuid uploaded_by_user_id FK
    }

    INGESTION_BATCHES {
        uuid batch_id PK
        uuid tenant_id FK
        uuid artifact_id FK
        string batch_status
        integer total_rows_parsed
        integer clean_rows_committed
        integer quarantined_rows_count
        timestamp started_at
        timestamp committed_at
        timestamp reverted_at
    }

    MODEL_REGISTRY {
        uuid model_id PK
        string model_name
        string model_version UK
        string algorithm_type
        string champion_status
        string weights_artifact_sha256
        float conformal_q_hat
        float marginal_coverage
        timestamp registered_at
    }

    CDS_WARNINGS {
        uuid warning_id PK
        uuid tenant_id FK
        uuid patient_id FK
        uuid model_id FK
        string projected_metric
        float conformal_lower_bound
        float conformal_upper_bound
        float coverage_level
        jsonb contributing_risk_factors
        string warning_status
        timestamp generated_at
        timestamp displayed_at
    }

    CDS_ACKNOWLEDGMENTS {
        uuid ack_id PK
        uuid warning_id FK
        uuid acknowledged_by_clinician_id FK
        string action_taken
        text override_rationale
        timestamp acknowledged_at
    }

    AUDIT_BLOCKS {
        bigserial block_id PK
        uuid tenant_id FK
        string previous_block_hash
        string block_hash UK
        integer event_count
        jsonb chained_events_payload
        timestamp sealed_at
    }
```
