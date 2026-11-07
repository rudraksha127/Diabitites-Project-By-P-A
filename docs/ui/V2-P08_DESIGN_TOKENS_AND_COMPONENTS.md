# MIND-DM — Design Tokens & Component Library

**Document Identifier:** `V2-P08-TOK-01`  
**Version:** 1.0 (Authoritative Design System Tokens)  
**Standard Compliance:** Tailwind CSS v4, W3C Design Tokens Community Group (DTCG)  
**Status:** Approved for Frontend Implementation  

---

## 1. Design Token Architecture & CSS Custom Properties

MIND-DM utilizes semantic design tokens declared as CSS custom properties (`:root`) and integrated into Tailwind CSS. This guarantees consistent spacing, contrast ratios, and instant theme portability across clinical workstations.

```css
:root {
  /* Brand & Neutral Palette */
  --color-brand-primary: #0F52BA;        /* Deep Sapphire - Clinical trust, authoritative */
  --color-brand-primary-hover: #0A3C8A;
  --color-brand-accent: #008080;         /* Deep Teal - Non-distracting focus */
  --color-surface-bg: #F8F9FA;           /* Off-white background - reduces glare */
  --color-surface-card: #FFFFFF;         /* White card containers */
  --color-surface-border: #E2E8F0;       /* Crisp border separator */
  --color-text-primary: #0F172A;         /* Slate 900 - High legibility body text */
  --color-text-secondary: #475569;       /* Slate 600 - Captions and secondary metadata */
  --color-text-muted: #94A3B8;           /* Slate 400 - Disabled text / placeholders */

  /* Clinical Status Palette (WCAG 2.2 AA Verified) */
  --status-stable-bg: #E6F4EA;
  --status-stable-text: #137333;
  --status-stable-border: #A8DAB5;

  --status-review-bg: #FEF7E0;
  --status-review-text: #B06000;
  --status-review-border: #FCD34D;

  --status-critical-bg: #FCE8E6;
  --status-critical-text: #C5221F;
  --status-critical-border: #F87171;

  --status-info-bg: #E8F0FE;
  --status-info-text: #1A73E8;
  --status-info-border: #93C5FD;

  /* Typography Scale */
  --font-family-clinical: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-family-mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;

  /* Elevation Shadows */
  --shadow-card: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px -1px rgba(0, 0, 0, 0.05);
  --shadow-popover: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1);
  --shadow-modal: 0 20px 25px -5px rgba(0, 0, 0, 0.15), 0 8px 10px -6px rgba(0, 0, 0, 0.1);

  /* Border Radii */
  --radius-sm: 4px;
  --radius-md: 6px;
  --radius-lg: 8px;
  --radius-full: 9999px;
}
```

---

## 2. Typography & Tabular Figure Standards

In clinical charts, numbers (e.g. `8.4%`, `138/84`, `64 mL/min`) must align vertically without jitter during real-time filtering or updates.
- **Tabular Figures Invariant:** All clinical lab values, vitals, and dates must be rendered with `font-variant-numeric: tabular-nums;` (Tailwind class: `tabular-nums`).

| Scale Step | Font Size | Line Height | Font Weight | Typical Usage |
|:---|:---:|:---:|:---:|:---|
| `text-xs` | $12\text{ px}$ | $16\text{ px}$ | Regular (400) / Medium (500) | Secondary metadata, dates, units, disclaimer text |
| `text-sm` | $14\text{ px}$ | $20\text{ px}$ | Regular (400) / Semi-bold (600) | Form inputs, table cells, navigation links |
| `text-base` | $16\text{ px}$ | $24\text{ px}$ | Regular (400) / Medium (500) | Primary narrative text, encounter notes |
| `text-lg` | $18\text{ px}$ | $28\text{ px}$ | Semi-bold (600) | Card headers, patient banner name |
| `text-2xl` | $24\text{ px}$ | $32\text{ px}$ | Bold (700) | High-density metric values (e.g. `8.4%`, `136/84`) |

---

## 3. Core Component Specifications

### 3.1 Component: High-Density Glanceable Metric Card (`<GlanceMetricCard />`)

```tsx
interface GlanceMetricCardProps {
  title: string;
  primaryValue: string;
  unit: string;
  delta?: {
    value: string;
    direction: 'up' | 'down' | 'neutral';
    label: string;
  };
  status: 'stable' | 'review' | 'critical' | 'neutral' | 'sparse';
  secondaryText: string;
  icon: React.ReactNode;
  testId: string;
}
```
- **Visual Appearance:** Compact card ($180 \times 96\text{ px}$), white background, $1\text{ px}$ border, subtle shadow.
- **Behavior:** Hover applies very subtle border contrast (`border-slate-300`); non-clickable unless explicitly linked to deep dive.
- **Accessibility:** Header and value bound with `aria-labelledby`.

---

### 3.2 Component: Longitudinal Trajectory Canvas (`<LongitudinalCanvas />`)

```tsx
interface LongitudinalCanvasProps {
  patientId: string;
  observations: Array<{
    id: string;
    type: 'hba1c' | 'egfr' | 'glucose' | 'bp';
    specimenTime: string;
    canonicalValue: number;
    rawUnit: string;
    rawLabName: string;
  }>;
  medicationEvents: Array<{
    id: string;
    brandName: string;
    genericConcept: string;
    tier: 1 | 2 | 3 | 4 | 5;
    startDate: string;
    endDate?: string;
  }>;
  timeWindowMonths: 6 | 12 | 24 | 'all';
  onNodeClick: (observationId: string) => void;
}
```
- **Visual Tracks:**
  - **Upper Track (70% height):** Continuous dual-axis plot (Left Y: HbA1c $\%$; Right Y: eGFR $mL/min/1.73m^2$). Reference bands shaded in very soft neutral grey ($eGFR \ge 90, 60-89, <60$).
  - **Lower Track (30% height):** Medication swimlane bars showing duration and supply coverage.
- **Interaction:** Hovering a point reveals tooltip with collection date and laboratory name. Clicking triggers `onNodeClick`.

---

### 3.3 Component: One-Click Provenance Popover (`<ProvenanceModal />`)

```tsx
interface ProvenanceModalProps {
  observationId: string;
  isOpen: boolean;
  onClose: () => void;
  provenance: {
    rawTestName: string;
    rawValue: string;
    rawUnit: string;
    sourceLabName: string;
    specimenCollectionTime: string;
    labReportedTime: string;
    reportingPathologist: string;
    documentUrl?: string;
    sha256Hash: string;
  };
}
```
- **Visual Appearance:** Centered modal or anchored popover ($420\text{ px}$ width), elevated shadow (`--shadow-popover`), frosted backdrop.
- **Contents:** Displays raw un-transformed laboratory values, verified collection timestamp, cryptographic hash of raw PDF report, and view original PDF document button.
- **Focus Management:** Focus is trapped on open; `Esc` key closes popover.

---

### 3.4 Component: Assistive Conformal CDS Warning Card (`<CdsWarningCard />`)

```tsx
interface CdsWarningCardProps {
  warningId: string;
  projectedMetric: string;
  conformalInterval: [number, number]; // e.g. [8.6, 9.3]
  coverageLevel: number; // e.g. 0.90 (90%)
  contributingFactors: string[];
  onAcknowledge: (warningId: string) => void;
  onDismiss: (warningId: string, reason: string) => void;
}
```
- **Visual Styling:** Soft amber background (`#FEF7E0`), dark amber left accent border ($4\text{ px}$ solid `#B06000`), clear alert triangle icon.
- **Regulatory Watermark:** Mandatory embedded footer: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."*
- **Action Buttons:**
  - `[Acknowledge]`: Green checkmark button.
  - `[Dismiss / Override]`: Subdued button opening clinical reason prompt.
