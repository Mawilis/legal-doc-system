/**
 * TITLE: WILSY OS isolated canonical-Founder People Governance browser journey
 * VERSION: v1.5.0-FOUNDER-BOOTSTRAP-RESPONSE-DIAGNOSTICS
 * AUTHORITY: Read-only browser certification; disposable synthetic principal only.
 * EPITOME: Certifies People Governance return navigation, exact browser history,
 *          authenticated session continuity, and absence of HR/employee writes.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/people-governance-founder-navigation.browser.spec.js
 * COLLABORATION / OWNERSHIP: WILSY OS Core Engineering; Headquarters / People Governance.
 * CERTIFICATION / UPDATE DATE: 2026-12-26
 * CHANGELOG: v1.5.0-FOUNDER-BOOTSTRAP-RESPONSE-DIAGNOSTICS captures the EOS bootstrap response and rejection detail before asserting authenticated navigation; it does not bypass session or tenant authority.
 * CHANGELOG: v1.4.0-AUTHENTICATED-FOUNDER-BOOTSTRAP seeds the same untrusted tenant/principal continuity hints used by existing authenticated browser certificates; EOS workspace bootstrap remains the sole authority.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA (browser evidence surface).
 * SECURITY / PRIVACY POSTURE: Disposable synthetic identity; no production credentials or personal records.
 * TENANT BOUNDARY: Isolated certification database and canonical tenant designation; no cross-tenant access.
 * AUTHORITY BOUNDARY: Navigation only; no approval, requisition, employment, invitation, or admission authority.
 * FINANCIAL AUTHORITY BOUNDARY: No financial operations; Kennel EOS remains exclusive execution authority.
 */import fs from 'node:fs';
import path from 'node:path';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')) {
  throw new Error('PEOPLE_GOVERNANCE_DISPOSABLE_DATABASE_REQUIRED');
}
const actor = state.actors?.founder_owner;
if (!actor?.access_token || !actor?.principal_id || actor.business_role !== 'tenant_owner') {
  throw new Error('DISPOSABLE_CANONICAL_FOUNDER_OWNER_SESSION_REQUIRED');
}
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR
  || path.join(process.cwd(), 'test-results', 'people-governance-founder');
fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });

test('canonical Founder returns from both People Governance destinations and browser history preserves section and session', async ({ browser }) => {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    timezoneId: 'Africa/Johannesburg',
  });
  const page = await context.newPage();
  const writes = [];
  const browserErrors = [];
  page.on('pageerror', error => browserErrors.push(error.name));
  page.on('request', request => {
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method())) {
      const pathname = new URL(request.url()).pathname;
      if (/^\/api\/(hr|people|workforce|employees)(\/|$)/.test(pathname)) writes.push(pathname);
    }
  });
  const assertGovernance = async () => {
    await expect(page).toHaveURL(/\/headquarters\?section=hr-workspace(?:&|$)/);
    await expect(page.getByTestId('owner-people-governance')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'People governance', exact: true })).toBeVisible();
    expect(await page.evaluate(() => Boolean(localStorage.getItem('wilsy_auth_token')))).toBe(true);
  };
  const assertHistory = async (destinationUrl) => {
    await page.goBack();
    await expect(page).toHaveURL(destinationUrl);
    await expect(page.getByRole('button', { name: 'Back to People Governance', exact: true })).toBeVisible();
    expect(await page.evaluate(() => Boolean(localStorage.getItem('wilsy_auth_token')))).toBe(true);
    await page.goForward();
    await assertGovernance();
  };
  try {
    await page.addInitScript(({ accessToken, tenantId, principalId, email }) => {
      // These values are navigation/comparison hints only. AuthProvider must
      // revalidate the bearer through EOS workspace-bootstrap before mounting
      // any authenticated Headquarters surface.
      localStorage.setItem('wilsy_auth_token', accessToken);
      localStorage.setItem('token', accessToken);
      localStorage.setItem('tenantId', tenantId);
      localStorage.setItem('wilsy_tenant_id', tenantId);
      localStorage.setItem('wilsy_active_tenant', JSON.stringify({ tenantId, id: tenantId }));
      localStorage.setItem('wilsy_sovereign_user', JSON.stringify({ id: principalId, email, tenantId }));
    }, {
      accessToken: actor.access_token,
      tenantId: actor.tenant_id,
      principalId: actor.principal_id,
      email: actor.email,
    });

    const bootstrapResponsePromise = page.waitForResponse(response => (
      new URL(response.url()).pathname === '/api/auth/workspace-bootstrap'
      && response.request().method() === 'GET'
    ));
    await page.goto('/headquarters?section=hr-workspace', { waitUntil: 'domcontentloaded' });
    const bootstrapResponse = await bootstrapResponsePromise;
    const bootstrapBody = await bootstrapResponse.text();
    expect(bootstrapResponse.status(), `EOS workspace-bootstrap rejected synthetic Founder session: ${bootstrapBody.slice(0, 1200)}`).toBe(200);
    await assertGovernance();

    await page.getByRole('button', { name: 'Review organization decisions', exact: true }).click();
    await expect(page).toHaveURL(/\/headquarters\/organization-approvals\?returnTo=people-governance$/);
    await expect(page.getByRole('heading', { name: 'Organization approvals', exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Back to People Governance', exact: true }).click();
    await assertGovernance();
    await assertHistory(/\/headquarters\/organization-approvals\?returnTo=people-governance$/);
    await page.screenshot({ path: path.join(evidence, 'people-governance-organization-decisions-history.png') });

    await page.getByRole('button', { name: 'Founder headcount decisions', exact: true }).click();
    await expect(page).toHaveURL(/\/headquarters\?section=hiring&returnTo=people-governance$/);
    await expect(page.getByTestId('founder-headcount-decisions')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Founder headcount decisions', exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Back to People Governance', exact: true }).click();
    await assertGovernance();
    await assertHistory(/\/headquarters\?section=hiring&returnTo=people-governance$/);
    await page.screenshot({ path: path.join(evidence, 'people-governance-founder-headcount-history.png') });

    expect(writes).toEqual([]);
    expect(browserErrors).toEqual([]);
    expect(await page.evaluate(() => ({
      tokenPresent: Boolean(localStorage.getItem('wilsy_auth_token')),
      url: location.pathname + location.search,
    }))).toEqual({
      tokenPresent: true,
      url: '/headquarters?section=hr-workspace',
    });
  } finally {
    await context.close();
  }
});

// ARTIFACT: tests/e2e/people-governance-founder-navigation.browser.spec.js
// VERSION: v1.5.0-FOUNDER-BOOTSTRAP-RESPONSE-DIAGNOSTICS
// AUTHORITY BOUNDARY: Read-only navigation; no approval, requisition, employment, invitation, or admission authority.
// TENANT POSTURE: Isolated disposable certification database; no cross-tenant access.
// FAIL-CLOSED POSTURE: Missing actor authority, session continuity, expected route, or evidence fails certification.
// FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive financial execution authority.
// END OF WILSY OS SOVEREIGN ARTIFACT
