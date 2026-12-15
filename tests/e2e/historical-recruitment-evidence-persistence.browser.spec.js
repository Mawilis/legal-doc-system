/**
 * TITLE: WILSY OS Historical Recruitment Evidence Restart Certificate
 * VERSION: v1.0.0-HISTORICAL-RECRUITMENT-RESTART-READBACK
 * AUTHORITY: Authenticated synthetic EOS restart evidence; EOS owns custody truth.
 * EPITOME: Re-read the historical amendment ledger and encrypted PDF after the
 *   exact managed browser runner restarts its owned EOS and Vite processes.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/historical-recruitment-evidence-persistence.browser.spec.js
 * COLLABORATION / OWNERSHIP: run-browser-cert.mjs and historical recruitment browser certificate.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-HISTORICAL-RECRUITMENT-RESTART-READBACK proves durable
 *   candidate stage, amendment statuses, audit receipts, encrypted object bytes
 *   and SHA3-512 readback survive an owned process restart.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Metadata-only evidence file; no token or PII output.
 * TENANT BOUNDARY: Exact disposable UUID tenant and candidate from state.
 * AUTHORITY BOUNDARY: Readback only; no new command or IAM authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const evidenceDirectory = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
const record = JSON.parse(fs.readFileSync(evidenceDirectory + '/historical-recruitment-evidence.json', 'utf8'));
const manager = state.actors.hr_manager;
const headers = { Authorization: 'Bearer ' + manager.access_token, 'X-Tenant-ID': state.tenant_id };
const sha3 = value => createHash('sha3-512').update(value).digest('hex');

test('historical evidence and audit survive the owned EOS restart', async ({ browser, request }) => {
  test.setTimeout(60000);
  const candidateResponse = await request.get('/api/hr/hiring/candidates/' + record.candidate_id, { headers });
  expect(candidateResponse.status()).toBe(200);
  const candidate = await candidateResponse.json();
  expect(candidate.tenant_id).toBe(state.tenant_id);
  expect(candidate.stage).toBe(record.lifecycle_stage);
  expect(candidate.revision).toBe(record.lifecycle_revision);

  const listResponse = await request.get('/api/hr/hiring/candidates/' + record.candidate_id + '/historical-evidence', { headers });
  expect(listResponse.status()).toBe(200);
  const rows = (await listResponse.json()).items;
  expect(rows.filter(row => row.status === 'APPROVED').map(row => row.operation)).toEqual(['SUPPLEMENT', 'CORRECT', 'SUPERSEDE']);
  for (const amendmentId of [record.supplement_amendment_id, record.correction_amendment_id, record.supersession_amendment_id]) {
    const auditResponse = await request.get('/api/hr/hiring/candidates/' + record.candidate_id + '/historical-evidence/' + amendmentId + '/audit', { headers });
    expect(auditResponse.status()).toBe(200);
    const actions = (await auditResponse.json()).items.map(item => item.action);
    expect(actions).toEqual(['CREATE', 'SUBMIT', 'APPROVE']);
  }
  const evidenceResponse = await request.get(
    '/api/hr/hiring/candidates/' + record.candidate_id + '/evidence/' + record.evidence_id + '/' + record.evidence_version_id,
    { headers },
  );
  expect(evidenceResponse.status()).toBe(200);
  const bytes = await evidenceResponse.body();
  expect(bytes.subarray(0, 5).toString()).toBe('%PDF-');
  expect(sha3(bytes)).toBe(record.content_digest_sha3_512);
  expect(evidenceResponse.headers()['x-content-digest-sha3-512']).toBe(record.content_digest_sha3_512);

  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  try {
    await page.addInitScript(token => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, manager.access_token);
    await page.goto('/people/hiring');
    await expect(page.getByRole('article', { name: 'Application ' + record.candidate_id, exact: true })).toContainText('Interview');
  } finally {
    await context.close();
  }
});

// ARTIFACT: historical-recruitment-evidence-persistence.browser.spec.js
// VERSION: v1.0.0-HISTORICAL-RECRUITMENT-RESTART-READBACK
// AUTHORITY BOUNDARY: Authenticated source readback only.
// TENANT POSTURE: Exact disposable UUID tenant.
// FAIL-CLOSED POSTURE: Missing restart persistence, audit, custody or digest fails.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
