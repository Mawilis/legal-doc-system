/**
 * TITLE: WILSY OS legacy floating My Work browser regression certificate
 * VERSION: v1.1.0-AUTHENTICATED-NAVIGATION-READBACK
 * AUTHORITY: Authenticated disposable browser presentation evidence; EOS owns
 *   My Work authorization and task truth.
 * EPITOME: Verify the retired fixed My Work shortcut is absent across shared
 *   workspaces and authorized capacity actors without replacing the canonical
 *   account, search or Headquarters navigation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/legacy-floating-my-work-removal.browser.spec.js
 * COLLABORATION / OWNERSHIP: SovereignDashboardController.jsx, App.jsx,
 *   authenticated fixture actors and Playwright.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.1.0-AUTHENTICATED-NAVIGATION-READBACK requires session and
 *   My Work source admission, isolated capacity contexts, actual registered
 *   routes and keyboard-operable global navigation before absence can pass.
 * HISTORICAL CHANGELOG: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK added absence checks.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Read-only fixture navigation; no commands,
 *   credentials or task payloads are persisted by this suite.
 * TENANT BOUNDARY: Exact fixture actor and tenant scope supplied by the runner.
 * AUTHORITY BOUNDARY: Browser assertion only; no route grants access or task authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import fs from 'node:fs';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const actorNames = ['tenant_owner', 'hr_manager', 'hr_director', 'partner', 'employee'];

/**
 * @description Reads session-bound source admission while keeping bearer
 * headers out of network-failure diagnostics. A transport failure denies proof.
 * @collaboration Authenticated fixture and Playwright source preflight.
 * @institutional No permission is inferred from a rendered shell.
 */
async function admittedRead(request, route, headers) {
  let response;
  try { response = await request.get(route, { headers }); }
  catch { throw new Error('MY_WORK_BROWSER_SOURCE_TRANSPORT_UNAVAILABLE'); }
  expect(response.status(), 'Independent source admission is required for ' + route).toBe(200);
  return response;
}

for (const name of actorNames) {
  test(`${name}: authenticated navigation retains My Work without a floating entry`, async ({ browser, request }) => {
    const actor = state.actors?.[name];
    test.skip(!actor?.access_token, `Fixture has no ${name} session; this capacity is not certified.`);
    const headers = { Authorization: 'Bearer ' + actor.access_token, 'X-Tenant-ID': state.tenant_id };
    await admittedRead(request, '/api/auth/workspace-bootstrap', headers);
    await admittedRead(request, '/api/my-work', headers);
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg' });
    const page = await context.newPage();
    try {
      await page.addInitScript(token => {
        localStorage.setItem('wilsy_auth_token', token);
        localStorage.setItem('token', token);
      }, actor.access_token);
      const workspacePaths = name.startsWith('hr_')
        ? ['/people/overview', '/people/hiring', '/people/offers', '/people/onboarding']
        : ['/', '/headquarters', ...['crm', 'legal', 'finance', 'engineering', 'operations', 'intelligence', 'projects'].map(section => '/headquarters?section=' + section)];
      for (const route of workspacePaths) {
        await page.goto(route, { waitUntil: 'domcontentloaded' });
        await expect(page.getByRole('button', { name: 'Open account menu', exact: true })).toBeVisible();
        await expect(page.locator('h1, h2').first()).toBeVisible();
        await expect(page.locator('[data-testid="my-work-global-entry"]')).toHaveCount(0);
      }
      await page.goto('/my-work');
      await expect(page.getByRole('heading', { name: 'My Work', exact: true })).toBeVisible();
      const navigation = page.getByRole('button', { name: 'Open workspace navigation', exact: true }).filter({ visible: true });
      await navigation.focus();
      await page.keyboard.press('Enter');
      const destination = page.getByRole('textbox', { name: 'Workspace destination', exact: true });
      await expect(destination).toBeFocused();
      await destination.fill('my work');
      await destination.press('Enter');
      await expect(page).toHaveURL(/\/my-work$/);
      await expect(page.getByRole('heading', { name: 'My Work', exact: true })).toBeVisible();
      await expect(page.getByTestId('my-work-global-entry')).toHaveCount(0);
    } finally {
      await context.close();
    }
  });
}

for (const [name, denial] of [['paralegal', 'HR23_LEGAL_WORK_AUTHORITY_INVALID'], ['finance', 'MY_WORK_NO_AUTHORIZED_SOURCE']]) {
  test(`${name}: navigation removal grants no My Work source authority`, async ({ request }) => {
    const actor = state.actors?.[name];
    test.skip(!actor?.access_token, `Fixture has no ${name} session; denial is not certified.`);
    const headers = { Authorization: 'Bearer ' + actor.access_token, 'X-Tenant-ID': state.tenant_id };
    await admittedRead(request, '/api/auth/workspace-bootstrap', headers);
    let response;
    try { response = await request.get('/api/my-work', { headers }); }
    catch { throw new Error('MY_WORK_BROWSER_SOURCE_TRANSPORT_UNAVAILABLE'); }
    expect(response.status()).toBe(403);
    expect(await response.json()).toMatchObject({ detail: denial });
  });
}

/* ARTIFACT: legacy-floating-my-work-removal.browser.spec.js
 * VERSION: v1.1.0-AUTHENTICATED-NAVIGATION-READBACK
 * AUTHORITY BOUNDARY: Read-only rendered presentation checks.
 * TENANT POSTURE: Exact disposable fixture actors and tenant only.
 * FAIL-CLOSED POSTURE: Missing actors skip honestly; legacy markup fails.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
