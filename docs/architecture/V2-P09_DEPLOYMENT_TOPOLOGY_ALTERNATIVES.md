# MIND-DM — Deployment Topology & Architectural Alternatives

**Document Identifier:** `V2-P09-ALT-01`  
**Version:** 1.0 (Authoritative Trade-Off Analysis)  
**Standard Compliance:** ISO/IEC/IEEE 42010 (Architecture Trade-Off Analysis)  
**Status:** Approved for Implementation  

---

## 1. Trade-Off Evaluation Framework

To prevent predetermined technology bias, each architectural decision in MIND-DM is evaluated across six rigorous dimensions:
1. **Clinical Latency ($p95 < 250\text{ ms}$):** Does the topology introduce cross-network microservice serialization penalties during 30-second clinician reviews?
2. **Medical Confidentiality & Tenancy:** How effectively does the architecture enforce hard tenant isolation and comply with the Digital Personal Data Protection (DPDP) Act 2023?
3. **Operational Overhead (DevOps Headcount):** Can the system be maintained, deployed, and monitored reliably with a lean engineering team?
4. **Disaster Recovery (RPO $<15\text{m}$, RTO $<2\text{h}$):** How straightforward are backups, restore drills, and atomic rollbacks?
5. **Multi-Clinic Commercial Scale ($1 \to 50$ Clinics):** Does the architecture scale linearly in cost without requiring expensive architectural rewrites?
6. **Reversibility:** If assumptions change, how easily can this architectural choice be refactored or undone?

---

## 2. Evaluation of Architectural Dimensions

### 2.1 Dimension 1: Application Architecture (Modular Monolith vs Microservices vs Serverless)

| Option | Architecture Style | Advantages | Disadvantages & Risks | Decision & Rationale |
|:---|:---|:---|:---|:---:|
| **Option 1A** | **Distributed Microservices** (Separate Patient Service, Timeline Service, Med Service, CDS Service) | Independent deployment; polyglot stacks; independent horizontal autoscaling per service. | Distributed transaction complexity; network serialization latency ($>100\text{ms}$ hop delays); distributed tracing overhead; high DevOps burden; risk of split-brain in clinical timelines. | **REJECTED**<br>Introduces unacceptable latency and operational friction for an MVP outpatient application. |
| **Option 1B** | **Serverless Functions** (AWS Lambda / Azure Functions) | Zero idle compute cost; automatic scaling; fully managed infrastructure. | Cold start latencies ($1.5 - 3.0\text{s}$) violating the 1.5s rendering invariant; heavy Python ML runtime containers (LightGBM/Torch); complex VPC database connection pooling. | **REJECTED**<br>Cold start penalties create cognitive friction for clinicians during rapid patient handoffs. |
| **Option 1C** | **Modular Monolith** (FastAPI Python 3.12, In-Process Boundary Services, Shared Memory Columnar Polars) | Zero network serialization; in-process function calls ($<1\text{ms}$); single unified deployment artifact; atomic database transactions; simple testing (338 existing tests preserved). | Requires disciplined code boundaries to prevent spaghetti coupling; all modules scale together. | **ACCEPTED**<br>Best-in-class performance, low operational overhead, easily decomposed into microservices later if scaling necessitates. |

---

### 2.2 Dimension 2: Client Topology (Web SPA vs PWA vs Native Mobile)

| Option | Client Topology | Advantages | Disadvantages & Risks | Decision & Rationale |
|:---|:---|:---|:---|:---:|
| **Option 2A** | **Native Mobile App** (Swift iOS + Kotlin Android or Flutter) | Offline storage; hardware sensor access; push notifications. | Does not fit consultation cabin ergonomics (doctors require 24" monitors / laptops for multi-year timelines); dual codebase overhead; app store review delays. | **REJECTED (for MVP)**<br>Doctors do not review longitudinal outpatient charts on mobile phone screens during clinics. |
| **Option 2B** | **Web Single Page Application (SPA)** (React 18+, TypeScript, Tailwind CSS) | High-density 24" monitor layout; sub-second responsive SVG rendering; instant deployment without app store friction; standard desktop browser support. | Requires stable internet connection (unmitigated offline mode). | **ACCEPTED (MVP Core)**<br>Optimized for consultation room workstations and clinic laptops. |
| **Option 2C** | **Progressive Web App (PWA)** (React SPA with Service Workers & Cache Storage) | Offline-capable patient logging; installable home screen icon; lightweight. | Browser storage limits; iOS Safari WebKit restrictions on background sync. | **ACCEPTED (Phase 2 Extension)**<br>Deferred to Phase 2 for patient self-monitoring portal (`MOD-OPT-01`). |

---

### 2.3 Dimension 3: Database & Multi-Tenancy Architecture

| Option | Tenancy Topology | Advantages | Disadvantages & Risks | Decision & Rationale |
|:---|:---|:---|:---|:---:|
| **Option 3A** | **Database-per-Tenant** (Separate PostgreSQL database instance for each clinic) | Absolute physical data isolation; trivial backup/restore per clinic; zero cross-tenant leak risk. | Massive infrastructure cost ($50 \times \text{RDS instances} \approx \$3,500/\text{mo}$); difficult cross-clinic schema migrations; connection pool exhaustion. | **REJECTED**<br>Economically unviable for early clinic pilots in India. |
| **Option 3B** | **Schema-per-Tenant** (Single database, separate PostgreSQL schema `clinic_a`, `clinic_b`) | Good logical isolation; moderate cost. | Schema migration scripts must iterate across hundreds of schemas; Postgres catalog bloat (>100 schemas degrades query planner). | **REJECTED**<br>Operational migration risk during rapid continuous delivery. |
| **Option 3C** | **Shared Database with PostgreSQL Row-Level Security (RLS)** | Single database pool; lowest cost; instant schema migrations; kernel-level row filtering via session variables. | Requires strict code discipline to ensure `tenant_id` context is set on every connection. | **ACCEPTED**<br>Enforced via FastAPI middleware and automated SQL security tests (`tests/security/`). |

---

### 2.4 Dimension 4: Infrastructure & Hosting Environment

| Option | Hosting Environment | Advantages | Disadvantages & Risks | Decision & Rationale |
|:---|:---|:---|:---|:---:|
| **Option 4A** | **On-Premises Clinic Servers** (Local Mac Mini / PC in each doctor's clinic) | 100% offline local access; patient data never leaves clinic physical walls. | High hardware failure rate; no off-site backups (floods, theft, disk corruption); manual software update nightmares; no aggregate model research capability. | **REJECTED**<br>Fragile, unmaintainable, and fails disaster recovery standards. |
| **Option 4B** | **Global Public Cloud (US/EU Regions)** | Lowest pricing; broadest service availability. | **STATUTORY VIOLATION:** Violates Indian DPDP Act 2023 data sovereignty rules and medical establishment standards. | **REJECTED**<br>Legally non-compliant. |
| **Option 4C** | **Sovereign India Cloud (AWS Mumbai `ap-south-1` / Azure Central India)** | 100% statutory DPDP compliance; enterprise SLAs (99.9%); automated multi-AZ automated backups; low network latency ($15-40\text{ms}$ from Indian metros). | Slightly higher cloud pricing than US regions ($\approx +10\%$). | **ACCEPTED**<br>Mandatory regulatory baseline for Indian health data operations. |

---

## 3. Summary of Selected Stack & Architectural Invariants

```
+---------------------------------------------------------------------------------------+
| SELECTED MIND-DM PRODUCTION ARCHITECTURE                                              |
|                                                                                       |
|  Client Tier:        React 18+ / TypeScript / Tailwind CSS / SVG Canvas               |
|  Application Tier:   Modular Monolith / FastAPI / Python 3.12 / Polars                |
|  Database Tier:      PostgreSQL 16 + Row-Level Security (RLS)                         |
|  Cache & Broker:     Redis 7.2 (Timeline Cache & Task Queue)                          |
|  Object Vault:       AWS S3 (ap-south-1) with SSE-KMS & WORM Locking                  |
|  Inference Tier:     Asynchronous Conformal Inference Engine (LightGBM/XGBoost)       |
|  Hosting:            Containerized ECS Fargate in AWS Mumbai (ap-south-1)             |
+---------------------------------------------------------------------------------------+
```
