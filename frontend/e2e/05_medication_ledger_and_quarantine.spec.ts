import { test, expect } from '@playwright/test';

test.describe('E2E Suite 05: Medication Ledger, 5-Tier Semantics & Controlled Import Wizard', () => {
  test('should display 5-tier evidence hierarchy, verify non-ingestion invariant, and open import wizard', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Medication Ledger
    await page.click('button:has-text("Medication Ledger")');
    const ledgerView = page.locator('[data-testid="medication-ledger-view"]');
    await expect(ledgerView).toBeVisible();

    // 2. Verify Statutory Assertion (Never Infers Ingestion)
    await expect(
      page.locator('text=never infers or derives physiological drug ingestion')
    ).toBeVisible();

    // 3. Verify Active Regimens and Evidence Taxonomy Display
    await expect(page.locator('text=Patient Medication Ledger')).toBeVisible();
    await expect(page.locator('text=Metformin').first()).toBeVisible();
    await expect(page.locator('text=Tier: 1_PRESCRIPTION').first()).toBeVisible();
    await expect(page.locator('text=Ingestion Inferred: No').first()).toBeVisible();

    // 4. Open Medication Import Wizard
    const importBtn = page.locator('button:has-text("Import CSV / Excel")');
    await expect(importBtn).toBeVisible();
    await importBtn.click();

    // 5. Verify Import Wizard Modal is Rendered
    await expect(page.locator('text=Controlled Medication Batch Import Wizard')).toBeVisible();
    await expect(page.locator('text=1. Select & Input CSV')).toBeVisible();

    // 6. Close Import Wizard
    await page.click('button:has-text("Cancel / Close")');
    await expect(page.locator('text=Controlled Medication Batch Import Wizard')).toBeHidden();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/05_medication_ledger_quarantine_verified.png' });
  });
});
