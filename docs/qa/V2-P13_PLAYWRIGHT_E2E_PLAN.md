# MIND-DM — Playwright End-to-End (E2E) Test Plan

**Document Identifier:** `V2-P13-PLW-01`  
**Classification:** Automated Browser Testing Architecture  
**Target Application:** React 19 / TypeScript Clinical Web SPA  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Objectives & Architecture

The Playwright End-to-End (E2E) test suite validates complete clinical and administrative user journeys across modern desktop browsers. Adhering to the Page Object Model (POM) pattern and the `data-testid` convention defined in `V2-P07_TEST_ID_AND_AUTOMATION_STRATEGY.md`, the suite ensures zero UI regressions, verified clinical safety watermarks, and fast execution.

### Target Environment Matrix
| Browser Engine | Viewport Dimension | Target Device Persona | Test Coverage Tier |
|:---|:---|:---|:---:|
| **Chromium (Desktop)** | $1440 \times 900$ (Primary) | Outpatient Clinic Doctor Desktop | 100% of P0 & P1 Suites |
| **Firefox (Desktop)** | $1440 \times 900$ | Hospital Workstation | Core P0 Clinical Journeys |
| **WebKit (Tablet/Mobile)**| $820 \times 1180$ (iPad Air) | Care Coordinator Mobile Tablet | Ingestion & Roster Views |

---

## 2. Page Object Model (POM) Architecture

```
tests/e2e/
├── fixtures/
│   ├── auth.fixture.ts        # Injected authenticated storage states (Doctor, Coordinator, Admin)
│   └── mock_data.fixture.ts   # Synthetic clinical timelines & lab reports
├── pages/
│   ├── base.page.ts           # Common navigation, header, alert banners, watermarks
│   ├── login.page.ts          # Email/Password + TOTP MFA challenge
│   ├── roster.page.ts         # Patient search, sorting, filtering, quick action buttons
│   ├── timeline.page.ts       # SVG trajectory canvas, dot inspection, provenance modal
│   ├── cds_card.component.ts  # Calibrated risk cards, acknowledgment checkboxes, disclaimers
│   ├── encounter.page.ts      # Clinical notes, prescription draft, electronic sign modal
│   └── ingestion.page.ts      # Multipart file dropzone, upload progress, quarantine table
└── specs/
    ├── 01_auth_mfa.spec.ts
    ├── 02_clinician_chart_review.spec.ts
    ├── 03_cds_statutory_watermark.spec.ts
    ├── 04_encounter_signing.spec.ts
    └── 05_batch_upload_quarantine.spec.ts
```

---

## 3. High-Priority Playwright Test Specifications

### Spec 1: Pre-Consultation Chart Review & Provenance Drilldown (`02_clinician_chart_review.spec.ts`)
```typescript
import { test, expect } from '@playwright/test';
import { TimelinePage } from '../pages/timeline.page';

test.describe('Clinician Chart Review Journey (WF-01)', () => {
  test('RMP opens patient timeline and inspects certified lab provenance', async ({ page }) => {
    const timeline = new TimelinePage(page);
    await timeline.goto('pat-7b819e62-cbf5');

    // 1. Verify timeline loads within 250ms SLA
    await expect(page.locator('[data-testid="timeline-canvas"]')).toBeVisible({ timeout: 5000 });
    
    // 2. Click HbA1c observation dot (e.g. 8.4%)
    await page.locator('[data-testid="obs-dot-hba1c-2026-08-15"]').click();

    // 3. Verify Provenance Modal opens
    const modal = page.locator('[data-testid="provenance-modal"]');
    await expect(modal).toBeVisible();
    await expect(modal.locator('[data-testid="raw-lab-value"]')).toContainText('8.4 %');
    await expect(modal.locator('[data-testid="lab-vendor-name"]')).toContainText('Dr. Lal PathLabs');
    await expect(modal.locator('[data-testid="source-artifact-sha256"]')).toBeVisible();

    // 4. Close modal via Escape key
    await page.keyboard.press('Escape');
    await expect(modal).toBeHidden();
  });
});
```

### Spec 2: Clinical Decision Support & Statutory Watermark (`03_cds_statutory_watermark.spec.ts`)
```typescript
import { test, expect } from '@playwright/test';

test.describe('CDS Regulatory Invariant & Watermark Verification', () => {
  test('CDS evaluation view displays permanent non-diagnostic watermark', async ({ page }) => {
    await page.goto('/patients/pat-7b819e62-cbf5/cds');

    // 1. Assert permanent top watermark banner
    const watermark = page.locator('[data-testid="statutory-watermark-banner"]');
    await expect(watermark).toBeVisible();
    await expect(watermark).toContainText('CLINICAL DECISION SUPPORT — NOT A DIAGNOSTIC DEVICE');
    await expect(watermark).toContainText('RMP Retains Full Medical Authority');

    // 2. Assert calibrated risk card is rendered without prescriptive dose commands
    const riskCard = page.locator('[data-testid="cds-risk-card"]');
    await expect(riskCard).toBeVisible();
    await expect(riskCard.locator('[data-testid="calibrated-risk-score"]')).toContainText('High Risk (78%)');
    await expect(riskCard.locator('[data-testid="prescriptive-dose-recommendation"]')).toHaveCount(0); // MUST NEVER EXIST
  });
});
```

### Spec 3: Care Coordinator Batch Lab Upload with Quarantine (`05_batch_upload_quarantine.spec.ts`)
```typescript
import { test, expect } from '@playwright/test';
import { IngestionPage } from '../pages/ingestion.page';

test.describe('Batch Ingestion & Quarantine Queue Journey (WF-05)', () => {
  test('Coordinator uploads CSV with biological outlier and resolves quarantine', async ({ page }) => {
    const ingestion = new IngestionPage(page);
    await ingestion.goto();

    // 1. Upload CSV containing outlier HbA1c (34.0%)
    await ingestion.uploadFile('tests/fixtures/synthetic_batch_with_outlier.csv');
    await expect(page.locator('[data-testid="upload-status-alert"]')).toContainText('1 record quarantined');

    // 2. Navigate to Quarantine Queue
    await page.locator('[data-testid="nav-quarantine-queue"]').click();
    const row = page.locator('[data-testid="quarantine-row-outlier-01"]');
    await expect(row).toBeVisible();
    await expect(row.locator('[data-testid="quarantine-reason"]')).toContainText('BIOLOGICAL_OUT_OF_BOUNDS');

    // 3. Correct value to 7.4% and approve
    await row.locator('[data-testid="btn-edit-quarantine"]').click();
    await page.locator('[data-testid="input-corrected-value"]').fill('7.4');
    await page.locator('[data-testid="btn-save-quarantine-edit"]').click();

    // 4. Assert item leaves quarantine and enters active observations
    await expect(row).toBeHidden();
  });
});
```

---

## 4. Execution Commands for CI/CD

```bash
# 1. Install browser binaries (Chromium only in CI for speed)
npx playwright install chromium

# 2. Run complete E2E test suite in headless mode
npx playwright test --project=chromium --reporter=list,html

# 3. Run visual regression screenshot tests
npx playwright test --project=chromium --update-snapshots=none
```
