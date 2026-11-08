import { test, expect } from '@playwright/test';

test.describe('E2E Suite 07: Model API, Shadow-Mode Concordance & Fallback Circuit Breaker', () => {
  test('should display pinned champion model card, temperature scaling, conformal bounds, and zero-PHI ledger', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Model & Shadow Mode Dashboard
    await page.click('button[data-testid="nav-model-btn"]');
    await expect(page.locator('text=Model API & Shadow-Mode Gateway')).toBeVisible();

    // 2. Verify Pinned Champion Model Specification Card
    await expect(page.locator('text=Pinned Research Champion Specification')).toBeVisible();
    await expect(page.locator('text=Zero-AWS Decoupled')).toBeVisible();

    // 3. Test Interactive Clinical Risk Simulator
    const evaluateBtn = page.locator('button[data-testid="btn-run-sim"]');
    await expect(evaluateBtn).toBeVisible();
    await evaluateBtn.click();

    // Verify simulation result card appears
    const resultCard = page.locator('[data-testid="sim-result-card"]');
    await expect(resultCard).toBeVisible({ timeout: 10000 });
    await expect(resultCard.locator('text=Calibrated Probability')).toBeVisible();
    await expect(resultCard.locator('text=Conformal Prediction Set')).toBeVisible();

    // 4. Verify Zero-PHI Shadow Execution Ledger Table
    await expect(page.locator('text=Zero-PHI Shadow Execution Ledger')).toBeVisible();
    await expect(page.locator('[data-testid="shadow-logs-table"]')).toBeVisible();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/07_model_api_shadow_verified.png' });
  });
});
