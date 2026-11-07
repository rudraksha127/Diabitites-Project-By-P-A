# V2-P38 Completion Report: Patient Registry and Longitudinal Record

**Prompt ID:** `V2-P38`  
**Phase:** 6 — Application Foundation, QA & Pilot Launch  
**Stage:** 39 of 49  
**Status:** COMPLETE & VERIFIED  
**Date:** 2026-11-07  
**Decision Reference:** ADR-022 (Decision D-033)  
**Acceptance Gate:** *"No silent patient merge; wrong-patient correction is auditable; every timeline row shows source/time context."*

---

## 1. Executive Summary

Prompt **V2-P38** implements the production-grade Patient Registry, Anti-Silent Merge Duplicate Governance, and Longitudinal Health Record Timeline for MIND-DM (Medication-Aware Longitudinal Diabetes Management System).

In outpatient diabetes care across Indian clinical settings, patient identification is plagued by shared mobile phone numbers (>35% of families share a single contact number), transliterated names, and fragmented lab visits across independent diagnostic providers. Automatically merging records based on telephone number or partial name matching represents a catastrophic clinical safety hazard—potentially cross-contaminating insulin titration curves, eGFR renal stages, or allergy profiles across family members.

To permanently eliminate this failure mode, V2-P38 establishes:
1. **The Anti-Silent Merge Invariant:** Automated background deduplication scripts are strictly prohibited from merging patient entities. Potential duplicates are detected deterministically and probabilistically, but placed into an isolated queue requiring explicit human clinical review.
2. **Medical Authority & Dual-Role Governance:** Only authenticated users holding `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN` can execute patient merges, requiring mandatory documented clinical rationale (`reason` $\ge 15$ chars).
3. **Auditable Wrong-Patient Correction:** Mistakenly merged records can be unmerged without data loss, restoring original identifiers, re-associating encounters, and appending tamper-evident SHA-256 audit ledger records. Misassigned encounters can similarly be reassigned to the true patient with full audit lineage.
4. **4-Tier Decoupled Timestamps & Certified Provenance:** Observations in the longitudinal timeline decouple `effective_time` (sample drawn), `recorded_time` (lab certified), `received_time` (system ingested), and `available_time` (clinician queried), ensuring complete evidentiary transparency under US FDA 520(o) and CDSCO Medical Device Rules 2017 (`is_diagnostic: false`).
5. **DPDP Act 2023 Phone Hashing & Masking:** Raw phone numbers are masked for display (`+91 98*** **210`) and indexed securely via salt-keyed HMAC-SHA256 digests.

---

## 2. Invariants & Architectural Guarantees

| Invariant / Rule | Rule ID | Enforcement Mechanism | Failure Response |
| :--- | :--- | :--- | :--- |
| **Anti-Silent Merge** | `BR-REG-003` / `BR-REG-004` | Algorithmic scoring queues candidates (`POTENTIAL_DUPLICATE`); no write merges patient state without human sign-off. | Silent merge denied by design; background jobs never mutate patient pointers. |
| **Medical Authority for Merges** | `BR-REG-005` | Endpoint RBAC checks `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN` and validates justification length $\ge 15$ characters. | `403 Forbidden` for non-RMP/Admin; `422 Unprocessable Content` if reason $<15$ chars. |
| **Auditable Wrong-Patient Correction** | `BR-REG-006` / `BR-REG-007` | Unmerge restores target entity, reassigns encounters, logs SHA-256 chained audit ledger entry with operator identity. | Reassignment blocked if target patient doesn't exist (`404`); audit trail is immutable. |
| **4-Tier Decoupled Timestamps** | `BR-REG-008` | `TimelineEventResponse` enforces distinct fields: `effective_time`, `recorded_time`, `received_time`, and `available_time`. | Temporal validation flags retro-dated entries; preserves clinical latency transparency. |
| **Non-Device CDS Watermark** | FDA 520(o) / CDSCO 2017 | Every registry/timeline endpoint response and UI view embeds `is_diagnostic: false` and statutory warning banner. | Client UI renders amber warning badge and advisory text on every timeline event. |
| **DPDP Act 2023 Privacy** | Sec. 8(5) / Sec. 9 | Phone numbers are masked in API outputs (`+91 98*** **210`) and searched via HMAC-SHA256 phone hash index. | Plaintext phone numbers never exposed in audit logs, timeline rows, or export streams. |

---

## 3. Core Deliverables & Implementation Details

### 3.1 Backend Registry Engine (`src/mind_dm/registry/`)
- [`models.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/registry/models.py):
  - `PatientCreate`, `PatientResponse`, `PatientSummary`: Pydantic V2 schemas with phone masking and strict validation.
  - `DuplicateCandidateResponse`, `DuplicateMatchType`: Models for deterministic (`PHONE_EXACT`, `ABHA_EXACT`) and probabilistic (`NAME_DOB_SIMILAR`) duplicate candidates.
  - `MergeRequest`, `MergeResponse`, `UnmergeRequest`, `ReassignEncounterRequest`: Governance transaction payloads.
  - `EncounterCreate`, `EncounterResponse`: Outpatient clinical encounters with signing state.
  - `TimelineEventResponse`, `PatientTimelineResponse`: 4-tier timestamped observation records with certified lab provenance and canonical units.
- [`service.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/registry/service.py):
  - `PatientRegistryService`: High-performance registry service managing multi-tenant patient graphs.
  - `compute_phone_hash`: Salted HMAC-SHA256 deterministic index for privacy-preserving search.
  - `mask_phone`: Masking helper generating compliant `+91 98*** **210` representations.
  - `register_patient`: Validates tenant isolation, detects duplicate candidates, and records audit ledger entries.
  - `merge_patients`: Validates RMP/Admin role, moves active encounters to target, flags source as merged, logs SHA-256 audit entry.
  - `unmerge_patients`: Restores source patient status, unlinks merged encounters, and appends corrective audit entry.
  - `reassign_encounter`: Corrects misattributed clinical encounters with complete audit trail.
  - `get_patient_timeline`: Compiles chronological timeline rows with 4-tier timestamps, biological plausibility verification, and certified laboratory provenance.

### 3.2 REST API Endpoints (`src/mind_dm/api/routes/patients.py`)
- `GET /api/v1/patients`: Paginated patient directory search with status filtering (`ACTIVE`, `MERGED`, `ALL`).
- `POST /api/v1/patients`: Patient registration with automatic duplicate candidate indexing.
- `GET /api/v1/patients/duplicates/pending`: Queue of candidate duplicates awaiting human review.
- `POST /api/v1/patients/merge`: RMP/Admin-authorized merge with mandatory clinical justification.
- `POST /api/v1/patients/unmerge`: Corrective unmerge operation with audit ledger recording.
- `GET /api/v1/patients/{patient_id}`: Comprehensive patient summary.
- `GET /api/v1/patients/{patient_id}/timeline`: Chronological longitudinal timeline with 4-tier timestamps.
- `GET /api/v1/patients/{patient_id}/encounters`: Encounter history.
- `POST /api/v1/patients/{patient_id}/encounters`: Register outpatient encounter.
- `POST /api/v1/encounters/{encounter_id}/reassign`: Wrong-patient encounter reassignment.
- `POST /api/v1/encounters/{encounter_id}/sign`: RMP encounter sign-off.

### 3.3 TypeScript Client & Frontend UI (`frontend/src/`)
- [`frontend/src/api/types.ts`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/api/types.ts) & [`frontend/src/api/client.ts`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/api/client.ts):
  - Comprehensive TypeScript interfaces and typed API client methods matching all backend registry schemas.
- [`frontend/src/components/patient/PatientDirectory.tsx`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/components/patient/PatientDirectory.tsx):
  - Directory search view with responsive debounced search, status badges, and duplicate review queue badge trigger.
- [`frontend/src/components/patient/DuplicateReviewModal.tsx`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/components/patient/DuplicateReviewModal.tsx):
  - Clinical comparison modal showing Candidate A vs Candidate B side-by-side with match score, shared attributes, mandatory clinical rationale textarea ($\ge 15$ characters), and explicit "Confirm Clinical Merge" action.
- [`frontend/src/components/patient/LongitudinalTimelineView.tsx`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/components/patient/LongitudinalTimelineView.tsx):
  - Chronological longitudinal timeline displaying observation code, dual values (raw vs canonical), certified laboratory provenance (NABL accredited facility, SHA-256 PDF hash), 4-tier decoupled timestamps, out-of-range alerts, and non-device CDS watermark banner.
- [`frontend/src/App.tsx`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/frontend/src/App.tsx):
  - Navigation tab wiring allowing switching between Clinical Consultation Workspace, Patient Directory, and Longitudinal Record.

---

## 4. Verification Evidence

### 4.1 Python Unit & Integration Tests (12/12 Passing)
```
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_patient_registration_and_phone_hashing PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_duplicate_detection_deterministic_phone PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_anti_silent_merge_invariant PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_merge_patients_authorized_rmp PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_merge_patients_unauthorized_fails PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_merge_patients_validation_error PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_unmerge_patients_restores_state_and_audits PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_reassign_encounter_wrong_patient_correction PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_longitudinal_timeline_four_tier_timestamps PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_longitudinal_timeline_certified_provenance PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_out_of_bounds_biological_plausibility PASSED
tests/registry/test_v2_p38_patient_registry_and_timeline.py::test_non_device_cds_status_in_timeline PASSED
============================== 12 passed in 0.66s ==============================
```

### 4.2 Frontend Vitest Tests (11/11 Passing)
```
✓ src/tests/PatientRegistry.test.tsx (3 tests)
  ✓ renders Patient Directory with patient records and search bar
  ✓ renders Duplicate Review Modal with candidate comparison and handles merge
  ✓ renders Longitudinal Timeline with 4-tier timestamps and non-device CDS watermark
✓ src/tests/DesignSystem.test.tsx (4 tests)
✓ src/tests/RiskScoreCard.test.tsx (4 tests)
Test Files  3 passed (3)
     Tests  11 passed (11)
  Duration  1.65s
```

### 4.3 TypeScript Production Build (`npm run build`)
```
vite v5.4.14 building for production...
transforming...
✓ 1640 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.82 kB │ gzip:  0.44 kB
dist/assets/index-D7U0EksB.css   18.78 kB │ gzip:  4.12 kB
dist/assets/index-BRl6G4g_.js   239.51 kB │ gzip: 74.80 kB
✓ built in 2.05s
```

### 4.4 Repository Total Test Count
- **Python Pytest Suite:** 566 tests passing.
- **Frontend Vitest Suite:** 11 tests passing.
- **Total Passing Automated Tests:** 577 tests.

---

## 5. Architectural & Traceability Compliance

- **Architecture Decision Record:** [`docs/adr/ADR-022_PATIENT_REGISTRY_DUPLICATE_GOVERNANCE_AND_LONGITUDINAL_TIMELINE.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/adr/ADR-022_PATIENT_REGISTRY_DUPLICATE_GOVERNANCE_AND_LONGITUDINAL_TIMELINE.md) (Decision **D-033**).
- **Technical Specification:** [`docs/architecture/V2-P38_PATIENT_REGISTRY_AND_TIMELINE_SPECIFICATION.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/V2-P38_PATIENT_REGISTRY_AND_TIMELINE_SPECIFICATION.md).
- **Decisions Log:** Updated `docs/execution/DECISIONS.md` with D-033.
- **Requirement Traceability:** Updated `docs/execution/REQUIREMENT_TRACEABILITY.csv` with `REQ-REG-001`, `REQ-REG-002`, `REQ-OBS-001`, `REQ-OBS-002`.
- **Project State:** Updated `docs/execution/PROJECT_STATE.md` (Stage 39/49, 79.59% completion).
- **Work Log:** Updated `docs/execution/WORK_LOG.md`.
- **System Documentation:** Updated `README.md` progress matrix and badges.

---

## 6. Acceptance Gate Verification
- [x] **No silent patient merge:** Potential duplicates generate queue items; no automated background process merges patients without human review.
- [x] **Wrong-patient correction is auditable:** Unmerge and encounter reassignment operations preserve original data and append SHA-256 chained audit ledger entries.
- [x] **Every timeline row shows source/time context:** 4-tier decoupled timestamps (`effective_time`, `recorded_time`, `received_time`, `available_time`) and certified lab provenance (facility, system, report SHA-256) are embedded in every observation row.
- [x] **Statutory non-device CDS disclaimer:** `is_diagnostic: false` rendered on every timeline record.
