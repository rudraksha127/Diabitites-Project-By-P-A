# ADR-004: Client Topology (Web SPA vs PWA vs Native Mobile)

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Frontend Architect & Product Designer
- **Related prompt/requirement:** V2-P07, V2-P08, REQ-F-013, REQ-NF-003, REQ-NF-006
- **Reviewers:** Lead Clinical Specialist, Full-Stack Lead

---

## 1. Context
Outpatient diabetologists in India conduct consultations primarily using desktop workstations, laptops, or clinic tablets. We need to decide whether the primary client application should be a Web Single Page Application (SPA), a Progressive Web App (PWA), or a Native Mobile App (iOS/Android).

---

## 2. Decision Drivers
- **Clinical Ergonomics:** Multi-year longitudinal trajectories require high screen real estate ($1920 \times 1080$ or $1440 \times 900$) to evaluate HbA1c, eGFR, and medications simultaneously.
- **Render Latency:** Initial Meaningful Paint $<1.5\text{ seconds}$ on 4G connections.
- **Cross-Platform Deployment:** Frictionless deployment across clinic Windows PCs, MacBooks, and clinical iPads without app store review cycles.
- **Accessibility:** Conformance to WCAG 2.2 Level AA.

---

## 3. Options Considered
1. **Option A: Native Mobile App (Swift / Kotlin or Flutter):**
   - *Rejected for MVP:* Diabetologists do not evaluate complex multi-year timelines on 6-inch phone screens during clinical consultations. High development cost of maintaining dual native codebases.
2. **Option B: Web Single Page Application (React 18+, TypeScript, Tailwind CSS):**
   - *Accepted for MVP Core:* Native desktop browser experience, responsive SVG canvas scaling, zero-install deployment via URL, deep linking support.
3. **Option C: Progressive Web App (PWA) with Offline Caching:**
   - *Accepted as Phase 2 Extension:* Specifically tailored for the optional Patient Contribution Portal (`MOD-OPT-01`) for self-monitoring blood glucose (SMBG) logs.

---

## 4. Decision
We adopt **Option B (Web SPA)** as the authoritative MVP client for clinicians and care coordinators. The application is built using React 18+, TypeScript, and Tailwind CSS. The patient-facing portal is planned as a PWA in Phase 2.

---

## 5. Consequences
- **Positive:** Rapid feature iteration; instant updates without app store delays; responsive layout adapts cleanly from 24" monitors down to clinical tablets.
- **Negative:** Requires active network connectivity for clinical consultations (mitigated by lightweight JSON payloads and Redis timeline caching).
- **Reversibility:** High. Component library is fully decoupled and can be wrapped in Electron or Tauri for offline clinic kiosks if required.

---

## 6. Validation
Validated via interactive standalone prototype (`docs/ui/prototype/index.html`) demonstrating responsive layout across Desktop, Tablet, and Mobile viewports.
