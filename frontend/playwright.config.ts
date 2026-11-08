import { defineConfig, devices } from '@playwright/test';

/**
 * MIND-DM Playwright Browser QA Configuration (V2-P46).
 *
 * Configures automated end-to-end testing using local Chrome on Windows.
 * Captures screenshots, DOM traces, and network logs across desktop and mobile profiles.
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 45000,
  expect: {
    timeout: 10000,
  },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [
    ['list'],
    ['json', { outputFile: './e2e-results/report.json' }],
    ['html', { outputFolder: './e2e-results/html-report', open: 'never' }],
  ],
  outputDir: './e2e-results/test-artifacts',
  use: {
    baseURL: 'http://127.0.0.1:4173',
    channel: 'chrome',
    headless: true,
    trace: 'on',
    screenshot: 'on',
    video: 'off',
    viewport: { width: 1280, height: 800 },
    actionTimeout: 10000,
  },
  projects: [
    {
      name: 'Desktop-Chrome',
      use: {
        ...devices['Desktop Chrome'],
        channel: 'chrome',
      },
    },
    {
      name: 'Mobile-Chrome-Patient-Portal',
      testMatch: /.*06_patient_portal_pwa\.spec\.ts/,
      use: {
        ...devices['Pixel 5'],
        channel: 'chrome',
      },
    },
  ],
  webServer: [
    {
      command: 'py -3.12 -m uvicorn mind_dm.api.app:app --app-dir src --host 127.0.0.1 --port 8000',
      port: 8000,
      cwd: '..',
      reuseExistingServer: true,
      timeout: 30000,
    },
    {
      command: 'npm run preview -- --port 4173 --host 127.0.0.1',
      port: 4173,
      reuseExistingServer: true,
      timeout: 30000,
    },
  ],
});
