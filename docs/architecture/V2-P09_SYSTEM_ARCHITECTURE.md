# MIND-DM — System Architecture Specification (C4 Model)

**Document Identifier:** `V2-P09-ARCH-01`  
**Version:** 2.0 (Authoritative System Architecture)  
**Standard Compliance:** ISO/IEC/IEEE 42010 (Architecture Description), C4 Model  
**Status:** Approved for Implementation  

---

## 1. Architectural Vision & Core Principles

MIND-DM is architected as an **India-first, sovereign cloud-hosted Modular Monolith** with segregated research and inference workers. This architecture delivers high performance ($p95 < 250\text{ ms}$ query latency), strict medical confidentiality (PostgreSQL Row-Level Security), low operational overhead for MVP deployment, and zero cross-service network serialization penalties during clinical timeline assembly.

### Architectural Core Invariants
1. **Sovereign India Hosting:** 100% of production compute, databases, caches, and object storage are physically hosted within the Republic of India (AWS `ap-south-1` Mumbai or Azure `centralindia`) in strict adherence to DPDP Act 2023.
2. **Row-Level Tenant Isolation:** Multi-tenancy is enforced natively at the database kernel level via PostgreSQL Row-Level Security (RLS) linked to session context variables (`SET LOCAL app.current_tenant_id = '...'`).
3. **Segregated Dual Tracks:** Track A (CGM high-frequency dynamics) and Track B (Longitudinal EHR follow-up) remain strictly segregated pipelines.
4. **Non-Device CDS Boundary:** The core application operates as non-device Clinical Decision Support under US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017. Autonomous prescribing and dosage titration engines are architecturally excluded.

---

## 2. C4 Model Architecture Diagrams

### 2.1 C4 Level 1: System Context Diagram

```mermaid
C4Context
    title System Context Diagram for MIND-DM Platform

    Person(doctor, "Clinician / RMP", "Consultant endocrinologist or diabetologist conducting 6-10 min outpatient consultations.")
    Person(nurse, "Care Coordinator", "Clinic nurse or front-desk intake staff recording vitals and uploading lab reports.")
    Person(admin, "Clinic Administrator", "Practice manager configuring clinic settings, staff invites, and compliance audits.")
    Person(patient, "Patient (Phase 2)", "Adult T2DM patient viewing personal longitudinal labs and logs.")

    System(mind_dm, "MIND-DM Platform", "Longitudinal intelligence platform aggregating multi-year labs, 5-tier medications, and conformal CDS alerts.")

    System_Ext(lab_systems, "Diagnostic Lab Chains", "Dr. Lal PathLabs, Metropolis, SRL, local labs (PDF / CSV / HL7).")
    System_Ext(abdm_gateway, "ABDM Gateway (Phase 2)", "Ayushman Bharat Digital Mission (M1 ABHA & M2 Health Records).")
    System_Ext(emr_systems, "Clinic EMRs (Phase 2)", "Practo, HealthPlix, hospital EMR integrations.")

    Rel(doctor, mind_dm, "Reviews 24m trajectory, inspects provenance, signs encounters", "HTTPS / WSS")
    Rel(nurse, mind_dm, "Registers patients, enters vitals, uploads lab files", "HTTPS")
    Rel(admin, mind_dm, "Manages staff, audits access logs, handles DPDP requests", "HTTPS")
    Rel(patient, mind_dm, "Views health records, manages privacy consent", "HTTPS (PWA)")

    Rel(mind_dm, lab_systems, "Ingests structured lab results & report PDFs", "Batch Upload / SFTP")
    Rel(mind_dm, abdm_gateway, "Queries linked health records via ABHA ID", "FHIR R4 / REST")
    Rel(mind_dm, emr_systems, "Syncs demographic rosters & appointment schedules", "REST API")
```

---

### 2.2 C4 Level 2: Container Diagram

```mermaid
C4Container
    title Container Diagram for MIND-DM Platform

    Person(doctor, "Clinician RMP", "Outpatient Diabetologist")
    Person(nurse, "Care Coordinator", "Clinical Assistant")

    Container(spa, "Web SPA Client", "React 18, TypeScript, Tailwind CSS, SVG Canvas", "Delivers sub-1.5s interactive timeline, provenance popovers, and consultation notes.")
    
    Container_Boundary(api_boundary, "MIND-DM Application Boundary (AWS Mumbai ap-south-1)") {
        Container(api_gateway, "API Gateway & Reverse Proxy", "Nginx / Traefik", "TLS 1.3 termination, rate limiting, security headers, WAF.")
        
        Container(app_monolith, "Core Application Monolith", "FastAPI, Python 3.12, Polars", "Enforces RBAC/ABAC, tenant resolution, timeline assembly, medication ledger, and REST API.")
        
        Container(worker_ingestion, "Ingestion & ETL Worker", "Python 3.12, Celery / ARQ", "Parses batch lab CSV/PDFs, checks physiological bounds, routes corrupt rows to quarantine.")
        
        Container(worker_cds, "Conformal CDS Inference Engine", "Python 3.12, Scikit-Learn, LightGBM", "Calculates calibrated conformal prediction intervals (>=90% coverage) and monitors shadow models.")

        ContainerDb(db_postgres, "Primary Relational DB", "PostgreSQL 16 + RLS", "Stores tenant metadata, patients, observations, medication events, encounters, and audit blocks.")
        
        ContainerDb(cache_redis, "Cache & Task Broker", "Redis 7.2 (In-Memory)", "Timeline JSON cache (TTL 15m), JWT revocation blocklist, and async job queues.")
        
        ContainerDb(storage_s3, "Encrypted Document Vault", "AWS S3 (SSE-KMS) / MinIO", "Stores raw uploaded lab report PDFs, CSV backups, and research artifacts with SHA-256 hashes.")
    }

    Rel(doctor, spa, "Interacts via browser", "HTTPS")
    Rel(nurse, spa, "Interacts via browser", "HTTPS")
    
    Rel(spa, api_gateway, "API Requests", "HTTPS / JSON (RFC 7807)")
    Rel(api_gateway, app_monolith, "Proxies authenticated requests", "HTTP / ASGI")
    
    Rel(app_monolith, db_postgres, "Queries & commits clinical data (Tenant RLS)", "PostgreSQL Wire Protocol / TCP 5432")
    Rel(app_monolith, cache_redis, "Checks timeline cache & queues batch tasks", "Redis Protocol / TCP 6379")
    Rel(app_monolith, storage_s3, "Generates pre-signed URLs for raw report PDFs", "S3 API / HTTPS")
    
    Rel(worker_ingestion, cache_redis, "Pulls batch ingestion tasks", "Redis Queue")
    Rel(worker_ingestion, storage_s3, "Reads raw uploaded lab files", "S3 API")
    Rel(worker_ingestion, db_postgres, "Writes canonical & quarantined observations", "PostgreSQL Wire Protocol")
    
    Rel(worker_cds, cache_redis, "Subscribes to inference evaluation triggers", "Redis Pub/Sub")
    Rel(worker_cds, db_postgres, "Logs model inferences & conformal intervals", "PostgreSQL Wire Protocol")
```

---

### 2.3 C4 Level 3: Component Diagram (Core Application Monolith)

```mermaid
C4Component
    title Component Diagram for Core Application Monolith (src/mind_dm/)

    Container_Boundary(monolith, "FastAPI Application Monolith") {
        Component(mw_auth, "Auth & Tenant Middleware", "FastAPI Dependencies", "Extracts JWT, verifies signature, executes SET LOCAL app.current_tenant_id.")
        Component(svc_patient, "Patient Registry Service", "Python Service", "Handles intake, salted HMAC phone hashing, and duplicate matching algorithms.")
        Component(svc_timeline, "Timeline Assembly Engine", "Polars Columnar Engine", "Normalizes units, reconciles collection timestamps, and computes eGFR slopes in <150ms.")
        Component(svc_med, "Medication Intelligence Ledger", "Python Service", "Enforces 5-tier semantics, maps Indian commercial brands to RxNorm, calculates 180d PDC.")
        Component(svc_cds, "CDS Governance Service", "Python Service", "Enforces non-device boundaries, manages shadow-mode gates, formats conformal cards.")
        Component(svc_audit, "Immutable Audit Ledger", "Python Service", "Appends HMAC-chained audit blocks; exposes DPDP Subject Rights execution routines.")
    }

    Rel(mw_auth, svc_patient, "Provides authenticated caller context")
    Rel(mw_auth, svc_timeline, "Provides tenant isolation context")
    Rel(mw_auth, svc_med, "Provides role authorization context")
    Rel(svc_timeline, svc_med, "Fetches active therapies for timeline overlay")
    Rel(svc_timeline, svc_cds, "Supplies historical trajectory for conformal risk check")
    Rel(svc_patient, svc_audit, "Logs PATIENT_REGISTERED, PATIENTS_MERGED")
    Rel(svc_timeline, svc_audit, "Logs TIMELINE_VIEWED")
    Rel(svc_cds, svc_audit, "Logs CDS_WARNING_RENDERED")
```

---

## 3. Network Zones & Security Isolation Boundaries

```
+---------------------------------------------------------------------------------------+
| PUBLIC INTERNET ZONE (Untrusted)                                                      |
| Clinician Browser / Mobile Clients                                                   |
+---------------------------------------------------------------------------------------+
                                  │ (TLS 1.3 / HTTPS Only: Port 443)
                                  ▼
+---------------------------------------------------------------------------------------+
| DMZ / INGRESS NETWORK ZONE                                                            |
| AWS Application Load Balancer / Nginx WAF                                            |
| - WAF Rules: Rate limiting (100 req/min/IP), Geo-IP restrict to India, OWASP Top 10  |
| - SSL Termination: AWS ACM Managed Certificate (ECDSA P-256)                          |
+---------------------------------------------------------------------------------------+
                                  │ (Private VPC Peering: Port 8000)
                                  ▼
+---------------------------------------------------------------------------------------+
| APPLICATION PRIVATE SUBNET ZONE (No Direct Internet Access)                          |
| ECS Fargate / Container Cluster                                                       |
| - FastAPI Monolith Containers                                                         |
| - Celery / ARQ Ingestion Background Workers                                           |
| - Conformal CDS Inference Workers                                                     |
+---------------------------------------------------------------------------------------+
                                  │ (Strict Security Group Rules: Port 5432, 6379)
                                  ▼
+---------------------------------------------------------------------------------------+
| DATA STORAGE PRIVATE SUBNET ZONE (Isolated Secure Enclave)                           |
| - Amazon Aurora PostgreSQL 16 (Multi-AZ, Encrypted at Rest with AWS KMS)             |
| - Amazon ElastiCache Redis 7.2 (AUTH enabled, In-transit encryption)                   |
| - Amazon S3 Gateway Endpoint (Encrypted Documents Vault, SSE-KMS, Versioning Enabled) |
+---------------------------------------------------------------------------------------+
```
