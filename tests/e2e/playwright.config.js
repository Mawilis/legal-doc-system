/**
 * TITLE: WILSY OS authenticated browser-certification harness
 * VERSION: v1.0.0-L8-8M-R3-PLAYWRIGHT-CONFIG
 * AUTHORITY: Test orchestration only; no application or legal authority.
 * EPITOME: Provide one deterministic, repository-local Playwright configuration
 *          for the disposable authenticated Legal OS browser certificate.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/playwright.config.js
 * COLLABORATION / OWNERSHIP: L8-8M-R3 browser certificate infrastructure.
 * CERTIFICATION / UPDATE DATE: 2026-09-26
 * CHANGELOG: v1.0.0 selects Chromium-compatible browser execution, a bounded
 *             base URL, one worker, and no committed browser binaries.
 * CHANGELOG: v1.0.0-L8-8M-R3-PLAYWRIGHT-CONFIG bounds browser evidence by disabling video, making traces opt-in for failure retention, and retaining only failure JPEG screenshots at quality 60; test timeouts, retries, and journey behaviour are unchanged.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Test state is supplied through a temporary file;
 *                             credentials and bearer values are never reported.
 * TENANT BOUNDARY: The fixture supplies one disposable tenant only.
 * AUTHORITY BOUNDARY: Browser automation and assertion only.
 * FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
 */

import { resolve } from 'node:path';
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: '.',
  testMatch: '**/*.browser.spec.js',
  timeout: 90_000,
  expect: { timeout: 15_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: process.env.CI
    ? [
      ['line'],
      ['html', { outputFolder: resolve(process.cwd(), process.env.PLAYWRIGHT_HTML_OUTPUT_DIR || 'playwright-report'), open: 'never' }],
      ['junit', { outputFile: resolve(process.cwd(), process.env.PLAYWRIGHT_JUNIT_OUTPUT_NAME || 'test-results/playwright-junit.xml') }],
    ]
    : [['list']],
  use: {
    baseURL: process.env.BROWSER_CERT_BASE_URL || 'http://127.0.0.1:5174',
    browserName: 'chromium',
    launchOptions: {
      executablePath: process.env.WILSY_BROWSER_EXECUTABLE
        || (process.platform === 'darwin'
          ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
          : undefined),
    },
    headless: true,
    trace: process.env.WILSY_HQ_TRACE === 'on' ? 'retain-on-failure' : 'off',
    screenshot: { mode: 'only-on-failure', type: 'jpeg', quality: 60 },
    video: 'off',
    ...devices['Desktop Chrome'],
  },
});

// ARTIFACT: playwright.config.js
// VERSION: v1.0.0-L8-8M-R3-PLAYWRIGHT-CONFIG
// AUTHORITY BOUNDARY: browser test configuration only
// TENANT POSTURE: disposable fixture scope only
// FAIL-CLOSED POSTURE: no hidden retries or production endpoint defaults
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS remains exclusive
// END OF WILSY OS SOVEREIGN ARTIFACT
