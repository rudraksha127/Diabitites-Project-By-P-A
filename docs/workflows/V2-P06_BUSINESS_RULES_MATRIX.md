# MIND-DM — Business Rules Matrix

**Document Identifier:** `V2-P06-BR-01`  
**Version:** 1.0 (Authoritative Rule Specification)  
**Standard Compliance:** ISO 14971, DPDP Act 2023, Clinical Establishment Act  
**Status:** Approved for System Implementation  

---

## 1. Overview & Categorization Framework

Business rules in MIND-DM govern system behavior, data integrity, user interactions, and clinical safety. Rules are classified into six functional domains:
1. **Identity, Organization & Security (SEC):** Tenancy, authentication, sessions, and access.
2. **Patient Registry & Demographics (REG):** Minimization, hashing, and duplicate matching.
3. **Clinical Observation & Measurement (OBS):** Physiological range bounds, unit normalization, and temporal semantics.
4. **5-Tier Medication Intelligence (MED):** Semantics hierarchy, brand harmonization, and PDC calculations.
5. **Clinical Decision Support & Safety (CDS):** Shadow mode, conformal intervals, abstention, and statutory disclaimers.
6. **Audit, Provenance & Compliance (AUD):** Hash chaining, retention periods, and DPDP subject rights.

### Enforcement Levels
- **HARD_BLOCK:** The operation is immediately rejected. Database transaction aborts. HTTP 400/403/422 returned.
- **CLINICAL_CONFIRM:** The action requires explicit secondary confirmation or an override rationale from an authorized clinician.
- **SOFT_WARNING:** An advisory warning is displayed; the operation proceeds without interruption.
- **PASSIVE_AUDIT:** The condition triggers background logging or telemetry without user disruption.

---

## 2. Business Rules Catalog

### Category 1: Identity, Organization & Security (SEC)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-SEC-001** | **Strict Multi-Tenant Isolation:** Every SQL query touching patient, observation, or medication data must include `tenant_id = current_setting('app.current_tenant_id')`. Cross-tenant queries are blocked. | Database Query Entry | `HARD_BLOCK` | PostgreSQL RLS raises SQL exception; HTTP 403 Forbidden; Security alert logged. | `REQ-F-001` |
| **BR-SEC-002** | **Mandatory MFA for Clinical Roles:** Any user holding `ROLE_CLINICIAN_RMP` or `ROLE_CARE_COORDINATOR` must have `mfa_verified == TRUE` before accessing patient data. | Session Authentication | `HARD_BLOCK` | User redirected to TOTP enrollment screen; clinical routes blocked. | `REQ-F-003` |
| **BR-SEC-003** | **No PHI for Clinic Admins:** Users with sole role `ROLE_CLINIC_ADMIN` cannot access raw patient clinical charts, observations, or doctor consultation notes. | Chart Access Request | `HARD_BLOCK` | HTTP 403 Forbidden; "Administrative roles cannot access patient medical records." | `REQ-F-002` |
| **BR-SEC-004** | **Short-Lived Access Token TTL:** Access tokens expire in exactly 15 minutes ($900\text{ seconds}$). Refresh tokens rotate upon every refresh call (TTL 7 days). | Token Minting / Refresh | `HARD_BLOCK` | Expired token returns HTTP 401 Unauthorized; automatic client refresh triggered. | `REQ-F-003` |
| **BR-SEC-005** | **Emergency Break-Glass Dual-Custody:** Platform Operator emergency production access requires approval from Clinic Admin or Platform Security Officer. Maximum TTL = 60 minutes. | Break-Glass Request | `HARD_BLOCK` | Access denied until secondary approval signature is validated. | `REQ-F-023` |

---

### Category 2: Patient Registry & Demographics (REG)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-REG-001** | **Phone Number Hashing & Salt Invariant:** Raw phone numbers must never be stored as unencrypted cleartext in patient indexes. Indexing uses: $\text{PhoneHash} = \text{HMAC-SHA256}(\text{TenantSalt}, \text{Mobile10Digits})$. | Patient Intake | `HARD_BLOCK` | Unsalted or unhashed phone index insert is rejected at schema level. | `REQ-F-004` |
| **BR-REG-002** | **Mandatory Purpose A Consent for Clinical Processing:** No patient chart, observation, or medication record can be created without an active consent record granting `PURPOSE_A_CLINICAL_CARE`. | Patient Intake / Save | `HARD_BLOCK` | Registration fails; "Cannot register patient without clinical care consent." | `REQ-F-006` |
| **BR-REG-003** | **Deterministic Duplicate Gating:** If a new registration has identical `phone_hash` + `year_of_birth` to an existing active patient in the same tenant, system must flag as immediate duplicate. | Registration Submit | `CLINICAL_CONFIRM` | Intake blocked until user either links encounter to existing or enters override reason. | `REQ-F-005` |
| **BR-REG-004** | **Probabilistic Duplicate Warning:** If normalized Double Metaphone similarity $\ge 0.70$ and $|\text{Age}_A - \text{Age}_B| \le 2\text{ years}$, system flags as probable duplicate. | Registration Submit | `SOFT_WARNING` | Displays candidate duplicate card with side-by-side comparison. | `REQ-F-005` |
| **BR-REG-005** | **Reversible Atomic Merge Authorization:** Only users with `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN` can execute patient merges. Password confirmation is mandatory. | Merge Request | `CLINICAL_CONFIRM` | Merge aborted if re-authentication fails. All historical records preserved with alias. | `REQ-F-005` |

---

### Category 3: Clinical Observation & Measurement Engine (OBS)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-OBS-001** | **Dual Representation Invariant:** Every laboratory observation row must store: (1) `raw_value`, `raw_unit`, `source_lab_name` AND (2) `canonical_value`, `canonical_unit` (SI). | Observation Save / Ingest | `HARD_BLOCK` | Insert rejected if either raw or canonical representation is missing. | `REQ-F-007` |
| **BR-OBS-002** | **Timestamp Hierarchy Differentiation:** Observations must record `specimen_collection_time` (clinical), `lab_reported_time` (availability), and `system_ingested_time` (audit). If collection time is missing, reporting time is used with explicit flag. | Ingestion Parsing | `PASSIVE_AUDIT` | System auto-populates `specimen_collection_time = lab_reported_time` and sets `FLAG_ESTIMATED_TIME`. | `REQ-F-008` |
| **BR-OBS-003** | **HbA1c Hard Physiological Range:** $$3.0\% \le \text{HbA1c} \le 25.0\% \quad (9\text{ to }241\text{ mmol/mol})$$ Values outside this interval are physically impossible in living humans. | Ingestion / Manual Entry | `HARD_BLOCK` | Row rejected or routed to `quarantined_observations`; never rendered on timeline. | `REQ-F-009` |
| **BR-OBS-004** | **Blood Glucose Hard Physiological Range:** $$10.0\text{ mg/dL} \le \text{Glucose} \le 1500.0\text{ mg/dL} \quad (0.55\text{ to }83.2\text{ mmol/L})$$ | Ingestion / Manual Entry | `HARD_BLOCK` | Row quarantined; error code `ERR_GLUCOSE_OUT_OF_BOUNDS`. | `REQ-F-009` |
| **BR-OBS-005** | **Serum Creatinine & eGFR Bounds:** $$0.2\text{ mg/dL} \le \text{Creatinine} \le 25.0\text{ mg/dL}, \quad 1.0 \le \text{eGFR} \le 180.0\text{ mL/min/1.73m}^2$$ | Ingestion / Manual Entry | `HARD_BLOCK` | Quarantined if outside bounds; prevents skewed renal slope modeling. | `REQ-F-009` |
| **BR-OBS-006** | **Blood Pressure Physiological Bounds:** $$60 \le \text{Systolic BP} \le 260\text{ mmHg}, \quad 40 \le \text{Diastolic BP} \le 160\text{ mmHg}$$ Invariant: $\text{Systolic BP} > \text{Diastolic BP} + 10$. | Vitals Entry / Ingest | `HARD_BLOCK` | If $\text{SBP} \le \text{DBP}$, reject with "Systolic must exceed Diastolic by at least 10 mmHg." | `REQ-F-009` |
| **BR-OBS-007** | **Critical Value Clinical Alert:** If $\text{Glucose} < 50\text{ mg/dL}$ (severe hypoglycemia) or $\text{Glucose} > 400\text{ mg/dL}$ or $\text{SBP} > 180\text{ mmHg}$: | Vitals Entry / Ingest | `CLINICAL_CONFIRM` | Displays high-visibility red badge; requires user confirmation before saving. | `REQ-F-009` |
| **BR-OBS-008** | **Atomic Batch Ingestion Rollback Window:** An entire batch import can be reverted within 24 hours of commit by the uploading user or admin. Rollback cascades to all child observations. | Batch Rollback | `CLINICAL_CONFIRM` | Atomic deletion of all linked observations; timeline cache purged. | `REQ-F-018` |

---

### Category 4: 5-Tier Medication Intelligence (MED)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-MED-001** | **Mandatory Semantic Tier Classification:** Every medication event must be classified into exactly one tier: `1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`. | Medication Event Save | `HARD_BLOCK` | Rejection if tier is omitted or invalid. Tiers are mutually exclusive. | `REQ-F-010` |
| **BR-MED-002** | **Indian Brand-to-Generic Harmonization:** All commercial Indian brand entries must resolve to active chemical ingredients, dosage strengths, and pharmacological class (e.g., "Janumet 50/500" $\to$ Sitagliptin 50mg + Metformin 500mg). | Drug Search / Entry | `PASSIVE_AUDIT` | Auto-populates generic components. If unmapped, allows entry with `FLAG_UNMAPPED_BRAND`. | `REQ-F-011` |
| **BR-MED-003** | **Proportion of Days Covered (PDC) Invariant:** PDC is calculated strictly over Tier 2 (`DISPENSING`) data: $$\text{PDC} = \frac{\sum \text{Covered Days in Window}}{\text{Total Days in Window}}$$ Missing dispensing data must NEVER be imputed as 0% or 100%. If no dispensing data exists, PDC must report `DATA_UNAVAILABLE`. | Adherence Metric Run | `HARD_BLOCK` | Metric calculation aborts if attempting to compute PDC from Tier 1 prescriptions. | `REQ-F-012` |
| **BR-MED-004** | **Therapy Discordance Flagging:** If patient self-report (Tier 4) differs from active prescription (Tier 1) in molecule, dose, or frequency, both records are retained and a discordance alert is generated. | Self-Report Save | `SOFT_WARNING` | Yellow indicator on clinician review card: "Patient reports taking once daily vs prescribed twice daily." | `REQ-F-010` |
| **BR-MED-005** | **Non-Destructive Regimen Modification:** When a clinician discontinues or alters a drug regimen, the previous record's `end_date` is set to the current timestamp. Historical medication rows are NEVER deleted. | Regimen Adjustment | `HARD_BLOCK` | Direct SQL `DELETE` on active medication records is revoked at database level. | `REQ-F-010` |

---

### Category 5: Clinical Decision Support & Safety (CDS)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-CDS-001** | **Default Research / Shadow-Mode Gate:** Machine learning models operate in Tier 1 (Shadow-Mode) by default. Inferences are logged to audit tables but are strictly hidden from clinician UI. | Model Execution | `HARD_BLOCK` | UI rendering of shadow predictions is architecturally disabled in frontend code. | `REQ-F-020` |
| **BR-CDS-002** | **Conformal Prediction Coverage Guarantee:** In Tier 2 (Assistive CDS), any displayed risk alert must output a valid conformal prediction interval with guaranteed marginal coverage $\ge 90\%$. Point predictions without intervals are prohibited. | Warning Generation | `HARD_BLOCK` | System suppresses warning if conformal score calculation fails or coverage $<90\%$. | `REQ-F-021` |
| **BR-CDS-003** | **Data Sufficiency & Abstention Bound:** If a patient has $<2$ HbA1c observations in the past 12 months, or observation gap $>18\text{ months}$, the CDS engine must ABSTAIN from predicting. | CDS Evaluation | `PASSIVE_AUDIT` | Displays neutral notice: "Prediction Abstained: Insufficient historical data." | `REQ-F-021` |
| **BR-CDS-004** | **Mandatory Statutory Non-Device Watermark:** Every decision support card, trajectory visualization, and warning box must display the statutory disclaimer: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."* | UI Card Render | `HARD_BLOCK` | Warning card component fails build/render if watermark element is absent. | `REQ-F-022` |
| **BR-CDS-005** | **Zero Directive Prescribing Commands:** CDS output must NEVER suggest or generate prescriptive text (e.g., "Prescribe Metformin", "Increase Gliclazide to 80mg", "Start Insulin"). Only neutral trajectory forecasts are permitted. | Model Output Parse | `HARD_BLOCK` | Rule engine screens CDS output text; aborts rendering if directive verbs are present. | `REQ-F-020` |

---

### Category 6: Audit, Provenance & Compliance (AUD)

| Rule ID | Rule Statement & Validation Logic | Trigger Event | Level | Failure Consequence | Traced Req |
|:---|:---|:---|:---:|:---|:---|
| **BR-AUD-001** | **Append-Only Immutable Audit Trail:** The `audit_events` table revokes `UPDATE` and `DELETE` privileges for all database users including `postgres` admin. Hash chaining must link each row to previous hash. | Database Write | `HARD_BLOCK` | Any attempt to edit or delete an audit record causes an immediate SQL fatal exception. | `REQ-F-023` |
| **BR-AUD-002** | **DPDP Subject Rights 72-Hour Turnaround:** Requests logged under DPDP Act 2023 (Access, Correction, Erasure) must be fulfilled within $72\text{ hours}$ ($259,200\text{ seconds}$). | Request Ingestion | `PASSIVE_AUDIT` | Automated reminder at 24h; escalation to Clinic Admin at 48h; statutory breach log at 72h. | `REQ-F-024` |
| **BR-AUD-003** | **Statutory Clinical Record Retention Safe Harbor:** In fulfillment of a DPDP "Right to Erasure", clinical records (labs, encounters, prescriptions) cannot be destroyed if subject to National Medical Commission 3-year retention rules. Identifiers are salted/anonymized, but clinical telemetry is preserved. | Erasure Execution | `CLINICAL_CONFIRM` | System pseudonymizes patient PII; retains clinical observations with detached anonymized ID. | `REQ-F-024` |
| **BR-AUD-004** | **Data Residency Invariant:** All persistent databases, backup storage buckets, and model execution containers must reside physically within India (AWS `ap-south-1` / Azure `centralindia`). | Infrastructure Deployment | `HARD_BLOCK` | CloudFormation / Terraform assertion blocks deployment to non-Indian regions. | `REQ-NF-002` |
