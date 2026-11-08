# ADR-026: Clinical Review Disposition State Machine, Model-Human Duality & Audit Ledger

## Status
**ACCEPTED** (Decision **D-037**, Prompt **V2-P41**)

## Context
Under the **Drugs and Cosmetics Act, Medical Device Rules (MDR 2017)**, **CDSCO Software as a Medical Device (SaMD) Guidelines**, and the **National Medical Commission (NMC) Code of Medical Ethics (2023)**, clinical decision support software must never perform autonomous diagnosis, prescribe medications, or titrate pharmaceutical dosages. The treating Registered Medical Practitioner (RMP) holds exclusive, non-delegable medical authority for all clinical impressions, dispositions, and treatment plans.

In outpatient diabetes care across Indian clinical settings, clinicians review longitudinal data and decision-support alerts under extreme time constraints. A critical regulatory and safety vulnerability in many healthcare AI platforms is the conflation or overwrite of algorithmic predictions with physician actions—making it impossible in post-market audits or malpractice inquiries to determine what the model recommended versus what the doctor actually decided.

Furthermore, physicians must have explicit, first-class mechanisms to:
1. **Acknowledge** an assistive notice and proceed with standard care.
2. **Defer** action when vital collateral laboratory data or specialist referrals are pending.
3. **Dismiss** notices that are clinically inapplicable (e.g., patient is under palliative care, gestational diabetes protocols, or acute steroid therapy).
4. **Override** algorithmic risk assessments with contrary clinical judgment, requiring an auditable, mandatory clinical rationale.

---

## Options Considered

1. **Option A: Ephemeral In-Memory Disposition without Separation of Concerns (Rejected):**
   - Clinical dispositions mutate the model output payload directly.
   - Malpractice inquiries cannot distinguish algorithmic hallucination from clinician error.
   - Non-compliant with CDSCO SaMD and NMC auditability requirements.

2. **Option B: Free-Text Clinical Notes Only (Rejected):**
   - Unstructured narrative notes prevent automated follow-up scheduling, clinical quality metrics, or structured recall tracking.
   - High variability; clinicians frequently omit override justifications.

3. **Option C: Dual-Record Architecture (Model Snapshot vs. Human Action), Governed 4-State Machine & Cryptographic Audit Ledger (SELECTED):**
   - **Model-Human Duality:** Every clinical review record strictly separates the immutable algorithmic snapshot (`ModelOutputSnapshot`: tier, calibrated risk, conformal set, non-causal explanation) from the physician's independent action (`HumanClinicalAction`: disposition, rationale, impression notes, follow-up plan).
   - **4-State Clinical Disposition Machine:** Governs transitions between `ACKNOWLEDGED` ($\rightarrow$ `COMPLETED`), `DEFERRED` ($\rightarrow$ `DEFERRED_PENDING_LABS`), `DISMISSED` ($\rightarrow$ `DISMISSED`), and `OVERRIDDEN` ($\rightarrow$ `OVERRIDDEN`).
   - **Mandatory Justification Gate:** `OVERRIDDEN` and `DISMISSED` actions strictly require a clinical rationale ($\ge 10$ characters).
   - **Inviolable Non-Causal Vocabulary:** Clinical notes and rationales cannot assert biological causation ("caused", "due to", "led to", "because").
   - **RMP-Only RBAC Gate:** Gated strictly to `ROLE_CLINICIAN_RMP`; Care Coordinators, Clinic Admins, and automated batch jobs receive HTTP 403 Forbidden.
   - **Tamper-Evident SHA-256 Chained Provenance:** Generates a 64-character hexadecimal SHA-256 hash chaining tenant, patient, model evaluation ID, disposition, rationale, and UTC timestamp into the sovereign Indian clinical audit ledger.

---

## Decision
We adopt **Option C: Dual-Record Architecture, Governed 4-State Machine & Cryptographic Audit Ledger**.

### Architectural Specifications

1. **Model Output Snapshot (`ModelOutputSnapshot`):**
   - Captured at inference time: `evaluation_id`, `model_version`, `clinical_tier`, `calibrated_risk_score`, `conformal_prediction_set`, `conformal_confidence_level`, `data_sufficiency_status`, `approved_explanation`, `recommended_pathway`, `evaluated_at`, `is_diagnostic: false`, and `statutory_disclaimer`.
   - Immutable once persisted; never mutated by human review.

2. **Human Clinical Action (`HumanClinicalAction`):**
   - Captures treating physician's decision: `disposition` (`ACKNOWLEDGED`, `DEFERRED`, `DISMISSED`, `OVERRIDDEN`), `clinician_id`, `clinician_name`, `clinician_registration_no`, `clinical_rationale` (min 10 chars for override/dismissal), `clinical_impression_notes`, `followup_interval`, `followup_actions`, `recorded_at`, and `client_ip`.

3. **Disposition State Machine & Outpatient Queue Synchronization:**
   - `ACKNOWLEDGED` $\rightarrow$ State `COMPLETED`; marks outpatient review queue item `COMPLETED`.
   - `DEFERRED` $\rightarrow$ State `DEFERRED_PENDING_LABS`; updates queue item status to `IN_CONSULTATION`.
   - `DISMISSED` $\rightarrow$ State `DISMISSED`; marks queue item `COMPLETED`.
   - `OVERRIDDEN` $\rightarrow$ State `OVERRIDDEN`; marks queue item `COMPLETED`.

4. **Cryptographic Audit Provenance:**
   - Every review record computes a SHA-256 hash over:
     $$\text{Provenance Hash} = \text{SHA256}(\text{tenant\_id} \parallel \text{patient\_id} \parallel \text{evaluation\_id} \parallel \text{disposition} \parallel \text{rationale} \parallel \text{recorded\_at})$$
   - Recorded as an immutable event in `audit_ledger` with action `CLINICAL_REVIEW_DISPOSITION`.

5. **Official Consultation Export Report (`ClinicalReviewExportReport`):**
   - Generates certified clinical export with statutory RMP sign-off statement:
     *"I certify as the Registered Medical Practitioner (RMP) that I have independently reviewed the patient's longitudinal clinical records and determined the care plan. MIND-DM functioned solely as a non-diagnostic decision support aid under MDR 2017."*

---

## Consequences & Compliance

- **NMC Code of Medical Ethics (2023):** Upholds physician primacy and non-delegable legal accountability for patient diagnosis and treatment.
- **CDSCO Medical Device Rules (MDR 2017):** Guarantees zero automated treatment actions. Every response envelope affixes `is_diagnostic: false`.
- **DPDP Act 2023:** All review records reside within Zoho Cloud sovereign Indian data centers with tenant-level boundary isolation.
- **Acceptance Gate Satisfied:** *"Only authorized clinician role can perform clinical disposition; no automated treatment action."*
