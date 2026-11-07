# MIND-DM — Infrastructure Cost Model & Operational Assumptions

**Document Identifier:** `V2-P09-OPS-01`  
**Version:** 1.0 (Authoritative Sizing & Financial Model)  
**Region Baseline:** India Sovereign Cloud (AWS `ap-south-1` Mumbai / Azure `centralindia`)  
**Status:** Approved for Implementation  

---

## 1. Workload Sizing & Throughput Assumptions

Cost and sizing calculations are grounded in empirical Indian outpatient diabetes practice parameters:

| Metric | MVP Pilot Baseline (1–5 Clinics) | Commercial Scale (50 Clinics) |
|:---|:---:|:---:|
| **Active Clinics (Tenants)** | $5\text{ specialty clinics}$ | $50\text{ specialty clinics / hospital OPDs}$ |
| **Active Outpatient Doctors** | $15\text{ diabetologists}$ | $150\text{ diabetologists}$ |
| **Active Patient Registry** | $3,500\text{ patients}$ | $50,000\text{ patients}$ |
| **Consultations per Day** | $120\text{ consultations / day}$ | $2,000\text{ consultations / day}$ |
| **Peak Concurrent Users** | $10\text{ concurrent users}$ | $100\text{ concurrent users}$ |
| **Lab Upload Volume** | $50\text{ batch files / day}$ | $500\text{ batch files / day}$ |
| **Database Storage Footprint** | $\approx 25\text{ GB (Year 1)}$ | $\approx 250\text{ GB (Year 1)}$ |
| **Document Storage (PDFs)** | $\approx 100\text{ GB}$ | $\approx 1.5\text{ TB}$ |

---

## 2. Infrastructure Sizing & Monthly Burn Projections

### 2.1 AWS Mumbai (`ap-south-1`) Infrastructure Bill of Materials (BOM)

| Component | AWS Resource Specification | MVP Tier (1–5 Clinics) | Scale Tier (50 Clinics) |
|:---|:---|:---:|:---:|
| **Compute: Application Monolith** | AWS ECS Fargate (Private Subnet)<br>- MVP: $2\times \text{tasks (1 vCPU, 2GB RAM)}$<br>- Scale: $4\times \text{tasks (2 vCPU, 4GB RAM)}$ | $\$35 / \text{month}$ | $\$140 / \text{month}$ |
| **Compute: Ingestion & CDS Workers** | AWS ECS Fargate (Async Task Workers)<br>- MVP: $1\times \text{task (1 vCPU, 2GB RAM)}$<br>- Scale: $2\times \text{tasks (2 vCPU, 4GB RAM)}$ | $\$18 / \text{month}$ | $\$70 / \text{month}$ |
| **Database: Relational Primary** | Amazon Aurora PostgreSQL Serverless v2<br>- MVP: $0.5 - 2\text{ ACUs (Multi-AZ)}$<br>- Scale: $2 - 8\text{ ACUs (Multi-AZ)}$ | $\$65 / \text{month}$ | $\$220 / \text{month}$ |
| **Cache & Task Broker** | Amazon ElastiCache Redis 7.2<br>- MVP: `cache.t4g.small` ($1.37\text{GB RAM}$)<br>- Scale: `cache.m6g.large` (Multi-AZ cluster) | $\$24 / \text{month}$ | $\$98 / \text{month}$ |
| **Encrypted Document Vault** | Amazon S3 Standard (SSE-KMS, Versioning)<br>- Storage + Data Transfer In/Out (India) | $\$8 / \text{month}$ | $\$45 / \text{month}$ |
| **Ingress & Networking** | Application Load Balancer + NAT Gateway<br>- $1\times \text{ALB} + 1\times \text{NAT Gateway (ap-south-1)}$ | $\$42 / \text{month}$ | $\$55 / \text{month}$ |
| **Security & Secrets** | AWS KMS + Secrets Manager + CloudWatch Logs | $\$15 / \text{month}$ | $\$40 / \text{month}$ |
| **TOTAL ESTIMATED MONTHLY CLOUD BURN** | **Sovereign India AWS Deployment** | **$\approx \$207 / \text{month}$**<br>($\approx ₹17,200\text{ INR}$) | **$\approx \$668 / \text{month}$**<br>($\approx ₹55,500\text{ INR}$) |

---

## 3. Economic Feasibility & Cost-per-Consultation Analysis

$$\text{Cloud Cost per Consultation (MVP)} = \frac{\$207}{120 \times 30} = \frac{\$207}{3,600} \approx \$0.0575 \text{ (₹4.80 INR per consultation)}$$

$$\text{Cloud Cost per Consultation (Scale)} = \frac{\$668}{2,000 \times 30} = \frac{\$668}{60,000} \approx \$0.0111 \text{ (₹0.92 INR per consultation)}$$

### Economic Finding
At scale, infrastructure cost drops to **under ₹1 INR per patient consultation**, representing less than $0.2\%$ of the typical Indian outpatient specialist consultation fee (₹500 to ₹1,500 INR). This confirms superior unit economics for private clinic SaaS adoption.

---

## 4. Operational SLA & Maintenance Assumptions

1. **Uptime Service Level Objective (SLO):** $99.9\%$ availability for core clinical timeline viewing during outpatient operating hours ($07:00\text{ to }22:00\text{ IST}$, Monday through Saturday).
2. **Maintenance Windows:** Zero-downtime rolling container deployments via ECS Fargate. Database schema migrations execute via backward-compatible expand/contract patterns during low-traffic windows ($01:00\text{ to }04:00\text{ IST}$ Sunday).
3. **Disaster Recovery Parameters:**
   - **RPO (Recovery Point Objective):** $< 15\text{ minutes}$ via automated continuous PostgreSQL WAL shipping and S3 cross-AZ bucket replication.
   - **RTO (Recovery Time Objective):** $< 2\text{ hours}$ for full automated cold restore from backup in secondary Indian availability zone.
4. **DevOps Staffing Model:** 1 Site Reliability Engineer (SRE) / DevOps Engineer can fully manage the automated IaC (Terraform) pipelines, CI/CD, and monitoring for up to 50 clinic tenants.
