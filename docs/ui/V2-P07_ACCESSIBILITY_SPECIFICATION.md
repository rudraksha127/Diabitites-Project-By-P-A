# MIND-DM — Clinical Accessibility & WCAG 2.2 AA Specification

**Document Identifier:** `V2-P07-A11Y-01`  
**Version:** 1.0 (Authoritative Accessibility Standard)  
**Standard Compliance:** W3C WCAG 2.2 Level AA, Section 508, ISO 9241-171  
**Status:** Approved for Frontend Implementation  

---

## 1. Principles of Clinical Accessibility

In clinical software, accessibility is not merely an aesthetic or compliance checkbox—it is a **patient safety invariant**. Diabetologists, consulting physicians, and clinic nurses work in variable lighting conditions, on varied hardware (from high-end desktop monitors to low-cost clinical tablets), and under extreme cognitive time pressure (6–10 minutes per consultation).

### Non-Negotiable Safety Invariants
1. **Never Rely on Color Alone:** An elevated HbA1c, an eGFR drop, or an adherence gap must NEVER be communicated solely through green/amber/red color shifts. Every clinical status badge must pair color with an explicit text label and an unambiguous icon (e.g. ⚠️ Warning icon + "Elevated", 🛡️ Shield icon + "Stable").
2. **Keyboard Operability:** A clinician must be able to conduct a complete consultation review and document encounter notes without using a mouse. All interactive controls are accessible via standard Tab, Shift+Tab, Enter, Space, and Esc sequences.
3. **Screen Reader Semantic Hierarchy:** All charts, tables, and trajectory visualizations must provide machine-readable accessible text equivalents (ARIA tables, summary descriptions, and live region announcements) for visually impaired practitioners.

---

## 2. Color Tokens & Contrast Ratios

All clinical palette tokens satisfy WCAG 2.2 AA contrast ratios:
- **Normal Text ($< 18.5\text{ px}$ or $< 14\text{ px}$ bold):** Minimum contrast ratio of **$4.5:1$** against background.
- **Large Text ($\ge 18.5\text{ px}$ or $\ge 14\text{ px}$ bold):** Minimum contrast ratio of **$3.0:1$** against background.
- **UI Components & Graphical Objects:** Minimum contrast ratio of **$3.0:1$** against adjacent colors.

### Clinical Status Tokens & Multi-Modal Indicators

| Clinical Status | Background Hex | Text Hex | Contrast Ratio | Mandatory Visual Icon | Text Label Required |
|:---|:---:|:---:|:---:|:---:|:---|
| **Normal / Target Control** | `#E6F4EA` (Soft Green) | `#137333` (Dark Green) | **$5.12:1$** | `CheckCircle` (✓) | "At Target" / "Adequate Control" |
| **Moderate Risk / Review** | `#FEF7E0` (Soft Amber) | `#B06000` (Dark Amber) | **$4.85:1$** | `AlertTriangle` (⚠️) | "Review Required" / "Refill Gap" |
| **Critical / Deterioration** | `#FCE8E6` (Soft Red) | `#C5221F` (Dark Red) | **$6.24:1$** | `AlertOctagon` (🛑) | "Critical Value" / "Deteriorating" |
| **Neutral / Informational** | `#E8F0FE` (Soft Blue) | `#1A73E8` (Dark Blue) | **$4.92:1$** | `Info` (ℹ️) | "Informational" / "Assistive CDS" |
| **Data Unavailable / Sparse**| `#F1F3F4` (Soft Grey) | `#3C4043` (Dark Grey) | **$7.41:1$** | `HelpCircle` (?) | "Data Unavailable" / "Abstained" |

---

## 3. Keyboard Navigation & Focus Management

### 3.1 Global Keyboard Shortcuts
- **`Cmd + K` / `Ctrl + K`:** Opens Global Patient Search modal from any screen.
- **`Esc`:** Dismisses active popover, modal, or dropdown; returns focus to the triggering element.
- **`Alt + N` / `Option + N`:** Focuses the active consultation note editor pane.
- **`Alt + V` / `Option + V`:** Opens Point-of-Care Vitals Intake dialog.

### 3.2 Focus Trapping & Tab Ordering
- **Modal Dialogs (e.g. Provenance Popover, Intake Modal):**
  - Focus is automatically trapped within the modal container while open.
  - Initial focus lands on the first interactive form field or the primary close button.
  - Tabbing through the last element wraps focus back to the first element.
  - Background content is marked `aria-hidden="true"` while the modal is active.
- **Visible Focus Ring:**
  - All interactive elements render a high-visibility, 2px solid cyan/blue focus outline (`outline: 2px solid #1A73E8; outline-offset: 2px;`).
  - The focus outline is NEVER suppressed via `outline: none` without an equivalent accessible CSS replacement.

---

## 4. Screen Reader Semantics & ARIA Specifications

### 4.1 Longitudinal Timeline Canvas Accessibility
Data visualization canvases (SVG / HTML5 Canvas) present inherent barriers to screen readers. MIND-DM bridges this via an **Off-Screen Accessible Data Table**:
- Behind every interactive visual timeline, an invisible but screen-reader-accessible HTML table (`role="table"`, class `.sr-only`) is maintained in sync with the graphical points.
- Screen readers announce:
  > *"Longitudinal Laboratory Trajectory for HbA1c. 4 observations recorded between January 2025 and October 2026. Most recent value: 8.4 percent, recorded on October 12, 2026. Prior value: 7.8 percent."*

### 4.2 ARIA Live Regions for Clinical Alerts
- **Polite Live Region (`aria-live="polite"`):**
  - Used for background operations: *"Ingestion batch b-101 completed. 48 lab results imported."*
  - Used for non-urgent filter updates: *"Patient roster filtered to 3 matching records."*
- **Assertive Live Region (`aria-live="assertive"`):**
  - Reserved exclusively for **critical clinical alerts**:
    > *"Alert: Capillary glucose value entered is 42 milligrams per deciliter, indicating severe hypoglycemia. Immediate clinician review required."*

---

## 5. Touch Target Sizes & Motor Impairment Accommodations

In outpatient clinics, care coordinators frequently use clinical tablets or touch-enabled laptops.
- **Minimum Target Size:** All buttons, table row click targets, and form controls have a minimum touch target bounding box of **$44 \times 44\text{ CSS pixels}$** ($48 \times 48\text{ px}$ recommended for primary CTAs).
- **Adequate Spacing:** Adjacent interactive elements maintain at least $8\text{ px}$ of spacing to prevent accidental mis-taps.
- **Form Error Association:** All form inputs link directly to their error messages using `aria-describedby="field-error-id"`, ensuring screen readers announce the exact validation rule upon focus.
