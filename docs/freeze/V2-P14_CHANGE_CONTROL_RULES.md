# MIND-DM — Change-Control Governance & Engineering Protocol

**Document Identifier:** `V2-P14-CCR-01`  
**Classification:** Engineering Governance & Quality Standard  
**Target Baseline:** Frozen System Specifications v1.0  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Objectives & Scope

Now that the MIND-DM system specification baseline (Phases 1–3) is formally frozen, this document establishes the **Change-Control Protocol** to govern all future modifications. Uncontrolled changes to data schemas, clinical invariants, or regulatory boundaries introduce severe clinical and legal risks.

---

## 2. Change Classification Taxonomy

Any proposed change to the codebase or documentation must be classified into one of three tiers:

```
+----------------------------------------------------------------------------------------------------+
|                                    CHANGE CLASSIFICATION TIERS                                     |
+--------------------------+----------------------------------+--------------------------------------+
| TIER 1: ARCHITECTURAL    | TIER 2: CONTRACT EXTENSION       | TIER 3: INTERNAL BUGFIX              |
| & REGULATORY MUTATION    | & WORKFLOW ENHANCEMENT           | & REFACTORING                        |
+--------------------------+----------------------------------+--------------------------------------+
| • Schema modifications   | • New optional API fields        | • Internal logic bugfixes            |
| • Invariant adjustments  | • New non-breaking query params  | • Performance optimizations          |
| • Regulatory status claim| • UI dashboard component tweaks  | • Code cleanups / typing             |
| • Security / RLS policies| • New synthetic test fixtures    | • Documentation typos                |
+--------------------------+----------------------------------+--------------------------------------+
| APPROVAL REQUIRED:       | APPROVAL REQUIRED:               | APPROVAL REQUIRED:                   |
| CTO + Clinical Lead      | Tech Lead + Module Owner         | Standard PR Peer Review              |
| Formal ADR Amendment     | Backward-compatibility test      | Automated CI Pass                    |
+--------------------------+----------------------------------+--------------------------------------+
```

---

## 3. Tier 1 Change-Control Procedure (Strict Governance)

Tier 1 changes affect core invariants (INV-01 to INV-06), database schemas, or regulatory posture:
1. **Change Proposal Draft:** Author an Architectural Decision Record amendment (`docs/adr/ADR-XXX.md`) stating:
   - Problem Statement and Business Driver.
   - Alternatives considered and trade-off analysis.
   - Safety impact analysis on clinical patients and RMP workflows.
2. **Clinical & Regulatory Review:** Review by the Principal Systems Architect and the Clinical Safety Lead.
3. **Database Migration Verification:** If schema is modified, an Alembic expand/contract script with verified rollback must be authored and tested against staging data.
4. **Regression Gate:** The full automated test suite must run and pass with zero regressions.
5. **Formal Approval:** Documented sign-off recorded in `docs/execution/WORK_LOG.md` and `PROJECT_STATE.md`.

---

## 4. Protected Assets & Invariant Guards

The following files and invariants are **PROTECTED** and cannot be altered by standard feature PRs:
1. **Statutory Non-Device Disclaimer:** Cannot be removed or modified to imply diagnostic autonomy.
2. **5-Tier Medication Semantic Hierarchy:** Cannot be compressed into a single binary flag.
3. **4-Tier Decoupled Timestamps:** Must not be collapsed into an overloaded `timestamp` column.
4. **PostgreSQL Row-Level Security:** Policies must never be disabled or bypassed with `NO FORCE ROW LEVEL SECURITY`.
5. **Data Sovereignty:** Primary infrastructure must remain pinned to AWS Mumbai (`ap-south-1`).

---

## 5. Semantic Versioning & Git Release Tagging

- **Major (X.0.0):** Breaking API changes, major schema migrations, or new clinical regulatory indications.
- **Minor (0.X.0):** Backward-compatible new endpoints, new model configurations in shadow mode, or UI feature additions.
- **Patch (0.0.X):** Backward-compatible bugfixes, performance enhancements, and security hotfixes.
- **Git Tagging Standard:** Every production release or frozen phase gate is tagged (e.g. `v1.0-spec-freeze`, `v1.1-data-platform-ready`).
