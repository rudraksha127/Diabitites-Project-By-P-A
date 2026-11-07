# ADR-003: Modular Monolith vs Distributed Microservices Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Systems Architect & CTO
- **Related prompt/requirement:** V2-P09, REQ-F-001, REQ-NF-004, REQ-NF-005
- **Reviewers:** Lead Backend Engineer, MLOps Lead, SRE Lead

---

## 1. Context
MIND-DM aggregates multi-year longitudinal laboratory records, 5-tier medication ledgers, and conformal prediction risk alerts for outpatient diabetes consultations. Consultations in India last between 6 and 10 minutes, necessitating sub-second timeline rendering ($p95 < 250\text{ ms}$). We must decide between a distributed microservices architecture and a modular monolith.

---

## 2. Decision Drivers
- **Clinical Query Latency:** Rapid longitudinal trajectory assembly requires querying observations, medications, and risk alerts simultaneously without network serialization delays.
- **Transactional Atomicity:** Batch lab imports and patient duplicate merges require strict ACID guarantees.
- **Operational Simplicity:** Low maintenance overhead for an early-stage deployment serving 1–50 clinics.
- **Legacy Preservation:** Preserving 338 passing unit/integration tests running on Python 3.12.

---

## 3. Options Considered
1. **Option A: Distributed Microservices:** Separate deployable services for Patient Registry, Ingestion, Timeline Engine, Medication Ledger, and CDS Service, communicating over gRPC or REST.
   - *Rejected:* Introduces distributed transaction overhead, cross-service network hop latency ($>100\text{ ms}$), split-brain risk in clinical timelines, and high DevOps infrastructure costs.
2. **Option B: Distributed Serverless (AWS Lambda):** Each endpoint running as a Lambda function.
   - *Rejected:* Cold start penalties ($1.5 - 3.0\text{s}$) violating the 1.5s rendering invariant; heavy Python ML packages (LightGBM/Torch) inflate container sizes.
3. **Option C: Modular Monolith in FastAPI (Python 3.12):** Cleanly segregated internal Python packages (`src/mind_dm/data_engineering/`, `src/mind_dm/models/`, `src/mind_dm/api/`) within a single deployable application unit.
   - *Accepted:* Zero network serialization overhead; in-process memory sharing via Polars; single unified database transaction pool; preserved 338 unit tests.

---

## 4. Decision
We select **Option C: Modular Monolith**. All core services operate within the single `src/mind_dm/` codebase, deployed as a containerized FastAPI application. Background tasks (batch parsing, conformal model calibration) are offloaded to asynchronous worker containers sharing the same codebase via Celery/Redis.

---

## 5. Consequences
- **Positive:** Sub-200ms timeline assembly latency; simple continuous integration; low cloud cost ($\approx \$207/\text{month}$).
- **Negative:** Requires disciplined internal module boundaries to prevent spaghetti coupling; all modules scale together.
- **Reversibility:** High. Because domain modules follow clean dependency injection, any module can be extracted into an independent microservice later if traffic exceeds 10,000 req/sec.

---

## 6. Validation
Verified via automated test suite: 338 tests pass in in-process execution in ~15 seconds (`py -3.12 -m pytest tests/`).
