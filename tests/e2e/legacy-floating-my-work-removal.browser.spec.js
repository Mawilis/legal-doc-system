/**
 * TITLE: WILSY OS legacy floating My Work browser regression certificate
 * VERSION: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK
 * AUTHORITY: Authenticated disposable browser presentation evidence; EOS owns
 *   My Work authorization and task truth.
 * EPITOME: Verify the retired fixed My Work shortcut is absent across shared
 *   workspaces and authorized capacity actors without replacing the canonical
 *   account, search or Headquarters navigation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/legacy-floating-my-work-removal.browser.spec.js
 * COLLABORATION / OWNERSHIP: SovereignDashboardController.jsx, App.jsx,
 *   authenticated fixture actors and Playwright.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK adds rendered absence checks
 *   for Founder, HR Manager, HR Director and ordinary employee capacities over
 *   Wilsy and paying-tenant fixture workspace routes.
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
const actorNames = ['tenant_owner', 'hr_manager', 'hr_director', 'employee', 'ordinary_employee'];
const actors = actorNames
  .map(name => ({ name, actor: state.actors?.[name] }))
  .filter(({ actor }) => actor?.access_token);
const workspacePaths = [
  '/headquarters', '/people', '/crm', '/legal', '/finance', '/engineering',
  '/operations', '/intelligence', '/it', '/pos',
];

test('legacy floating My Work entry is absent across authorized workspace renders', async ({ browser }) => {
  test.skip(actors.length === 0, 'No authorized fixture capacity is available; no navigation state is fabricated.');
  test.setTimeout(180000);
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg' });
  const page = await context.newPage();
  try {
    for (const { name, actor } of actors) {
      await page.addInitScript(token => {
        localStorage.setItem('wilsy_auth_token', token);
        localStorage.setItem('token', token);
      }, actor.access_token);
      for (const route of workspacePaths) {
        await page.goto(route, { waitUntil: 'domcontentloaded' });
        await expect(page.locator('[data-testid="my-work-global-entry"]')).toHaveCount(0);
        expect(await page.locator('[style*="z-index: 2400"]').count(), `${name} ${route} retained the retired floating layer`).toBe(0);
      }
    }
  } finally {
    await context.close();
  }
});

/* ARTIFACT: legacy-floating-my-work-removal.browser.spec.js
 * VERSION: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK
 * AUTHORITY BOUNDARY: Read-only rendered presentation checks.
 * TENANT POSTURE: Exact disposable fixture actors and tenant only.
 * FAIL-CLOSED POSTURE: Missing actors skip honestly; legacy markup fails.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
