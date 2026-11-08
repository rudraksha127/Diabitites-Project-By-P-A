import { test, expect } from '@playwright/test';

test.describe('E2E Suite 04: Longitudinal Timeline & Laboratory Provenance Drilldown', () => {
  test('should display chronological timeline, 4-tier decoupled timestamps, and certified lab provenance', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Longitudinal Timeline
    await page.click('button:has-text("Longitudinal Timeline")');
    const timelineView = page.locator('[data-testid="longitudinal-timeline-view"]');
    await expect(timelineView).toBeVisible();

    // 2. Verify Statutory Watermark
    await expect(page.locator('[data-testid="timeline-cds-watermark"]')).toBeVisible();
    await expect(page.locator('[data-testid="timeline-cds-watermark"]').getByText('Non-Device Clinical Decision Support')).toBeVisible();

    // 3. Verify First Certified Event Record
    const eventCard = page.locator('[data-testid^="timeline-event-"]').first();
    await expect(eventCard).toBeVisible();

    // 4. Verify Standardized vs Raw Laboratory Representation
    await expect(eventCard.locator('text=Canonical Standardized Value')).toBeVisible();
    await expect(eventCard.locator('text=Original Raw Source Value')).toBeVisible();

    // 5. Verify Certified Laboratory Provenance & Cryptographic Artifact Hash
    await expect(eventCard.locator('text=Dr. Lal PathLabs')).toBeVisible();
    await expect(eventCard.locator('text=SHA256:')).toBeVisible();

    // 6. Verify 4-Tier Decoupled Timestamps Invariant
    await expect(eventCard.locator('text=Effective (Draw):')).toBeVisible();
    await expect(eventCard.locator('text=Recorded (Sign-off):')).toBeVisible();
    await expect(eventCard.locator('text=Received (Ingested):')).toBeVisible();
    await expect(eventCard.locator('text=Available (Query):')).toBeVisible();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/04_longitudinal_timeline_provenance_verified.png' });
  });
});
