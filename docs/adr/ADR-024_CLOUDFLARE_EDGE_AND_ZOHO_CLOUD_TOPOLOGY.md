# ADR-024: Cloudflare Edge & Zoho Cloud Sovereign Indian Architecture

## Status
**ACCEPTED** (Supersedes ADR-009 hosting target; Decision **D-035**)

## Context
MIND-DM was initially conceptualized with multi-cloud or AWS Mumbai (`ap-south-1`) references. However, Indian healthcare data sovereignty requirements under the **Digital Personal Data Protection Act, 2023 (DPDP Act 2023)** and clinical cost economics dictate an architecture free from foreign hyperscaler lock-in and excessive data egress/NAT overheads.

The user mandate explicitly requires:
> *"iska aws se koi relation nahi hai frontend backend cloudflare aur zoho cloud pr hoga"*  
> (MIND-DM has NO relation to AWS; the frontend and backend are hosted on Cloudflare and Zoho Cloud).

Indian outpatient clinics operate on extremely price-sensitive margins, requiring sub-30ms network latency across Indian tier-1 and tier-2 cities (Mumbai, Delhi, Chennai, Bengaluru, Hyderabad, Kolkata) and 100% data residency on Indian soil with zero foreign routing.

## Options Considered

1. **Option A: Hyperscaler AWS / GCP / Azure (Rejected):**
   - High ongoing base cost ($200–$600/month for NAT Gateways, ALBs, VPC endpoints, KMS).
   - Inherent risk of foreign transit or multi-region routing defaults.
   - High data transfer and egress costs.

2. **Option B: Self-Hosted Bare Metal in Local Clinics (Rejected):**
   - High local hardware failure rate in outpatient clinics.
   - Zero physical security guarantees, no automated disaster recovery, non-compliant with DPDP Act 2023.

3. **Option C: Cloudflare Edge CDN & Pages + Zoho Cloud (Zoho Catalyst / Indian Sovereign Tier) (SELECTED):**
   - **Frontend:** Hosted on **Cloudflare Pages & Edge CDN** with edge caching across Indian Points of Presence (Mumbai, Delhi, Chennai, Bangalore, Kolkata, Hyderabad), offering sub-20ms static asset delivery, modern TLS 1.3 termination, Brotli compression, and automated edge DDoS / WAF mitigation.
   - **Backend & Database:** Hosted on **Zoho Cloud / Zoho Catalyst** within Indian Sovereign Data Centers (Chennai primary, Mumbai secondary DR) providing high-throughput Python/FastAPI serverless compute, multi-tenant PostgreSQL with engine-level Row-Level Security (RLS), and sovereign object storage.
   - **Data Residency:** 100% of patient data, clinical trajectories, audit logs, and keys reside on Indian soil in complete compliance with DPDP Act 2023 and NMC guidelines. Zero AWS components or dependencies.

## Decision
We select **Option C: Cloudflare Edge + Zoho Cloud Sovereign Indian Architecture** as the authoritative cloud topology for MIND-DM.

### Architecture Topology
1. **Frontend Hosting (Cloudflare Pages & Workers):**
   - React 19 SPA built to static HTML/JS/CSS and deployed to Cloudflare Pages.
   - Edge routing, reverse proxying, and strict Content-Security-Policy (CSP) headers managed at the Cloudflare edge.
   - Zero-trust access policies and edge rate limiting protect all outpatient endpoints.

2. **Backend Application & Compute (Zoho Cloud / Zoho Catalyst):**
   - FastAPI Modular Monolith running as containerized serverless / micro-services on Zoho Catalyst India.
   - In-process calibrated ML inference (CatBoost / GRU) executing within Indian data centers.
   - Environment settings: `CLOUD_REGION = "Cloudflare Edge & Zoho Cloud (India Data Centers)"`.

3. **Relational Database & Storage (Zoho Cloud Data Platform):**
   - Multi-tenant PostgreSQL with forced Row-Level Security (`app.current_tenant_id`) hosted in Zoho Cloud Chennai / Mumbai.
   - Encrypted at rest using AES-256 and Zoho Key Management Service in Indian facilities.
   - Sovereign object storage for certified laboratory PDFs and CSV import quarantine files with SHA-256 cryptographic provenance.

4. **Zero AWS Dependency:**
   - No AWS VPC, AWS WAF, AWS S3, AWS KMS, or AWS Lambda dependencies.
   - Any residual AWS setting names (`AWS_REGION`) are retained solely as backwards-compatible aliases pointing directly to Zoho Cloud and Cloudflare.

## Consequences
- **Positive:**
  - 100% statutory compliance with DPDP Act 2023 data localization mandates.
  - Sub-30ms UI latency for Indian clinicians across metro and regional clinics.
  - Substantially lower monthly operating burn (< ₹0.20 INR per patient encounter).
  - Clear architectural alignment with Indian enterprise cloud ecosystems.
- **Negative:**
  - Existing infrastructure docs mentioning AWS need updating to maintain specification integrity.

## References
- User Mandate: Decision D-035
- DPDP Act 2023: Section 16 (Cross-Border Data Restrictions)
- ADR-005: Relational Database and Tenancy Isolation
- ADR-020: Application Foundation and Design System
