# MIND-DM — Human Approval Register

Per the **Master Engineering Constitution** and **Autonomous Execution Protocol**, routine engineering, code refactoring, test suite development, architecture specification, and synthetic pipeline testing are executed autonomously. However, actions that carry clinical, legal, regulatory, or live data security consequences require explicit human authorization.

This register logs all such human approval gates, along with their safe autonomous alternatives.

---

| ID | Action / Gate | Why Human Authority is Required | Approver Role | Required Evidence | Safe Autonomous Alternative (Active Path) | Status |
|:---|:---|:---|:---|:---|:---|:---:|
| **APR-001** | Clinical Data Partner DUA Signing | Legal liability and ethics governance for real patient health records. | CMO / Legal Counsel | Institutional Ethics Committee (IEC) approval, executed Data Use Agreement (DUA). | Develop synthetic outpatient cohort fixtures conforming to FHIR/DISHA schemas; benchmark on open research datasets. | **PENDING** |
| **APR-002** | SaMD / Regulatory Filing Submission | Legal classification dictates clinical liability under CDSCO MDR 2017 & US FDA 520(o). | Chief Regulatory Officer / Medical Device Counsel | Intended Use formal brief, SaMD predicate analysis, risk management dossier (ISO 14971). | Implement system strictly under Non-Device Clinical Decision Support (CDS) boundaries; clinician retains 100% medical authority. | **PENDING** |
| **APR-003** | Model Promotion to Active Clinical Path | Clinical safety: predictive models directly influencing therapeutic decisions. | Clinical Advisory Board / Lead Endocrinologist | Multi-center prospective shadow-mode evaluation report, fairness audit, ECE < 0.05, decision-curve analysis. | Maintain predictive outputs strictly in shadow-mode; display historical longitudinal timeline and medication ledgers. | **PENDING** |
| **APR-004** | Live Production Cloud Deployment with PHI | Sovereign data residency (DPDP Act 2023) and statutory privacy compliance. | CISO / DPO | Independent SOC2 Type II / DISHA compliance audit, third-party penetration test, key ceremony sign-off. | Deploy to local sandboxes, Docker environments, and staging clusters using strictly synthetic de-identified data. | **PENDING** |

---

> [!IMPORTANT]
> The presence of pending human approval gates **does not block engineering progress**. In accordance with the Autonomous Execution Protocol, engineering proceeds continuously using the documented safe alternatives (synthetic cohorts, non-device CDS architectures, shadow-mode pipelines, and local/containerized staging).
