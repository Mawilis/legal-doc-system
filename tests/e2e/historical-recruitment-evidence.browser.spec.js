/**
 * TITLE: WILSY OS Historical Recruitment Evidence Browser Certificate
 * VERSION: v1.1.0-HISTORICAL-EVIDENCE-DATE-CONFIRMATION
 * AUTHORITY: Authenticated synthetic HR browser evidence; EOS owns lifecycle and custody authority.
 * EPITOME: Certify post-screening historical evidence custody, independent approval,
 *   correction, supersession, denial and exact source readback without lifecycle mutation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/historical-recruitment-evidence.browser.spec.js
 * COLLABORATION / OWNERSHIP: Playwright runner, disposable Engineering HR fixture,
 *   candidate evidence router, historical recruitment registry and People UI.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.1.0-HISTORICAL-EVIDENCE-DATE-CONFIRMATION certifies deliberate
 *   historical assessment date confirmation in the rendered SUPPLEMENT flow;
 *   v1.0.0-HISTORICAL-RECRUITMENT-EVIDENCE-CUSTODY certifies SUPPLEMENT,
 *   CORRECT and SUPERSEDE operations, maker-checker authorization, stale and
 *   cross-tenant denial, immutable SHA3-512 readback and lifecycle preservation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant only; tokens and applicant names never enter screenshots or evidence files.
 * TENANT BOUNDARY: One disposable UUID tenant from the governed fixture.
 * AUTHORITY BOUNDARY: Browser commands are authenticated source commands; EOS remains authoritative.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial action.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { expect, test } from '@playwright/test';

const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const evidenceDirectory = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidenceDirectory) throw new Error('HISTORICAL_EVIDENCE_DIRECTORY_REQUIRED');
fs.mkdirSync(evidenceDirectory, { recursive: true, mode: 0o700 });
const tenant = state.tenant_id;
const manager = state.actors && state.actors.hr_manager;
const director = state.actors && state.actors.hr_director;
const candidate = state.engineering_departments && state.engineering_departments.hiring_candidates
  && state.engineering_departments.hiring_candidates[0];
if (!manager || !manager.access_token || !director || !director.access_token || !candidate) {
  throw new Error('HISTORICAL_EVIDENCE_DISPOSABLE_SCOPE_REQUIRED');
}

const managerHeaders = { Authorization: 'Bearer ' + manager.access_token, 'X-Tenant-ID': tenant };
const directorHeaders = { Authorization: 'Bearer ' + director.access_token, 'X-Tenant-ID': tenant };
const bytes = Buffer.from('%PDF-1.4\nWILSY synthetic historical recruitment assessment.\n%%EOF');
const digest = value => createHash('sha3-512').update(value).digest('hex');
const uniqueKey = label => 'historical-browser-' + label + '-' + Date.now() + '-' + Math.random().toString(16).slice(2);

async function getCandidate(request, headers) {
  const response = await request.get('/api/hr/hiring/candidates/' + candidate, { headers });
  expect(response.status()).toBe(200);
  return response.json();
}

async function advanceToInterview(page, request) {
  let current = await getCandidate(request, managerHeaders);
  if (current.stage === 'APPLIED') {
    const article = page.getByRole('article', { name: 'Application ' + candidate, exact: true });
    await article.getByRole('button', { name: 'Begin screening', exact: true }).click();
    const dialog = page.locator('.wilsyScreeningDecision');
    await expect(dialog).toBeVisible();
    await dialog.locator('.screeningChoices label[data-choice="SCREENING"] input').check();
    await dialog.getByLabel('Decision notes', { exact: false }).fill(
      'The application and candidate profile were reviewed against the approved role criteria before opening screening.',
    );
    const disclosure = dialog.locator('[data-wilsy-evidence-disclosure]');
    await disclosure.locator('input[type=file]').setInputFiles({
      name: 'Synthetic_Candidate_Profile.pdf', mimeType: 'application/pdf', buffer: bytes,
    });
    const uploadResponse = page.waitForResponse(response =>
      response.request().method() === 'PUT' && response.url().includes('/candidates/' + candidate + '/evidence/'));
    await disclosure.getByRole('button', { name: 'Upload and verify evidence', exact: true }).click();
    expect((await uploadResponse).status()).toBe(201);
    await expect(disclosure.getByText('Document verified', { exact: true })).toBeVisible();
    await dialog.getByRole('button', { name: 'Start screening', exact: true }).click();
    await expect(dialog).toHaveCount(0);
    current = await getCandidate(request, managerHeaders);
  }
  if (current.stage === 'SCREENING') {
    await page.reload();
    const article = page.getByRole('article', { name: 'Application ' + candidate, exact: true });
    await article.getByRole('button', { name: 'Record screening outcome', exact: true }).click();
    const dialog = page.locator('.wilsyScreeningDecision');
    await expect(dialog).toBeVisible();
    await dialog.locator('.screeningChoices label[data-choice="INTERVIEW"] input').check();
    await dialog.getByLabel('Decision notes', { exact: false }).fill(
      'The role-related experience and supporting application material meet the approved criteria for a separately scheduled interview review.',
    );
    await dialog.locator('select').last().selectOption({ label: 'Candidate CV and application' });
    await dialog.getByRole('button', { name: 'Prepare screening report from findings', exact: true }).click();
    const disclosure = dialog.locator('[data-wilsy-evidence-disclosure]');
    await expect(disclosure.getByRole('button', { name: 'Upload and verify evidence', exact: true })).toBeEnabled();
    const uploadResponse = page.waitForResponse(response =>
      response.request().method() === 'PUT' && response.url().includes('/candidates/' + candidate + '/evidence/'));
    await disclosure.getByRole('button', { name: 'Upload and verify evidence', exact: true }).click();
    expect((await uploadResponse).status()).toBe(201);
    await expect(disclosure.getByText('Document verified', { exact: true })).toBeVisible();
    await dialog.getByRole('button', { name: 'Advance to interview', exact: true }).click();
    await expect(dialog).toHaveCount(0);
    current = await getCandidate(request, managerHeaders);
  }
  expect(current.stage).toBe('INTERVIEW');
  return current.revision;
}

async function uploadHistorical(request, amendment, headers, filename) {
  const response = await request.put(
    '/api/hr/hiring/candidates/' + candidate + '/evidence/' + amendment.evidence_id + '/' + amendment.evidence_version_id,
    {
      headers: {
        ...headers,
        'Content-Length': String(bytes.length),
        'X-Evidence-Media-Type': 'application/pdf',
        'X-Evidence-Filename': filename,
        'X-Evidence-Kind': 'SCREENING_ASSESSMENT',
      },
      data: bytes,
    },
  );
  expect(response.status()).toBe(201);
  const receipt = await response.json();
  expect(receipt.storage_provider_id).toBe('isolated_local_aesgcm_v1');
  expect(receipt.content_digest_sha3_512).toBe(digest(bytes));
  return receipt;
}

async function createAndApprove(request, operation, predecessor, label) {
  const body = {
    operation,
    reason: operation + ' is required because the source recruitment record needs a durable, reviewable historical amendment for certification.',
    historical_assessment_date: '2025-06-15',
    ...(predecessor ? {
      predecessor_evidence_id: predecessor.evidence_id,
      predecessor_evidence_version_id: predecessor.evidence_version_id,
    } : {}),
  };
  const prepared = await request.post('/api/hr/hiring/candidates/' + candidate + '/historical-evidence', {
    headers: { ...managerHeaders, 'Idempotency-Key': uniqueKey(label + '-prepare') },
    data: body,
  });
  expect(prepared.status()).toBe(201);
  const amendment = await prepared.json();
  expect(amendment.status).toBe('DRAFT');
  const receipt = await uploadHistorical(request, amendment, managerHeaders, label + '.pdf');
  const submittedResponse = await request.post(
    '/api/hr/hiring/candidates/' + candidate + '/historical-evidence/' + amendment.amendment_id + '/submit',
    {
      headers: { ...managerHeaders, 'Idempotency-Key': uniqueKey(label + '-submit') },
      data: { expected_revision: amendment.revision, reason: 'The encrypted document is ready for independent authorization.' },
    },
  );
  expect(submittedResponse.status()).toBe(200);
  const submitted = await submittedResponse.json();
  expect(submitted.status).toBe('SUBMITTED');
  const approvedResponse = await request.post(
    '/api/hr/hiring/candidates/' + candidate + '/historical-evidence/' + amendment.amendment_id + '/decision',
    {
      headers: { ...directorHeaders, 'Idempotency-Key': uniqueKey(label + '-approve') },
      data: {
        expected_revision: submitted.revision,
        action: 'APPROVE',
        reason: 'Independent HR Director review confirms the custody-backed historical amendment.',
      },
    },
  );
  expect(approvedResponse.status()).toBe(200);
  const approved = await approvedResponse.json();
  expect(approved.status).toBe('APPROVED');
  return { amendment, receipt, submitted, approved };
}

test('authenticated historical evidence remains immutable, independently authorized and persistent', async ({ browser, request }) => {
  test.setTimeout(180000);
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg' });
  const page = await context.newPage();
  try {
    await page.addInitScript(token => {
      localStorage.setItem('wilsy_auth_token', token);
      localStorage.setItem('token', token);
    }, manager.access_token);
    await page.goto('/people/hiring');
    const before = await getCandidate(request, managerHeaders);
    const lifecycleRevision = await advanceToInterview(page, request);
    await page.reload();
    const article = page.getByRole('article', { name: 'Application ' + candidate, exact: true });
    await article.getByRole('button', { name: 'Open application', exact: true }).click();
    await article.getByRole('button', { name: 'Add historical evidence', exact: true }).click();
    const dialog = page.locator('[role="dialog"]');
    await expect(dialog.getByRole('heading', { name: 'Historical recruitment evidence', exact: true })).toBeVisible();
    await dialog.locator('select').first().selectOption('SUPPLEMENT');
    await dialog.locator('input[type=date]').fill('2025-06-15');
    await dialog.getByRole('checkbox', { name: /original assessment date/i }).check();
    await dialog.locator('textarea').fill(
      'The original recruitment assessment was retained outside the source ledger and is being added with an exact historical date and reviewable source basis.',
    );
    await dialog.locator('select').last().selectOption({ label: 'Candidate CV and application' });
    await dialog.getByRole('button', { name: 'Prepare branded assessment preview', exact: true }).click();
    await expect(dialog.getByText(/Screening identity or branding verification failed|Selected:/)).toBeVisible();
    const disclosure = dialog.locator('[data-wilsy-historical-evidence]');
    const generatedPreview = disclosure.getByText(/^Selected: SCR-/, { exact: false });
    if (await generatedPreview.count() === 0) {
      await disclosure.locator('input[type=file]').setInputFiles({
        name: 'Synthetic_Historical_Assessment.pdf', mimeType: 'application/pdf', buffer: bytes,
      });
      await expect(disclosure.getByText('Selected: Synthetic_Historical_Assessment.pdf', { exact: true })).toBeVisible();
    }
    const uploadResponse = page.waitForResponse(response =>
      response.request().method() === 'PUT' && response.url().includes('/candidates/' + candidate + '/evidence/'));
    await disclosure.getByRole('button', { name: 'Upload and verify evidence', exact: true }).click();
    const upload = await uploadResponse;
    if (upload.status() !== 201) throw new Error('HISTORICAL_UPLOAD_FAILED:' + upload.status() + ':' + (await upload.text()).slice(0, 240));
    const receipt = await upload.json();
    expect(receipt.storage_provider_id).toBe('isolated_local_aesgcm_v1');
    await expect(disclosure.getByText('Encrypted custody verified', { exact: true })).toBeVisible();
    await dialog.getByRole('button', { name: 'Submit for independent authorization', exact: true }).click();
    await expect(dialog).toHaveCount(0);
    const afterSubmit = await getCandidate(request, managerHeaders);
    expect(afterSubmit.stage).toBe('INTERVIEW');
    expect(afterSubmit.revision).toBe(lifecycleRevision);

    const historicalResponse = await request.get('/api/hr/hiring/candidates/' + candidate + '/historical-evidence', { headers: managerHeaders });
    expect(historicalResponse.status()).toBe(200);
    const supplement = (await historicalResponse.json()).items.find(item => item.operation === 'SUPPLEMENT');
    expect(supplement && supplement.status).toBe('SUBMITTED');
    const managerDecision = await request.post(
      '/api/hr/hiring/candidates/' + candidate + '/historical-evidence/' + supplement.amendment_id + '/decision',
      {
        headers: { ...managerHeaders, 'Idempotency-Key': uniqueKey('maker-denied') },
        data: { expected_revision: supplement.revision, action: 'APPROVE', reason: 'Maker must not approve the same historical record.' },
      },
    );
    expect([403, 409]).toContain(managerDecision.status());
    const approved = await request.post(
      '/api/hr/hiring/candidates/' + candidate + '/historical-evidence/' + supplement.amendment_id + '/decision',
      {
        headers: { ...directorHeaders, 'Idempotency-Key': uniqueKey('supplement-approve') },
        data: { expected_revision: supplement.revision, action: 'APPROVE', reason: 'Independent HR Director review confirms the historical evidence.' },
      },
    );
    expect(approved.status()).toBe(200);
    expect((await approved.json()).status).toBe('APPROVED');
    const stale = await request.post(
      '/api/hr/hiring/candidates/' + candidate + '/historical-evidence/' + supplement.amendment_id + '/decision',
      {
        headers: { ...directorHeaders, 'Idempotency-Key': uniqueKey('stale') },
        data: { expected_revision: 1, action: 'APPROVE', reason: 'Stale source revision must fail closed.' },
      },
    );
    expect(stale.status()).toBe(409);

    const correction = await createAndApprove(request, 'CORRECT', supplement, 'historical-correction');
    const supersession = await createAndApprove(request, 'SUPERSEDE', correction.amendment, 'historical-supersession');
    const finalCandidate = await getCandidate(request, managerHeaders);
    expect(finalCandidate.stage).toBe('INTERVIEW');
    expect(finalCandidate.revision).toBe(lifecycleRevision);
    const finalRowsResponse = await request.get('/api/hr/hiring/candidates/' + candidate + '/historical-evidence', { headers: managerHeaders });
    const finalRows = (await finalRowsResponse.json()).items;
    expect(finalRows.filter(item => item.status === 'APPROVED').map(item => item.operation)).toEqual(['SUPPLEMENT', 'CORRECT', 'SUPERSEDE']);
    expect(finalRows.find(item => item.amendment_id === correction.amendment.amendment_id).predecessor_evidence_id).toBe(supplement.evidence_id);
    expect(finalRows.find(item => item.amendment_id === supersession.amendment.amendment_id).predecessor_evidence_id).toBe(correction.amendment.evidence_id);

    const read = await request.get(
      '/api/hr/hiring/candidates/' + candidate + '/evidence/' + receipt.evidence_id + '/' + receipt.evidence_version_id,
      { headers: directorHeaders },
    );
    expect(read.status()).toBe(200);
    const readBytes = await read.body();
    expect(readBytes.subarray(0, 5).toString()).toBe('%PDF-');
    expect(read.headers()['x-content-digest-sha3-512']).toBe(digest(readBytes));
    fs.writeFileSync(path.join(evidenceDirectory, 'historical-recruitment-evidence.json'), JSON.stringify({
      candidate_id: candidate,
      tenant_id: tenant,
      lifecycle_stage: finalCandidate.stage,
      lifecycle_revision: finalCandidate.revision,
      evidence_id: receipt.evidence_id,
      evidence_version_id: receipt.evidence_version_id,
      content_digest_sha3_512: digest(readBytes),
      supplement_amendment_id: supplement.amendment_id,
      correction_amendment_id: correction.amendment.amendment_id,
      supersession_amendment_id: supersession.amendment.amendment_id,
    }), { mode: 0o600 });
    await page.screenshot({ path: path.join(evidenceDirectory, 'historical-recruitment-evidence-verified.png') });

    const invalidToken = await request.get('/api/hr/hiring/candidates/' + candidate + '/historical-evidence', {
      headers: { Authorization: 'Bearer revoked-or-stale-token', 'X-Tenant-ID': tenant },
    });
    expect([401, 403]).toContain(invalidToken.status());
    const foreignTenant = await request.get('/api/hr/hiring/candidates/' + candidate + '/historical-evidence', {
      headers: { ...managerHeaders, 'X-Tenant-ID': 'browser-tenant-00000000000000000000000000000000' },
    });
    expect([401, 403, 404]).toContain(foreignTenant.status());
    expect(before.candidate_id).toBe(candidate);
  } finally {
    await context.close();
  }
});

// ARTIFACT: historical-recruitment-evidence.browser.spec.js
// VERSION: v1.1.0-HISTORICAL-EVIDENCE-DATE-CONFIRMATION
// AUTHORITY BOUNDARY: Authenticated synthetic evidence only; EOS remains authority.
// TENANT POSTURE: Exact disposable UUID tenant and candidate scope.
// FAIL-CLOSED POSTURE: Missing custody, independent decision, digest readback,
//   denial, lineage or lifecycle preservation fails certification.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
