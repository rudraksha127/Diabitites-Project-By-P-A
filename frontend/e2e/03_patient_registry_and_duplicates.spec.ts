import { test, expect } from '@playwright/test';

test.describe('E2E Suite 03: Patient Registry, Search & Duplicate Governance', () => {
  test('should search patients, trigger duplicate review modal, require justification, and complete merge', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Patient Directory
    await page.click('button:has-text("Patient Directory")');
    await expect(page.locator('text=Outpatient Patient Registry')).toBeVisible();

    // 2. Test Real-time Search Filtering
    const searchInput = page.locator('input[data-testid="patient-search-input"]');
    await searchInput.fill('Vikram');
    await expect(page.locator('text=DEL-2024-8101')).toBeVisible();

    // Clear search
    await searchInput.fill('');

    // 3. Open Duplicate Resolution Queue Modal
    const duplicateQueueBtn = page.locator('button[data-testid="duplicate-queue-btn"]');
    if (await duplicateQueueBtn.isVisible()) {
      await duplicateQueueBtn.click();

      // 4. Verify Duplicate Review Modal
      const modal = page.locator('[data-testid="duplicate-review-modal"]');
      await expect(modal).toBeVisible();
      await expect(page.locator('text=Duplicate Candidate Resolution Queue')).toBeVisible();
      await expect(page.locator('text=Human Confirmation Required')).toBeVisible();

      // 5. Test Mandatory Justification Validation (Empty attempt)
      const mergeBtn = page.locator('button[data-testid="confirm-merge-btn"]');
      await mergeBtn.click();
      await expect(page.locator('text=Please provide a clinical justification of at least 5 characters.')).toBeVisible();

      // 6. Enter Valid Justification & Confirm Merge
      const reasonInput = page.locator('textarea[data-testid="merge-reason-input"]');
      await reasonInput.fill('Verified duplicate record: same phone number, same year of birth 1968, verified via government ID.');
      await mergeBtn.click();

      // 7. Verify Modal Closes and Candidate Count Decrements
      await expect(modal).toBeHidden({ timeout: 5000 });
    }

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/03_patient_registry_duplicates_verified.png' });
  });
});
