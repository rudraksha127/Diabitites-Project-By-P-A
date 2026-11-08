import { test, expect } from '@playwright/test';

test.describe('E2E Suite 02: Clinician Consultation, 30s Summary & Disposition State Machine', () => {
  test('should execute full outpatient triage, open 30s summary, and record valid disposition with non-causal contract', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Outpatient Review Queue
    await page.click('button:has-text("Outpatient Review Queue")');
    await expect(page.locator('text=Outpatient Consultation Review Queue')).toBeVisible();

    // 2. Open 30-Second Pre-Consultation Summary Modal
    const summaryBtn = page.locator('button[data-testid^="queue-summary-btn-"]').first();
    await summaryBtn.waitFor({ state: 'visible', timeout: 15000 });
    await summaryBtn.click();

    // 3. Verify Pre-Visit Summary Modal Content
    await expect(page.locator('[data-testid="cds-disposition-card"]')).toBeVisible();
    await expect(page.locator('text=Longitudinal Glycemic & Metabolic Baseline')).toBeVisible();
    await expect(page.locator('text=Active Medication Regimens (5-Tier Semantic Ledger)')).toBeVisible();
    await expect(page.locator('text=Recent Laboratory Observations & Provenance')).toBeVisible();
    await expect(page.locator('text=Non-Device CDS: Informational support under US FDA 520(o)')).toBeVisible();

    // 4. Click Review & Care Plan to trigger Clinical Review Disposition Modal
    const dispositionTrigger = page.locator('button[data-testid="pre-visit-disposition-btn"]');
    await dispositionTrigger.click();

    // 5. Verify Disposition Modal is Open
    await expect(page.locator('text=Clinical Review & Consultation Disposition')).toBeVisible();

    // 6. Test Non-Causal Vocabulary Regex Enforcement
    const notesInput = page.locator('textarea[data-testid="clinical-notes-input"]');
    await notesInput.fill('The worsening glycemic control was caused by improper medication timing.');

    // Invariant: Non-causal warning banner must be visible and submit button must be disabled
    const warningBanner = page.locator('[data-testid="non-causal-warning-banner"]');
    await expect(warningBanner).toBeVisible();
    await expect(page.locator('button[data-testid="submit-disposition-btn"]')).toBeDisabled();

    // 7. Fix Non-Causal Violation
    await notesInput.fill('Patient self-reported irregular meal cadence in the presence of glycemic variance. Preserving regimen.');
    await expect(warningBanner).toBeHidden();

    // 8. Select Overridden Disposition & Enter Mandatory Clinical Rationale
    await page.locator('[data-testid="disposition-option-overridden"]').click();
    const rationaleInput = page.locator('textarea[data-testid="override-rationale-input"]');
    await expect(rationaleInput).toBeVisible();
    await rationaleInput.fill('Treating physician clinical judgment: continuing current metformin dosage pending repeat fasting labs.');

    // 9. Submit Clinical Review Disposition
    const submitBtn = page.locator('button[data-testid="submit-disposition-btn"]');
    await expect(submitBtn).toBeEnabled();
    await submitBtn.click();

    // 10. Verify Forensic Audit & Success Banner
    const successBanner = page.locator('[data-testid="success-banner"]');
    await expect(successBanner).toBeVisible({ timeout: 10000 });
    await expect(page.locator('text=Clinical Review Recorded Successfully')).toBeVisible();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/02_clinician_consultation_flow_verified.png' });

    // Close modal
    await page.click('button[data-testid="cancel-disposition-btn"]');
  });
});
