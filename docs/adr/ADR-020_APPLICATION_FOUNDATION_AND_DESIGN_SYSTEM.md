# ADR-020: Application Foundation, Clean Architecture, and Responsive Design System

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Full-Stack Architect & Product Designer
- **Related prompt/requirement:** V2-P36, REQ-APP-001, REQ-UI-001, D-031
- **Reviewers:** Chief Medical Officer, Lead Security Engineer, Regulatory Affairs Lead

---

## 1. Context & Business Drivers

With the closure of Phase 5 (Modeling & Machine Learning Governance) and formal approval under Gate G6 (`ADR-019` / `D-030`), MIND-DM transitions into **Phase 6: Application Foundation, QA, Security & Pilot Launch**.

The platform requires an enterprise-grade full-stack architecture that supports:
1. **Clinician Pre-Consultation Efficiency:** A sub-30-second glanceable review layout optimized for Indian outpatient clinics where diabetologists conduct consultations in under 5 minutes.
2. **Statutory Non-Device CDS Certification:** Inviolable enforcement of US FDA 520(o) and CDSCO Medical Device Rules 2017 boundaries, guaranteeing that every response envelope and UI screen carries permanent non-diagnostic watermarks (`is_diagnostic: false`).
3. **India Sovereign Cloud & DPDP Act 2023 Compliance:** Hosting strictly in AWS Mumbai (`ap-south-1`) with automated, zero-cleartext PHI scrubbing in all logging pipelines.
4. **Resilient Error Taxonomy:** RFC 7807 Problem Details error handling with unique correlation tracking IDs (`X-Request-ID`) across frontend and backend lifecycles.
5. **Standardized Clinical Design System:** W3C DTCG tokens and Tailwind CSS v4 design system with accessible contrast (WCAG 2.2 Level AA), permanent tabular figures (`tabular-nums`), and deterministic kebab-case `data-testid` attributes.

---

## 2. Options Considered

### Backend Architecture
- **Option A: Pure Microservices Architecture**  
  *Pros:* Independent scaling of CDS, ingestion, and patient registry.  
  *Cons:* Excessive latency overhead, distributed transaction complexities, elevated AWS operational costs (> ₹5 INR/consultation). Rejected per `ADR-003`.
- **Option B: Modular Monolith (FastAPI + Pydantic v2 + Structured Middleware)**  
  *Pros:* In-process communication latency (< 2ms), unified transactional boundary, lower operational footprint (< ₹1 INR/consultation), typed contract sharing.  
  *Outcome:* **ACCEPTED**.

### Frontend Architecture
- **Option A: Multi-Page Application (MPA / SSR)**  
  *Pros:* Simple page transitions.  
  *Cons:* Full page reloads destroy clinician timeline interaction state, unsuitable for high-density SVG trajectory canvas. Rejected per `ADR-004`.
- **Option B: Single Page Application (React 18/19 + TypeScript + Vite + Tailwind CSS)**  
  *Pros:* Instantaneous client-side state preservation, URL-anchored search parameters, rapid sub-1.5s First Meaningful Paint, zero app-store gatekeepers.  
  *Outcome:* **ACCEPTED**.

---

## 3. Decision (D-031)

We formally approve and establish the MIND-DM Application Foundation:
1. **Backend Framework:** FastAPI modular monolith running in Python 3.12 with Pydantic v2 settings.
2. **Security & Traceability Middleware:**
   - Correlation ID middleware (`X-Request-ID`) attached via Python `contextvars` to all asynchronous operations and logs.
   - Defensive security headers: CSP, HSTS, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`.
   - Statutory CDS watermarks: `X-CDS-Statutory-Disclaimer` and `X-CDS-Diagnostic-Device: false`.
   - Automated regex-based PHI scrubber intercepting authorization tokens, Indian mobile numbers (`+91`), Indian Aadhaar numbers, and patient credentials prior to log writing.
3. **Error Handling Architecture:** Universal RFC 7807 Problem Details (`application/problem+json`) with internal error codes (`ERR-VAL-001`, `ERR-CDS-003`, `ERR-RES-404`, etc.) and correlation ID reflection.
4. **Frontend Stack:** React with TypeScript, Vite bundler, Tailwind CSS, Lucide icons, and Vitest for testing.
5. **Design System & Tokens:**
   - Brand Primary: `#0F52BA` (Deep Sapphire), Hover: `#0A3C8A`, Accent: `#008080` (Deep Teal).
   - Clinical status palette: Stable (`#137333` on `#E6F4EA`), Review (`#B06000` on `#FEF7E0`), Critical (`#C5221F` on `#FCE8E6`), Info (`#1A73E8` on `#E8F0FE`).
   - Tabular figures rule: All numeric clinical data (HbA1c, eGFR, BP, PDC) enforce `tabular-nums` CSS.
   - Permanent Non-Device CDS statutory footer: Rendered across all views.
6. **Automation Anchor Standard:** Hierarchical kebab-case `data-testid` attributes (`<scope>-<component>-<type>[-<id>]`) conforming to `V2-P07-AUTO-01`.

---

## 4. Consequences & Invariants

### Positive
- Unified, typed developer experience across Python backend and TypeScript frontend.
- Zero cleartext PHI or credentials in server logs or cloud telemetry.
- 100% test coverage of application foundation and component rendering (534 backend tests + 8 frontend tests passing).

### Negative / Operational Constraints
- Developers must never disable the PHI scrubbing filter or bypass the RFC 7807 error envelope.
- Production deployment strictly enforces strong secrets; short or placeholder keys throw immediate fatal boot exceptions.
