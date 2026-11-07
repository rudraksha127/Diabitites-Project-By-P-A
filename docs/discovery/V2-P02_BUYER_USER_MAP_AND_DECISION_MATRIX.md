# MIND-DM — Buyer-User Map & Procurement Decision Matrix

**Document Identifier:** `V2-P02-BUY-01`  
**Commercial Model:** B2B Software-as-a-Service (SaaS) for Diabetes Clinics & Hospital Outpatient Departments  
**Primary Geography:** India Metro Tier 1 & Tier 2 Healthcare Ecosystem  

---

## 1. Stakeholder Role & Decision Authority Mapping

In healthcare B2B procurement, the individual who uses the software daily (the clinician or nurse) is rarely the sole signatory on the purchase contract. Understanding this organizational dynamic is critical for adoption.

```mermaid
flowchart TD
    subgraph Buying Committee
        EB["Economic Buyer (Clinic Owner / Medical Director / Hospital Admin)"]
        CC["Clinical Champion (Senior Endocrinologist / Diabetologist)"]
        GK["IT / Security Gatekeeper (Hospital IT Head / Practice Manager)"]
        EU["End User (Junior Doctor / Diabetes Educator / Nurse)"]
    end

    CC -- "Demands Clinical Utility & Time Savings" --> EB
    EU -- "Reports Workflow Burden / Usability" --> CC
    GK -- "Vets Data Privacy & DPDP/DISHA Compliance" --> EB
    EB -- "Authorizes SaaS Budget & Signs Contract" --> MINDDM["MIND-DM Deployment"]
```

---

## 2. Detailed Stakeholder Profiles & Evaluation Criteria

| Role | Typical Title in India | Primary Motivation | Evaluation Criteria | Veto Power? | Budget Authority? |
|:---|:---|:---|:---|:---:|:---:|
| **Economic Buyer** | Clinic Managing Director, Hospital Chief Operating Officer (COO), Chief Financial Officer (CFO) | Clinic ROI, clinician retention, patient adherence, revenue protection | Total Cost of Ownership (TCO), quantifiable clinician time savings, positive impact on 12-month patient return rate | **YES** | **YES** |
| **Clinical Champion** | Head of Endocrinology, Senior Consultant Diabetologist | Diagnostic accuracy, patient safety, rapid chart review, zero alert noise | Time saved per consultation, clinical validity of trajectories, clarity of medication semantics, clinician autonomy preserved | **YES** | Advisory |
| **IT & Security Gatekeeper** | Hospital IT Director, Practice Systems Administrator | Data security, regulatory compliance, uptime, zero maintenance overhead | DPDP Act 2023 compliance, in-country data residency (India AWS/Azure), FHIR/ABDM compatibility, multi-tenant isolation | **YES** | No |
| **Operational End User** | Staff Nurse, Diabetes Educator, Front-desk Care Coordinator | Ease of data entry, reduced transcription burden, smooth patient triage | Speed of intake, intuitive visual UI, automated lab ingestion, no double-entry | No | No |

---

## 3. Commercial Pricing Models & Willingness-to-Pay (WTP)

### 3.1 Pricing Hypotheses for Validation

| Tier | Target Customer | Proposed Pricing (INR) | Inclusions | Value Metric |
|:---|:---|:---|:---|:---|
| **Tier 1: Solo Specialist Practice** | Independent Diabetologist (1 Doctor Cabin) | ₹3,499 – ₹4,999 / doctor / month | Longitudinal Timeline, Medication Semantics Engine, Conformal CDS Cards, up to 1,000 active patient profiles | Saves 2–3 hours of chart review per week; eliminates paper chaos |
| **Tier 2: Multi-Specialty Clinic** | Group Diabetology Practice (2–6 Doctors) | ₹2,999 / doctor / month + ₹4,999 base platform fee / month | All Tier 1 features + Care Coordinator Portal, patient dropout alerts, clinic-wide quality analytics | Standardizes quality of care across junior and senior consultants |
| **Tier 3: Hospital Department / Enterprise** | Hospital OP Dept / Clinic Chain (>6 Doctors) | Annual Enterprise Contract (₹3,00,000 – ₹10,00,000 / year) | Custom HIS/EHR HL7/FHIR connectors, dedicated on-premise or sovereign cloud tenant, custom reporting | Institutional compliance, complication risk triage, accreditation support |

### 3.2 Adoption Barriers & Churn Drivers

1. **The "Another Screen" Syndrome:** If MIND-DM requires clinicians to manually open a separate browser tab, re-login, and re-enter patient IDs, usage drops by >70%. Solution: Lightweight single sign-on (SSO) browser extension or deep iframe embedding within the host EMR.
2. **Alert Fatigue & Noise:** If the system generates more than 2 low-value or false-positive alerts per clinic session, clinicians will demand the alert module be disabled. Solution: Conformal prediction gating that suppresses low-confidence or non-actionable warnings.
3. **Double Data Entry:** If clinic staff must type lab values into both the billing EMR and MIND-DM, staff resistance will kill adoption. Solution: Automated ingestion connectors from common diagnostic lab PDF formats and EMR databases.
