import { test, expect } from '@playwright/test';

test.describe('E2E Suite 06: Patient Contribution PWA, SMBG Vitals & Consent Governance', () => {
  test('should render patient portal PWA, record home SMBG glucose, check non-causal contract, and inspect consent', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('domcontentloaded');

    // 1. Navigate to Patient Portal PWA
    await page.locator('button[data-testid="nav-portal-btn"]').click({ force: true });
    await expect(page.locator('text=MIND-DM Patient Companion (PWA)')).toBeVisible();

    // 2. Verify Patient Profile Information & PATIENT_REPORTED Badge
    await expect(page.locator('[data-testid="portal-patient-name"]')).toBeVisible();
    await expect(page.locator('[data-testid="patient-reported-badge"]')).toBeVisible();

    // 3. Test Vitals Logging Tab (SMBG Capillary Blood Glucose)
    const glucoseInput = page.locator('input[data-testid="portal-glucose-input"]');
    await expect(glucoseInput).toBeVisible();
    await glucoseInput.fill('134');

    // 4. Test Non-Causal Vocabulary Contract on Patient Symptoms
    const symptomsInput = page.locator('textarea[data-testid="portal-symptoms-input"]');
    await symptomsInput.fill('High sugar caused by heavy dinner');

    // Verify submit button is disabled and warning is displayed
    const submitBtn = page.locator('button[data-testid="portal-submit-vitals-btn"]');
    await expect(submitBtn).toBeDisabled();
    await expect(page.locator('text=Avoid causal phrasing')).toBeVisible();

    // Fix non-causal violation
    await symptomsInput.fill('Mild morning thirst and tiredness observed');
    await expect(page.locator('text=Avoid causal phrasing')).toBeHidden();
    await expect(submitBtn).toBeEnabled();

    // 5. Navigate to Med Adherence Tab
    await page.locator('button[data-testid="portal-tab-adherence"]').click({ force: true });
    await expect(page.locator('text=Medication Intake & Adherence')).toBeVisible();
    await expect(page.locator('text=TIER 4 (SELF-REPORT)')).toBeVisible();

    // 6. Navigate to Lab Reports Tab
    await page.locator('button[data-testid="portal-tab-reports"]').click({ force: true });
    await expect(page.locator('text=Upload Lab Reports & Diagnostics')).toBeVisible();
    await expect(page.locator('text=SOVEREIGN VAULT (INDIA)')).toBeVisible();

    // 7. Navigate to DPDP Consent Tab
    await page.locator('button[data-testid="portal-tab-consent"]').click({ force: true });
    await expect(page.locator('text=DPDP Act 2023 Consent & Privacy')).toBeVisible();
    await expect(page.locator('text=Purpose A: Direct Outpatient Clinical Care')).toBeVisible();

    // Capture screenshot
    await page.screenshot({ path: './e2e-results/screenshots/06_patient_portal_pwa_verified.png' });
  });
});
