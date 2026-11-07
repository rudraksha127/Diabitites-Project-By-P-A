# MIND-DM — Test ID & UI Automation Strategy

**Document Identifier:** `V2-P07-AUTO-01`  
**Version:** 1.0 (Authoritative QA & Automation Standard)  
**Standard Compliance:** Playwright / Cypress Best Practices, WCAG Axe-core  
**Status:** Approved for QA Implementation  

---

## 1. Automation Philosophy & Selector Hierarchy

To ensure tests are resilient to layout redesigns, styling updates, and framework migrations, MIND-DM adopts the standard W3C Testing Selector Hierarchy:
1. **First Preference:** Accessible Semantic Roles (`page.getByRole('button', { name: 'Save Vitals' })`).
2. **Second Preference:** Semantic Labels & Placeholders (`page.getByLabel('Systolic BP')`).
3. **Third Preference (Deterministic Anchor):** Dedicated, permanent `data-testid` attributes (`page.getByTestId('vitals-sbp-input')`).
4. **Strictly Prohibited:** Fragile CSS class selectors (`.btn-primary-v2`), raw DOM indices (`div > div:nth-child(3)`), or localization-dependent text strings for technical verification.

---

## 2. Deterministic `data-testid` Naming Grammar

All `data-testid` values follow a strict kebab-case hierarchical pattern:

$$\text{data-testid} = \langle\text{scope}\rangle\text{-}\langle\text{component}\rangle\text{-}\langle\text{element-type}\rangle[\text{-}\langle\text{qualifier}\rangle]$$

### Grammar Breakdown
- **`<scope>`:** Functional area or page context (e.g., `nav`, `patient`, `timeline`, `vitals`, `med`, `ingestion`, `merge`, `cds`, `dpdp`).
- **`<component>`:** The specific module or card (e.g., `roster`, `summary`, `canvas`, `form`, `batch`, `provenance`).
- **`<element-type>`:** Standardized control descriptor:
  - `-btn`: Action button
  - `-input`: Text, number, or tel input
  - `-select`: Dropdown selection
  - `-checkbox`: Toggle or checkbox
  - `-card`: Display container or metric card
  - `-modal`: Dialog or overlay popover
  - `-table`: Data table
  - `-badge`: Status badge or alert pill
  - `-err`: Inline error message
- **`[<qualifier>]`:** Optional dynamic identifier (e.g. `patientId`, `batchId`, `obsId`).

### Standard Examples
- `data-testid="patient-register-open-btn"` (Opens registration modal)
- `data-testid="vitals-sbp-input"` (Systolic BP input field)
- `data-testid="vitals-sbp-err"` (Inline error message for SBP)
- `data-testid="obs-node-obs-892"` (Observation node for ID obs-892 on timeline)
- `data-testid="cds-warning-card"` (Conformal CDS risk alert container)
- `data-testid="statutory-disclaimer-watermark"` (Mandatory non-device notice)

---

## 3. Page Object Model (POM) Architecture

To keep end-to-end automation clean, maintainable, and modular, Playwright tests must interact with the application through standardized Page Object Models located in `tests/e2e/pages/`:

```
tests/e2e/
├── fixtures/
│   ├── auth.fixture.ts          # Pre-authenticated storage states for each of the 6 roles
│   └── synthetic_patients.ts    # Deterministic test patient fixtures
├── pages/
│   ├── BasePage.ts              # Shell navigation, tenant switcher, logout, header
│   ├── LoginPage.ts             # Email/password input, TOTP MFA challenge
│   ├── PatientRosterPage.ts     # Search, filters, pagination, click-to-timeline
│   ├── PatientIntakeModal.ts    # Form fields, DPDP consent checks, duplicate warnings
│   ├── TimelinePage.ts          # Glanceable cards, zoom buttons, provenance popover
│   ├── VitalsModal.ts           # SBP, DBP, BMI auto-calc, capillary glucose, save
│   ├── MedicationLedgerPage.ts  # 5-tier entry, brand search, PDC metric check
│   ├── IngestionPage.ts         # Drag & drop upload, quarantine queue, rollback btn
│   └── DuplicateQueuePage.ts    # Side-by-side comparison, merge authorization modal
└── specs/
    ├── smoke/                   # Fast (<60s) build verification tests
    ├── regression/              # Full clinical workflow validation
    └── accessibility/           # Axe-core automated WCAG 2.2 AA scans
```

### Sample Page Object Implementation: `TimelinePage.ts`

```typescript
import { Page, Locator, expect } from '@playwright/test';

export class TimelinePage {
  readonly page: Page;
  readonly glanceHbA1cCard: Locator;
  readonly glanceeGFRCard: Locator;
  readonly glancePDCBadge: Locator;
  readonly timelineCanvas: Locator;
  readonly statutoryWatermark: Locator;
  readonly provenancePopover: Locator;

  constructor(page: Page) {
    this.page = page;
    this.glanceHbA1cCard = page.getByTestId('glance-hba1c-card');
    this.glanceeGFRCard = page.getByTestId('glance-egfr-card');
    this.glancePDCBadge = page.getByTestId('glance-adherence-badge');
    this.timelineCanvas = page.getByTestId('longitudinal-canvas-container');
    this.statutoryWatermark = page.getByTestId('statutory-disclaimer-watermark');
    this.provenancePopover = page.getByTestId('provenance-popover-modal');
  }

  async gotoPatient(patientId: string) {
    await this.page.goto(`/apollo-sugar/patients/${patientId}/timeline`);
    await expect(this.timelineCanvas).toBeVisible({ timeout: 5000 });
  }

  async verifyStatutoryWatermark() {
    await expect(this.statutoryWatermark).toBeVisible();
    await expect(this.statutoryWatermark).toContainText(
      'Informational Decision Support Only. Treat the Patient, Not the Prediction.'
    );
  }

  async clickObservationNode(obsId: string) {
    const node = this.page.getByTestId(`obs-node-${obsId}`);
    await node.click();
    await expect(this.provenancePopover).toBeVisible();
  }
}
```

---

## 4. Automated Accessibility Scanning with Axe-core

Every major page view must pass an automated Axe-core accessibility scan in CI before pull request merging.

```typescript
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Accessibility Audit (WCAG 2.2 AA)', () => {
  test('Timeline Workspace should have zero critical accessibility violations', async ({ page }) => {
    await page.goto('/apollo-sugar/patients/p-402/timeline');
    await page.waitForSelector('[data-testid="longitudinal-canvas-container"]');

    const accessibilityScanResults = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag22aa'])
      .analyze();

    expect(accessibilityScanResults.violations).toEqual([]);
  });
});
```

---

## 5. Visual Regression Baselines & Anti-Flakiness Rules

1. **Deterministic Viewports:** All visual tests execute in headless Chromium at fixed viewports ($1440 \times 900$ for Desktop, $820 \times 1180$ for Tablet, $390 \times 844$ for Mobile).
2. **Animation Freezing:** Playwright automatically sets CSS `animation: none !important; transition: none !important;` during screenshot capture to eliminate timing jitter.
3. **Mocking External Clocks:** System timestamps are frozen using `page.clock.setFixedTime(new Date('2026-11-07T10:00:00Z'))` so date math (e.g. 24-month windows) produces identical visual baselines.
4. **Zero Flakiness Threshold:** Tests must run 10 consecutive iterations in CI without failure to be merged into master.
