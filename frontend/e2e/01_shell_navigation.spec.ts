import { test, expect } from '@playwright/test';

test.describe('E2E Suite 01: Application Shell, Header & Global Navigation', () => {
  test('should render clinical header shell, statutory watermark, and navigate all 8 tabs', async ({ page }) => {
    // 1. Navigate to application root
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 2. Verify Page Title
    await expect(page).toHaveTitle(/MIND-DM/i);

    // 3. Verify Clinical Header Shell
    await expect(page.locator('[data-testid="header-shell"]')).toBeVisible();
    await expect(page.locator('text=Apollo Sugar Clinic (Mumbai Central)')).toBeVisible();
    await expect(page.locator('text=Dr. Rajesh Sharma, MD')).toBeVisible();
    await expect(page.locator('[data-testid="header-shell"]').getByText('CLINICIAN_RMP')).toBeVisible();

    // 4. Verify Statutory Non-Device CDS Disclaimer Banner
    const statutoryBanner = page.locator('text=Informational Decision Support Only. Treat the Patient, Not the Prediction.');
    await expect(statutoryBanner).toBeVisible();

    // 5. Test Navigation: Tab 1 - Outpatient Review Queue
    await page.click('button:has-text("Outpatient Review Queue")');
    await expect(page.locator('text=Outpatient Consultation Review Queue')).toBeVisible();

    // 6. Test Navigation: Tab 2 - Consultation Workspace
    await page.click('button:has-text("Consultation Workspace")');
    await expect(page.locator('text=Ramesh V. Patel')).toBeVisible();
    await expect(page.locator('text=UHID: MUM-2024-8921')).toBeVisible();

    // 7. Test Navigation: Tab 3 - Patient Directory
    await page.click('button:has-text("Patient Directory")');
    await expect(page.locator('text=Outpatient Patient Registry')).toBeVisible();
    await expect(page.locator('[data-testid="patient-search-input"]')).toBeVisible();

    // 8. Test Navigation: Tab 4 - Longitudinal Timeline
    await page.click('button:has-text("Longitudinal Timeline")');
    await expect(page.locator('text=Longitudinal Clinical Events')).toBeVisible();
    await expect(page.locator('text=Vikram Malhotra')).toBeVisible();

    // 9. Test Navigation: Tab 5 - Medication Ledger
    await page.click('button:has-text("Medication Ledger")');
    await expect(page.locator('text=Patient Medication Ledger')).toBeVisible();
    await expect(page.locator('button:has-text("Import CSV / Excel")')).toBeVisible();

    // 10. Test Navigation: Tab 6 - Patient PWA
    await page.click('button[data-testid="nav-portal-btn"]');
    await expect(page.locator('text=MIND-DM Patient Companion (PWA)')).toBeVisible();

    // 11. Test Navigation: Tab 7 - Model & Shadow Mode
    await page.click('button[data-testid="nav-model-btn"]');
    await expect(page.locator('text=Model API & Shadow-Mode Gateway')).toBeVisible();
    await expect(page.locator('text=SHADOW MODE ACTIVE')).toBeVisible();

    // 12. Test Navigation: Tab 8 - FHIR & ABDM Interop
    await page.click('button[data-testid="nav-interop-btn"]');
    await expect(page.locator('text=NRCeS FHIR R4 & ABDM Interoperability')).toBeVisible();
    await expect(page.locator('text=Statutory Acceptance Gate (INV-ABDM-CERT)')).toBeVisible();

    // Capture redacted evidence screenshot
    await page.screenshot({ path: './e2e-results/screenshots/01_shell_navigation_verified.png', fullPage: true });
  });
});
