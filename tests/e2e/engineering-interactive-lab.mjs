/**
 * TITLE: WILSY OS Engineering Interactive Isolated Browser Lab
 * VERSION: v1.0.1-ISOLATED-CHROME-AND-EVIDENCE
 * AUTHORITY: WILSY OS Core Governance.
 * EPITOME: Let an operator physically inspect real WILSY UI against a disposable
 *   authenticated tenant, never the user's live Hiring or paying-tenant database.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-interactive-lab.mjs
 * COLLABORATION / OWNERSHIP: run-browser-cert.mjs, isolated Engineering browser runner.
 * CERTIFICATION / UPDATE DATE: 2026-12-08.
 * CHANGELOG: v1.0.1-ISOLATED-CHROME-AND-EVIDENCE prefers configured Chrome, confines browser requests to the isolated origin and preserves receipt when the operator closes the browser.
 * CHANGELOG: v1.0.0-MANUAL-UI-ACCEPTANCE opens real Engineering UI, navigable
 *   modules, keeps synthetic session alive for manual inspection, and records
 *   a bounded diagnostic receipt without tokens or request/response bodies.
 * SECURITY / PRIVACY: Never print token, identity material, request body or cookies.
 * TENANT: Only runner-generated disposable UUID fixture in loopback EOS/Vite.
 * AUTHORITY: Manual inspection is not certified production or employment admission.
 */
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from '@playwright/test';

const statePath = process.env.BROWSER_CERT_STATE;
const url = process.env.BROWSER_CERT_BASE_URL;
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (process.env.WILSY_ENGINEERING_TEST_MODE !== 'isolated'
  || process.env.WILSY_ENV === 'production'
  || process.env.ENV === 'production'
  || !process.stdin.isTTY || !process.stdout.isTTY
  || !statePath || !evidence
  || !/^http:\/\/127\.0\.0\.1:\d+$/.test(url || '')) {
  throw new Error('ENGINEERING_INTERACTIVE_ISOLATION_REQUIRED');
}
const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')
  || !state.actors?.tenant_owner?.access_token) {
  throw new Error('ENGINEERING_DISPOSABLE_AUTHENTICATED_FIXTURE_REQUIRED');
}
const executablePath = process.env.WILSY_BROWSER_EXECUTABLE;
const browser = await chromium.launch({
  headless: false,
  ...(executablePath && fs.existsSync(executablePath) ? { executablePath } : {}),
});
const context = await browser.newContext({
  viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg',
  baseURL: url,
});
await context.route('**/*', async route => {
  const destination = route.request().url();
  if (destination.startsWith(url + '/') || destination.startsWith('data:')
    || destination.startsWith('blob:')) await route.continue();
  else await route.abort('blockedbyclient');
});
const page = await context.newPage();
const pageErrors = [];
const failures = [];
page.on('pageerror', error => { if (pageErrors.length < 30) pageErrors.push(error.name); });
page.on('response', response => {
  if (response.status() >= 500 && failures.length < 30) {
    const endpoint = new URL(response.url());
    failures.push({ path: endpoint.pathname, status: response.status() });
  }
});
try {
  await page.addInitScript(({ token }) => {
    localStorage.setItem('wilsy_auth_token', token);
    localStorage.setItem('token', token);
  }, { token: state.actors.tenant_owner.access_token });
  await page.goto('/headquarters?section=engineering', { waitUntil: 'domcontentloaded' });
  process.stdout.write(
    '\nWILSY ENGINEERING · ISOLATED MANUAL UI LAB\n'
    + 'Real Engineering workspace opened in a separate Chromium window.\n'
    + 'Explore other module routes in THIS window; use only synthetic fixture records.\n'
    + 'The browser is attached to disposable EOS/Mongo, not localhost:5173 or live tenant data.\n'
    + 'Press ENTER here to end the session and destroy its test database.\n\n',
  );
  await new Promise(resolve => process.stdin.once('data', resolve));
  fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });
  const browserStillOpen = !page.isClosed();
  if (browserStillOpen) {
    await page.screenshot({ path: path.join(evidence, 'engineering-manual-final.png'), fullPage: false });
  }
  const receipt = {
    schema: 'WILSY-ENGINEERING-MANUAL-UI/V1',
    scope: 'ISOLATED_SYNTHETIC_BROWSER_ONLY',
    production_certified: false,
    operator_review_completed: false,
    current_path: browserStillOpen ? new URL(page.url()).pathname : 'BROWSER_CLOSED',
    page_error_types: pageErrors,
    server_failures: failures,
    screenshot: browserStillOpen ? 'engineering-manual-final.png' : null,
    note: 'Session ended; visual inspection is operator-owned, not an automated pass',
  };
  fs.writeFileSync(path.join(evidence, 'engineering-manual-receipt.json'),
    JSON.stringify(receipt, null, 2) + '\n', { mode: 0o600 });
  process.stdout.write('Manual UI evidence saved under isolated Engineering evidence directory.\n');
} finally {
  await context.close();
  await browser.close();
}

/* ARTIFACT: tests/e2e/engineering-interactive-lab.mjs
 * VERSION: v1.0.1-ISOLATED-CHROME-AND-EVIDENCE
 * AUTHORITY BOUNDARY: UI inspection only, no production acceptance.
 * TENANT POSTURE: Disposable isolated fixture.
 * FAIL-CLOSED POSTURE: No TTY, unexpected host or production env is denied.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
