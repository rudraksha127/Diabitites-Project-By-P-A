import { test, expect } from '@playwright/test';

test.describe('E2E Suite 08: NRCeS NDHM FHIR R4 & ABDM Milestones Interop Console', () => {
  test('should verify non-certification acceptance gate, validate FHIR bundle export, test M1 KYC and M2 HIP discovery', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to FHIR & ABDM Interop Console
    await page.click('button[data-testid="nav-interop-btn"]');
    await expect(page.locator('text=NRCeS FHIR R4 & ABDM Interoperability')).toBeVisible();

    // 2. Verify Statutory Non-Certification Acceptance Gate Notice
    await expect(
      page.locator('text=Statutory Acceptance Gate (INV-ABDM-CERT): Non-Certification Assertion')
    ).toBeVisible();
    await expect(page.locator('text=Official NHA Certified:')).toBeVisible();

    // 3. Test Tab 1: FHIR DocumentBundle Export & Profile Validation
    const patientInput = page.locator('input[placeholder*="pat-001"]');
    await patientInput.fill('pat-mum-001');
    const exportBtn = page.locator('button:has-text("Export & Validate")');
    await expect(exportBtn).toBeVisible();
    await exportBtn.click();
    await expect(page.locator('text=Conformance Passed')).toBeVisible({ timeout: 10000 });
    await expect(page.locator('text=is_inferred_ingestion = False')).toBeVisible();

    // 4. Test Tab 2: Milestone 1 (M1) ABHA Verification
    await page.click('button:has-text("ABHA Verification (M1)")');
    await expect(page.locator('text=M1: ABHA Authentication')).toBeVisible();

    const verifyAbhaBtn = page.locator('button:has-text("Verify ABHA")');
    await verifyAbhaBtn.click();
    await expect(page.locator('text=ABHA Sandbox Verification Result')).toBeVisible({ timeout: 10000 });
    await expect(page.locator('text=AADHAAR_KYC_VERIFIED')).toBeVisible();

    // 5. Test Tab 3: Milestone 2 (M2) HIP Discovery by Phone
    await page.click('button:has-text("HIP Discovery (M2)")');
    await expect(page.locator('text=M2: HIP Data Transfer')).toBeVisible();

    const discoverHipBtn = page.locator('button:has-text("Discover in HIP")');
    await discoverHipBtn.click();
    await expect(page.locator('text=ABDM M2 Patient Discovery Result')).toBeVisible({ timeout: 10000 });
    await expect(page.getByText('MATCHED', { exact: true })).toBeVisible();

    // 6. Test Tab 4: Standardized Terminology Crosswalk
    await page.click('button:has-text("Terminology Matrix (LOINC & RxNorm)")');
    await expect(page.locator('text=Laboratory & Vital Signs (LOINC Standard)')).toBeVisible();
    await expect(page.locator('text=4548-4')).toBeVisible(); // HbA1c LOINC
    await expect(page.locator('text=Antidiabetic Drug Terminology (RxNorm & SNOMED CT)')).toBeVisible();
    await expect(page.locator('text=Metformin')).toBeVisible();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/08_fhir_abdm_interop_verified.png' });
  });
});
