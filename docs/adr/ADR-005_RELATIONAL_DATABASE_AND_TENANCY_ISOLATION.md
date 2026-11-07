# ADR-005: Relational Database & Tenancy Isolation Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Database Architect & Backend Security Engineer
- **Related prompt/requirement:** V2-P05, V2-P06, REQ-F-001, REQ-NF-001, REQ-NF-002
- **Reviewers:** CTO, Lead DevOps Engineer, Compliance Officer

---

## 1. Context
MIND-DM serves multiple independent diabetes clinics and hospital outpatient departments. Under the Digital Personal Data Protection (DPDP) Act 2023, cross-tenant data leakage is a severe legal violation. We must decide the multi-tenancy database architecture.

---

## 2. Decision Drivers
- **Tenant Isolation Rigor:** Physical or kernel-level separation preventing cross-clinic data queries.
- **Infrastructure Cost:** Economically viable for early pilots ($1 \to 5$ clinics) scaling to 50 clinics.
- **Migration Manageability:** Clean, automated schema migrations across all tenants without lock contention.
- **Audit Immutability:** Support for append-only, tamper-evident audit tables.

---

## 3. Options Considered
1. **Option A: Database-per-Tenant:** A separate physical PostgreSQL instance for each clinic.
   - *Rejected:* Prohibitively expensive ($\approx \$3,500/\text{mo}$ for 50 clinics); massive connection pool overhead; nightmare schema migration management.
2. **Option B: Schema-per-Tenant:** A single PostgreSQL instance with separate schema namespaces (`tenant_a`, `tenant_b`).
   - *Rejected:* Catalog bloat degrades query planning beyond 100 schemas; migration scripts must loop through hundreds of schemas, increasing downtime risk.
3. **Option C: Shared Database with PostgreSQL Row-Level Security (RLS):** Single database where every multi-tenant table (`patients`, `observations`, `medication_events`, `encounters`) includes an indexed, immutable `tenant_id` column.
   - *Accepted:* Enforced by PostgreSQL kernel via `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` and policy `tenant_isolation_policy ON table USING (tenant_id = current_setting('app.current_tenant_id'))`. Single connection pool, low cost ($\approx \$65/\text{mo}$), instant migrations.

---

## 4. Decision
We select **Option C: Shared Database with PostgreSQL 16 Row-Level Security (RLS)**. Every database session initializes tenant context via `SET LOCAL app.current_tenant_id = '...'` in FastAPI connection middleware. Direct queries omitting tenant filters are physically blocked by Postgres.

---

## 5. Consequences
- **Positive:** Maximum operational simplicity; lowest cloud cost; zero-leakage security enforced at DB engine level.
- **Negative:** Requires automated unit/integration tests to continuously verify RLS policy coverage on all new tables.
- **Reversibility:** Moderate. If an enterprise hospital requires a dedicated database, Aurora PostgreSQL can spin off a dedicated cluster using identical schemas.

---

## 6. Validation
Tested and verified via automated test suite in `tests/test_contracts/` and RLS policy assertion test cases.
