# ADR-022: Patient Registry, Anti-Silent Merge Governance, and Longitudinal Record Provenance

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Clinical Systems Architect & Lead Security Engineer
- **Related prompt/requirement:** V2-P38, REQ-REG-001, REQ-REG-002, REQ-OBS-001, REQ-OBS-002, D-033
- **Reviewers:** Chief Medical Officer, Lead Security Engineer, Regulatory Affairs Lead

---

## 1. Context & Business Drivers

In Indian outpatient diabetology, patient records are frequently fragmented across disparate hospital management systems, paper prescription slips, and private laboratories. Patients often share family mobile numbers or register under slightly different name spellings (e.g., "Vikram Malhotra" vs "Vikram K. Malhotra").

Two critical clinical hazards arise:
1. **Silent Merge Data Corruption (Fatal Safety Hazard):** Automated deduplication scripts that silently merge records based on matching phone numbers risk combining data of spouses, parents, and children who share a single handset. Merging glycemic records of an insulin-dependent diabetic with a non-diabetic family member would corrupt decision-support calculations and lead to inappropriate medication escalation.
2. **Loss of Temporal Provenance (Time-Leakage Hazard):** Electronic health records that conflate the date of blood specimen collection (`effective_time`) with the date of laboratory report upload (`recorded_time`) or clinician consultation (`available_time`) introduce fatal time distortion into longitudinal trajectory evaluation and feature engineering.
3. **Irreversible Chart Errors:** If clinical staff mistakenly merge two records or document an encounter under the wrong patient account, an auditable, non-destructive correction mechanism is required under NMC 2023 regulations.

---

## 2. Options Considered

### Duplicate Resolution Architecture
- **Option A: Automated Background Deduplication & Silent Merging**  
  *Pros:* Eliminates duplicate rows without manual staff effort.  
  *Cons:* Unacceptable clinical safety hazard. In India, over 35% of outpatient families share primary contact numbers. Automated merging without human clinical confirmation violates patient safety and regulatory standards. **REJECTED**.
- **Option B: Deterministic Candidate Flagging with Human-in-the-Loop Confirmation & Reversible Unmerge**  
  *Pros:* Identifies duplicate candidates via deterministic phone hashing (`phone_hash` + `year_of_birth`) and probabilistic phonetic matching; flags candidates in a clinical review queue; strictly forbids silent merging; requires RMP or Clinic Admin authorization with auditable clinical rationale; supports full unmerge correction.  
  *Outcome:* **ACCEPTED**.

### Longitudinal Timeline Time Representation
- **Option A: Single System Ingestion Timestamp**  
  *Pros:* Simple database schema.  
  *Cons:* Obscures reporting delays and distorts trajectory modeling; violates clinical audit standards. **REJECTED**.
- **Option B: 4-Tier Decoupled Temporal Architecture with Dual Value Representation**  
  *Pros:* Decouples biological draw time (`effective_time`), lab certification time (`recorded_time`), system ingestion (`received_time`), and clinician query visibility (`available_time`). Preserves original raw strings alongside canonical SI units.  
  *Outcome:* **ACCEPTED**.

---

## 3. Decision (D-033)

We formally establish the MIND-DM Patient Registry, Duplicate Governance, and Longitudinal Record Architecture:

1. **Anti-Silent Merge Invariant:**
   - The platform strictly prohibits automated background merging.
   - When registration or batch import detects matching criteria (identical tenant-salted `phone_hash` and `year_of_birth` per `BR-REG-003`, or name similarity $\ge 0.70$ with age difference $\le 2$ years per `BR-REG-004`), the record is flagged with `DUPLICATE_CANDIDATE` and routed to the human review queue.
   - Both patient records remain active and distinct until explicitly merged by an authorized clinician.

2. **Authorized Human Merge & Record Linking:**
   - Patient merges (`POST /api/v1/patients/merge`) strictly require `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN`. Care coordinators or unauthenticated users are denied (`403 Forbidden`).
   - A mandatory auditable clinical justification is required ($\ge 5$ characters).
   - The source patient record is marked `status="MERGED"` and links to `merged_into_patient_id`, preserving historical provenance. An immutable event `PATIENTS_MERGED` is recorded in the cryptographic audit ledger.

3. **Auditable Wrong-Patient Correction Workflows:**
   - Unmerge correction (`POST /api/v1/patients/unmerge`): Restores mistakenly merged records to `ACTIVE` status and writes an auditable `PATIENT_UNMERGED` ledger entry.
   - Encounter reassignment (`POST /api/v1/encounters/{id}/reassign`): Enables transferring consultation encounters documented under the wrong patient account to the correct patient with clinical justification and immutable audit logging (`ENCOUNTER_REASSIGNED`).

4. **Longitudinal Timeline with 4-Tier Timestamps & Source Provenance:**
   - Every timeline observation strictly presents:
     * Certified Source Lab Provenance: `source_lab_name`, `source_system`, and SHA-256 PDF artifact hash.
     * Dual Value Representation: Original report string (`raw_value`, `raw_unit`) and normalized SI standard (`canonical_value`, `canonical_unit`).
     * 4-Tier Decoupled Timestamps: `effective_time`, `recorded_time`, `received_time`, and `available_time`.
     * Freshness Indicators: `days_since_observation` and 3-tier status (`CURRENT` < 90d, `MODERATE` 90–180d, `STALE` > 180d).
     * Biological Out-of-Bounds Flagging based on validated clinical boundaries.
   - Root response envelope enforces permanent statutory non-device CDS disclaimers (`is_diagnostic_device: false`).

---

## 4. Consequences & Invariants

- **Safety Gate Satisfaction:** No silent patient merge occurs under any circumstance.
- **NMC Regulatory Compliance:** Wrong-patient corrections, unmerges, and encounter reassignment are permanently traceable in the cryptographic audit ledger.
- **Glanceable Timeline Verification:** Every timeline row displays full source lab provenance and 4-tier time context.
- **Automated Verification:** Verified via automated pytest suite `tests/registry/test_v2_p38_patient_registry_and_timeline.py` (12 tests) and Vitest suite `frontend/src/tests/PatientRegistry.test.tsx` (3 tests). Repo-wide: 577 tests passing (100%).
