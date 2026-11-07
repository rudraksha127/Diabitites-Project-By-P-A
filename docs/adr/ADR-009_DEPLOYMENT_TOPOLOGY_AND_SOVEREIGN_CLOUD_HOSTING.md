# ADR-009: Deployment Topology & Sovereign India Cloud Hosting

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal DevOps/SRE Lead & Security Architect
- **Related prompt/requirement:** V2-P04, V2-P09, REQ-NF-001, REQ-NF-002, REQ-NF-005
- **Reviewers:** CTO, Legal & Compliance Counsel

---

## 1. Context
Under the Digital Personal Data Protection (DPDP) Act 2023 and Indian health data regulations, personal health identifiers and clinical records of Indian citizens must be processed and stored within the sovereign territory of the Republic of India. We must choose the deployment topology and cloud provider.

---

## 2. Decision Drivers
- **Data Sovereignty:** Primary data centers, failover sites, and backups must reside physically in India.
- **High Availability & Disaster Recovery:** 99.9% uptime SLA, automated Multi-AZ failover, RPO $<15\text{m}$, RTO $<2\text{h}$.
- **Container Portability:** Infrastructure defined as Code (Terraform) without proprietary cloud vendor locks.

---

## 3. Options Considered
1. **Option A: Bare-Metal On-Premises Kubernetes Cluster in India:**
   - *Rejected:* High capital expenditure; hardware procurement friction; manual physical security audits; delayed time-to-market.
2. **Option B: Managed Kubernetes (Amazon EKS in AWS Mumbai `ap-south-1`):**
   - *Considered:* Powerful, but cluster management fee ($\$73/\text{mo}$) and control plane overhead are excessive for MVP (1–5 clinics).
3. **Option C: Containerized Serverless Containers (AWS ECS Fargate in `ap-south-1`):**
   - *Accepted:* Zero node management; automated patching; pay-per-second billing; native VPC integration; Terraform-managed infrastructure; 100% data residency in Mumbai.

---

## 4. Decision
We select **Option C: AWS ECS Fargate in AWS Mumbai (`ap-south-1`)** as the primary production deployment topology. Database workloads are hosted on Amazon Aurora PostgreSQL Multi-AZ (Mumbai). Backups and encrypted object storage are stored in AWS S3 (Mumbai). Terraform IaC templates maintain 100% portability, allowing rapid redeployment to Azure Central India if required.

---

## 5. Consequences
- **Positive:** Full statutory compliance with DPDP Act 2023; zero server management; predictable cost ($\approx \$207/\text{mo}$ for MVP); sub-40ms latency across Indian metros.
- **Negative:** Dependent on AWS Mumbai availability; mitigated by Multi-AZ Aurora configuration and automated disaster recovery restore runbooks.
- **Reversibility:** High. All containers are standard OCI-compliant Docker images runnable on any cloud or local environment.

---

## 6. Validation
Automated infrastructure configuration and environment assertion checks validated in `tests/test_unit/test_experiment_config.py`.
