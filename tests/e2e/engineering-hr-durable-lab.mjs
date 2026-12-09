/**
 * TITLE: WILSY OS Independent Durable HR Practice Browser
 * VERSION: v1.0.0-SEPARATE-HR-CAPACITY-LAB
 * AUTHORITY: Explicit terminal-operated synthetic HR testing only.
 * EPITOME: Open separately authenticated HR Manager and HR Director browser
 *   contexts in a new isolated company without altering the original company.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-hr-durable-lab.mjs
 * COLLABORATION / OWNERSHIP: Managed isolated runner, canonical EOS IAM, People UI.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.0-SEPARATE-HR-CAPACITY-LAB creates an explicit independent local lab; no HQ handoff, no original session reuse, no fabricated business outcomes.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No tokens or protected profile fields logged; browser contexts confined to the new origin.
 * TENANT BOUNDARY: New UUID synthetic company with exact dedicated database and issuer.
 * AUTHORITY BOUNDARY: Existing synthetic EOS-issued roles; no employment, IAM or production authority.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import fs from 'node:fs/promises';
import { chromium, expect } from '@playwright/test';

const env = process.env;
const origin = env.BROWSER_CERT_BASE_URL || '';
const stateFile = env.BROWSER_CERT_STATE;
const roles = ['hr_manager', 'hr_director'];
const permitted = /^http:\/\/127\.0\.0\.1:[1-9]\d{3,4}$/;
if (env.WILSY_ENGINEERING_STANDALONE_HR !== '1'
    || env.WILSY_ENGINEERING_MANAGED_HR !== '1'
    || env.WILSY_ENGINEERING_TEST_MODE !== 'isolated'
    || env.WILSY_ENV !== 'test' || env.ENV !== 'development'
    || env.WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE
    || env.WILSY_HR_APPLICANT_KMS_PROVIDER !== 'ISOLATED_AESGCM'
    || env.WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER !== 'ISOLATED_AESGCM_MONGO'
    || !process.stdin.isTTY || !process.stdout.isTTY || !stateFile
    || !permitted.test(origin) || Number(new URL(origin).port) > 65535) {
  throw new Error('STANDALONE_HR_ISOLATION_DENIED');
}
const state = JSON.parse(await fs.readFile(stateFile, 'utf8'));
const mongo = new URL(env.MONGODB_URI);
if (!/^wilsy_l8_8m_r3_engineering_[a-f0-9]{20}$/.test(state.database_name || '')
    || mongo.protocol !== 'mongodb:' || mongo.hostname !== '127.0.0.1'
    || mongo.pathname !== '/' + state.database_name || mongo.username || mongo.password
    || mongo.searchParams.get('replicaSet') !== 'wilsyVendorCertRS'
    || mongo.searchParams.get('directConnection') !== 'true'
    || !/^browser-tenant-[a-f0-9]{32}$/.test(state.tenant_id || '')) {
  throw new Error('STANDALONE_HR_FIXTURE_SCOPE_DENIED');
}
const actors = roles.map(role => {
  const actor = state.actors?.[role];
  if (!actor?.access_token || !actor.principal_id || actor.business_role !== 'tenant_' + role) {
    throw new Error('STANDALONE_HR_ACTOR_UNVERIFIED');
  }
  return actor;
});
if (actors[0].principal_id === actors[1].principal_id || actors[0].access_token === actors[1].access_token) {
  throw new Error('STANDALONE_HR_MAKER_CHECKER_COLLISION');
}

async function sourceRead(actor, route) {
  const response = await fetch(origin + route, {
    headers: { Authorization: 'Bearer ' + actor.access_token, 'X-Tenant-ID': state.tenant_id },
    redirect: 'error', signal: AbortSignal.timeout(10000),
  });
  if (!response.ok) throw new Error('STANDALONE_HR_AUTHENTICATED_PREFLIGHT_HTTP_' + response.status);
  return response.json();
}
const readiness = await sourceRead(actors[0], '/api/hr/hiring/profiles/readiness');
if (readiness.state !== 'CONFIGURED_UNVERIFIED' || readiness.encryption_verified !== false) {
  throw new Error('STANDALONE_HR_APPLICANT_CUSTODY_UNAVAILABLE');
}
for (const actor of actors) {
  const candidates = await sourceRead(actor, '/api/hr/hiring/candidates?limit=1&offset=0');
  if (!Array.isArray(candidates.items) || candidates.items.some(row => row.tenant_id !== state.tenant_id)) {
    throw new Error('STANDALONE_HR_TENANT_READBACK_DENIED');
  }
}

const browser = await chromium.launch({
  headless: false,
  ...(env.WILSY_BROWSER_EXECUTABLE ? { executablePath: env.WILSY_BROWSER_EXECUTABLE } : {}),
});
const contexts = [];
try {
  for (let i = 0; i < roles.length; i++) {
    const actor = actors[i];
    const context = await browser.newContext({
      viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg',
      serviceWorkers: 'block',
    });
    contexts.push(context);
    await context.route('**/*', route => {
      const address = route.request().url();
      return address.startsWith(origin + '/') || address.startsWith('blob:' + origin + '/') || address.startsWith('data:')
        ? route.continue() : route.abort('blockedbyclient');
    });
    const page = await context.newPage();
    await page.addInitScript(({ token, allowedOrigin }) => {
      if (location.origin !== allowedOrigin) return;
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, { token: actor.access_token, allowedOrigin: origin });
    await page.goto(origin + '/people/hiring', { waitUntil: 'domcontentloaded' });
    await expect(page).toHaveURL(origin + '/people/hiring', { timeout: 20000 });
    await expect(page.getByText('WILSY', { exact: true }).first()).toBeVisible({ timeout: 20000 });
    console.info('STANDALONE_HR_ROLE_BROWSER_READY=' + roles[i]);
  }
  console.info('STANDALONE_HR_NEW_COMPANY_READY; ORIGINAL_COMPANY_NOT_TOUCHED; PRODUCTION_CERTIFIED=false');
  console.info('Two separate browser contexts. Use HR Manager and HR Director as independently authenticated capacities.');
  console.info('Do not press ENTER until the new synthetic company may be destroyed. ENTER ends only this newly launched lab.');
  await new Promise(resolve => process.stdin.once('data', resolve));
} finally {
  await Promise.all(contexts.map(context => context.close()));
  await browser.close();
}

// ARTIFACT: tests/e2e/engineering-hr-durable-lab.mjs
// VERSION: v1.0.0-SEPARATE-HR-CAPACITY-LAB
// AUTHORITY BOUNDARY: Explicit synthetic local operator only.
// TENANT POSTURE: Distinct UUID-scoped company and independent browser contexts.
// FAIL-CLOSED POSTURE: Scope, source readiness, capacity or authentication failure denies lab admission.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
