/**
 * TITLE: WILSY OS approved interview next-action and execution certificate
 * VERSION: v1.5.0-PERSISTED-INTERVIEW-JOURNEY
 * AUTHORITY: Disposable authenticated EOS source commands and rendered browser evidence.
 * EPITOME: Certify compact approval truth, capacity-specific scheduling, named
 * panel assignment, simulated interview execution, immutable scorecards and a
 * separate Director decision without altering any canonical company records.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/interview-approval-next-action.browser.spec.js
 * COLLABORATION / OWNERSHIP: Existing browser fixture, HR plan/workspace,
 * interview session, panel, scorecard and outcome source registries.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.5.0-PERSISTED-INTERVIEW-JOURNEY checks collapsed appointments, access requests, panel attendance and draft offers. Verifies the rendered
 * calendar tile size, dynamic weekday/month, timezone-aware time hierarchy,
 * midnight date-boundary presentation, mobile containment and beside-summary edit action.
 * HISTORICAL CHANGELOG: v1.3.0-DRAFT-CONFIRMATION-READBACK-CERT verifies the compact persisted
 * draft confirmation workspace, sentence-case appointment facts, refresh recovery,
 * source-consistent prerequisite guidance and unobscured primary confirmation action.
 * HISTORICAL CHANGELOG: v1.2.0-APPROVAL-TO-SCHEDULING-CONTEXT-CERT adds authenticated rendered
 * scheduler role/candidate context and explicit internal-versus-external availability evidence.
 * HISTORICAL CHANGELOG: v1.1.0-APPROVAL-TO-INDEPENDENT-DECISION-CERT adds authenticated rendered
 * contrast, density, keyboard, navigation, cloud-independent custody and full
 * synthetic interview lifecycle readbacks with stale and tenant denial, plus
 * bounded progress diagnostics for scheduler field-level certification.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: UUID synthetic tenant only; no bearer or contact
 * data written to evidence. No invitations or external messages are sent.
 * TENANT BOUNDARY: Canonical and restored database targets are runner-denied.
 * AUTHORITY BOUNDARY: EOS authorizes commands; screenshots never grant access.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial commands.
 */
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';

// Authentication challenges, passwords and issuer files must never enter traces.
test.use({trace:'off',screenshot:'off',video:'off'});
const state = JSON.parse(fs.readFileSync(process.env.BROWSER_CERT_STATE, 'utf8'));
const tenant = state.tenant_id;
const manager = state.actors?.hr_manager;
const director = state.actors?.hr_director;
const peer = state.actors?.hr_peer;
const candidate = state.engineering_departments?.hiring_candidates?.[0];
if (!tenant?.startsWith('browser-tenant-') || !manager || !director || !peer || !candidate) {
  throw new Error('INTERVIEW_CERT_DISPOSABLE_AUTHORITY_REQUIRED');
}
const headersFor = actor => actor.access_token ? { Authorization: 'Bearer ' + actor.access_token, 'X-Tenant-ID': tenant } : {};
const managerHeaders = headersFor(manager);
const directorHeaders = headersFor(director);
const bytes = Buffer.from('%PDF-1.4\nSynthetic interview certification profile and assessment evidence.\n%%EOF');
const evidenceDirectory = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (!evidenceDirectory) throw new Error('INTERVIEW_CERT_EVIDENCE_DIRECTORY_REQUIRED');
fs.mkdirSync(evidenceDirectory, { recursive: true, mode: 0o700 });

/**
 * @description Submit exactly one scoped test command; transport uncertainty
 * fails rather than replaying. Stable status diagnostics exclude bearer data.
 * @institutional Only independently authenticated EOS receipts are accepted.
 */
async function command(request, actor, route, data, expected = 201) {
  let response;
  try { response = await request.post(route, { headers: { ...headersFor(actor), 'Idempotency-Key': 'interview-cert-' + randomUUID() }, data }); }
  catch { throw new Error('INTERVIEW_CERT_COMMAND_TRANSPORT_UNVERIFIED'); }
  const body = await response.json();
  const code = typeof body.detail === 'string' && /^[A-Z0-9_]+$/.test(body.detail) ? body.detail : 'DETAIL_OMITTED';
  expect(response.status(), route + ': ' + code).toBe(expected);
  return body;
}

/** @description Independently read one scoped source without leaking request headers. */
async function read(request, actor, route) {
  let response;
  try { response = await request.get(route, { headers: headersFor(actor) }); }
  catch { throw new Error('INTERVIEW_CERT_READ_TRANSPORT_UNVERIFIED'); }
  const body=await response.json();
  const code=typeof body.detail==='string'&&/^[A-Z0-9_]+$/.test(body.detail)?body.detail:'NO_CODE';
  expect(response.status(),route+' '+code).toBe(200);
  return body;
}

/** @description Open an isolated browser actor; existing sessions are never replaced. */
async function actorPage(browser, actor) {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg' });
  const page = await context.newPage();
  await page.addInitScript(token => { localStorage.setItem('wilsy_auth_token', token); localStorage.setItem('token', token); }, actor.access_token);
  return { context, page };
}

/** @description Measure actual rendered text paint, effective background and target visibility. */
async function paint(locator) {
  return locator.evaluate(element => {
    const style = getComputedStyle(element);
    let parent = element, background = '';
    while (parent) {
      const value = getComputedStyle(parent).backgroundColor;
      if (value !== 'rgba(0, 0, 0, 0)' && value !== 'transparent') { background = value; break; }
      parent = parent.parentElement;
    }
    const rect = element.getBoundingClientRect();
    return { color: style.color, fill: style.webkitTextFillColor, background,
      transform: style.textTransform, opacity: style.opacity, height: rect.height,
      className: element.className, parentClassName: element.parentElement?.className || '' };
  });
}
const luminance = color => (color.match(/[\d.]+/g) || []).slice(0, 3).map(Number).map(value => value / 255)
  .map(value => value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4)
  .reduce((total, value, index) => total + value * [.2126, .7152, .0722][index], 0);
const contrast = (a, b) => (Math.max(luminance(a), luminance(b)) + .05) / (Math.min(luminance(a), luminance(b)) + .05);

/** @description Verify a primary target is reachable and unobscured by Companion or shell controls. */
async function unobscured(locator) {
  await locator.scrollIntoViewIfNeeded();
  expect(await locator.evaluate(element => {
    const rect = element.getBoundingClientRect();
    const target = document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2);
    return element === target || element.contains(target);
  })).toBe(true);
}

/** @description Reuse the governed synthetic screening setup; no source bypass. */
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


test('approved assessment routes to authorized scheduling and governed panel decisions', async ({ browser, request }) => {
  test.setTimeout(240000);
  if(process.env.WILSY_CERT_INTERVIEW_RESTART==='1'){
    const content=fs.readFileSync(path.join(evidenceDirectory,'interview-approval-execution.json'),'utf8');
    expect(createHash('sha3-512').update(content).digest('hex')).toBe(
      fs.readFileSync(path.join(evidenceDirectory,'interview-approval-execution.sha3-512'),'utf8'));
    const saved=JSON.parse(content).readback;
    const interviewPath='/api/hr/hiring/candidates/'+candidate+'/interviews/'+saved.interview_id;
    const restored=await actorPage(browser,manager);
    try{
      await restored.page.goto('/people/hiring');
      await expect(restored.page.getByTestId('my-work-global-entry')).toHaveCount(0);
      const candidateSource=await read(restored.page.request,manager,'/api/hr/hiring/candidates/'+candidate);
      expect(candidateSource.stage).toBe('SELECTED');
      expect(await read(request,manager,'/api/hr/candidate-enrollments/candidates/'+candidate+'/workflow'))
        .toMatchObject({step:'ACTIVATED',authorized:false,receipt:{action:'APPROVE',fingerprint:saved.approval}});
      expect(await read(request,manager,interviewPath)).toMatchObject({status:'COMPLETED',revision:saved.interview_revision});
      expect(await read(request,director,interviewPath+'/selection')).toMatchObject({decision:'APPROVE'});
      expect(await read(request,manager,'/api/hr/hiring/offers/'+saved.offer_id))
        .toMatchObject({candidate_id:candidate,status:'DRAFT',delivery_state:'NOT_QUEUED'});
      console.info('[INTERVIEW-CERT] restart-readback-verified');
    }finally{await restored.context.close();}
    return;
  }
  const managerBrowser = await actorPage(browser, manager);
  const directorBrowser = await actorPage(browser, director);
  const page = managerBrowser.page;
  const check = directorBrowser.page;
  const custody = [];
  page.on('response', async response => {
    if (response.request().method() === 'PUT' && response.url().includes('/candidates/' + candidate + '/evidence/') && response.status() === 201) {
      custody.push(await response.json());
    }
  });
  const evidence = { scenario: 'Disposable simulated interview; no live Founder or candidate acceptance', styles: [] };
  try {
    await page.goto('/people/hiring');
    await advanceToInterview(page, request);
    console.info('[INTERVIEW-CERT] candidate-at-interview');
    const current = await read(request, manager, '/api/hr/hiring/candidates/' + candidate);
    const rid = current.requisition_id;
    const route = '/api/hr/hiring/requisitions/' + rid + '/interview-plans';
    const criteria = ['role_competence', 'problem_solving', 'communication', 'professional_conduct'].map(code => ({
      code, question: 'Explain a role-related example that demonstrates ' + code + ' and its observable outcome.',
      anchors: { '1': 'No relevant observable job evidence.', '3': 'Adequate observable job evidence.', '5': 'Consistent exceptional job evidence.' },
      weight_basis_points: 2500,
    }));
    const draft = await command(request, manager, route, { plan_version: 1, criteria });
    const planRoute = route + '/' + draft.plan_id;
    const submitted = await command(request, manager, planRoute + '/submit', { expected_revision: draft.revision, action: 'SUBMIT', reason_code: 'Synthetic job-related rubric prepared for independent review.' }, 200);
    await command(request, manager, planRoute + '/decision', { expected_revision: submitted.revision, action: 'APPROVE', reason_code: 'Maker cannot independently approve this assessment.' }, 403);
    await check.goto('/people/hiring?workspace=interviews&standards=1&requisitionId=' + rid + '&planId=' + draft.plan_id);
    console.info('[INTERVIEW-CERT] director-plan-pending');
    const pending = check.locator('.wilsyPlanNextAction .wilsyDecisionRequired');
    await expect(pending).toHaveText('Next action · Independent decision');
    const pendingPaint = await paint(pending);
    expect(pendingPaint.color).toBe('rgb(133, 77, 14)');
    expect(pendingPaint.fill).toBe(pendingPaint.color);
    expect(contrast(pendingPaint.fill, pendingPaint.background)).toBeGreaterThanOrEqual(4.5);
    await check.getByLabel('Decision reason', { exact: true }).fill('Independent synthetic review confirms role-specific questions and anchors.');
    const decide = check.getByRole('button', { name: 'Record independent decision', exact: true });
    await unobscured(decide);
    await decide.click();
    const card = check.getByTestId('interview-assessment-card').filter({ has: check.getByText('Approved', { exact: true }) });
    await expect(card).toBeVisible();
    await expect(card.getByRole('button', { name: 'View approved assessment', exact: true })).toHaveAttribute('aria-expanded', 'false');
    await expect(check.getByRole('button', { name: 'Record independent decision', exact: true })).toHaveCount(0);
    await expect(check.getByText(/Approved assessment ready|Assessment approved · Interview scheduling/)).toHaveCount(0);
    const approved = await read(request, director, planRoute);
    expect(approved).toMatchObject({ status: 'APPROVED', revision: submitted.revision + 1, rubric_fingerprint: draft.rubric_fingerprint });
    for (const mode of ['day', 'night']) {
      for (const width of [1440, 390]) {
        await check.setViewportSize({ width, height: 900 });
        await check.evaluate(mode => { document.documentElement.dataset.mode = mode; }, mode);
        const style = await paint(card.locator('.wilsyPlanState'));
        expect(style.transform).toBe('none');
        expect(style.color).toBe('rgb(22, 101, 52)');
        expect(style.fill).toBe(style.color);
        expect(contrast(style.fill, style.background)).toBeGreaterThanOrEqual(4.5);
        expect((await card.boundingBox()).height).toBeLessThanOrEqual(width < 600 ? 180 : 100);
        expect(await check.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBe(true);
        await expect(check.getByTestId('my-work-global-entry')).toHaveCount(0);
        evidence.styles.push({ mode, width, approved: style });
      }
    }
    await check.setViewportSize({ width: 1440, height: 900 });
    const handoff = check.getByTestId('interview-capacity-handoff').first();
    await expect(handoff).toContainText('HR Manager: schedule the interview.');
    const handoffPaint = await paint(handoff);
    expect(handoffPaint.color, JSON.stringify(handoffPaint)).toBe('rgb(133, 77, 14)');
    expect(contrast(handoffPaint.fill, handoffPaint.background)).toBeGreaterThanOrEqual(4.5);
    await expect(check.getByRole('button', { name: 'Schedule interview', exact: true })).toHaveCount(0);
    // The Director's authenticated scheduling dependency must independently deny.
    const denied = await request.get('/api/hr/hiring/candidates/' + candidate + '/interview-panel-options', { headers: directorHeaders });
    expect(denied.status()).toBe(403);
    const foreign = await request.get(planRoute, { headers: { ...managerHeaders, 'X-Tenant-ID': state.foreign_tenant_id } });
    expect([403, 404]).toContain(foreign.status());
    await command(request, director, planRoute + '/decision', { expected_revision: submitted.revision, action: 'REJECT', reason_code: 'Stale decision cannot change an approved assessment.' }, 409);
    expect(await read(request, director, planRoute)).toEqual(approved);
    await check.screenshot({ path: path.join(evidenceDirectory, 'interview-approved-director.png') });
    console.info('[INTERVIEW-CERT] director-handoff-verified');

    await page.goto('/people/hiring?workspace=interviews');
    console.info('[INTERVIEW-CERT] manager-queue');
    const application = page.getByRole('article', { name: 'Application ' + candidate, exact: true });
    const schedule = application.getByRole('button', { name: 'Schedule interview', exact: true });
    await expect(schedule).toBeEnabled();
    await expect(application.getByRole('button', { name: 'View approved assessment', exact: true })).toBeVisible();
    await unobscured(schedule);
    await application.getByRole('button', { name: 'View approved assessment', exact: true }).click();
    await expect(page).toHaveURL(/standards=1.*planId=/);
    await expect(page.getByRole('button', { name: 'Close assessment', exact: true })).toBeVisible();
    await page.goto('/people/hiring?workspace=interviews');
    await application.getByRole('button', { name: 'Schedule interview', exact: true }).click();
    const scheduler = page.getByTestId('focused-interview-scheduler');
    await expect(scheduler).toBeVisible();
    await expect(page.getByTestId('interview-scheduling-context')).toContainText(candidate);
    await expect(page.getByTestId('interview-availability-boundary')).toContainText('missing provider data is never treated as available');
    const availabilityPaint = await paint(page.getByTestId('interview-availability-boundary').locator('strong'));
    expect(availabilityPaint.color).toBe('rgb(113, 63, 18)');
    expect(availabilityPaint.fill).toBe(availabilityPaint.color);
    expect(contrast(availabilityPaint.fill, availabilityPaint.background)).toBeGreaterThanOrEqual(4.5);
    console.info('[INTERVIEW-CERT] scheduler-open');
    await expect(page).toHaveURL(/workspace=interviews&requisitionId=/);
    await expect(page.getByTestId('my-work-global-entry')).toHaveCount(0);
    console.info('[INTERVIEW-CERT] scheduler-route');
    const boundaryStart = new Date(Date.now() + 86400000);
    boundaryStart.setHours(23, 30, 0, 0);
    const localBoundaryStart = [boundaryStart.getFullYear(), String(boundaryStart.getMonth() + 1).padStart(2, '0'), String(boundaryStart.getDate()).padStart(2, '0')].join('-')
      + 'T' + [String(boundaryStart.getHours()).padStart(2, '0'), String(boundaryStart.getMinutes()).padStart(2, '0')].join(':');
    await page.locator('#wilsy-interview-start').fill(localBoundaryStart);
    await page.getByRole('button', { name: '90 min', exact: true }).click();
    console.info('[INTERVIEW-CERT] start-filled');
    await page.getByLabel('Interview type', { exact: true }).selectOption('PANEL');
    console.info('[INTERVIEW-CERT] type-selected');
    await page.getByRole('checkbox', { name: 'Synthetic HRPeer', exact: true }).check();
    console.info('[INTERVIEW-CERT] peer-selected');
    await page.getByPlaceholder('Approved provider meeting reference (add before scheduling)', { exact: true }).fill('Synthetic certification room; no external meeting');
    console.info('[INTERVIEW-CERT] meeting-ref-filled');
    const save = page.getByRole('button', { name: 'Save interview draft', exact: true });
    await expect(save).toBeEnabled();
    await unobscured(save);
    const calendarExpectation = await page.locator('#wilsy-interview-start').evaluate(input => {
      const date = new Date(input.value);
      const parts = new Intl.DateTimeFormat(undefined, { month: 'long', weekday: 'long', day: 'numeric' }).formatToParts(date);
      return Object.fromEntries(parts.filter(part => ['month', 'weekday', 'day'].includes(part.type)).map(part => [part.type, part.value]));
    });
    await save.focus();
    await page.keyboard.press('Enter');
    const draftSummary = page.getByTestId('draft-appointment-summary');
    await expect(draftSummary).toBeVisible();
    await expect(draftSummary).toContainText('Appointment saved and verified');
    await expect(draftSummary).toContainText('Panel interview');
    await expect(draftSummary).toContainText('Synthetic certification room; no external meeting');
    await expect(draftSummary).toContainText('minutes');
    const tile = page.getByTestId('appointment-calendar-tile');
    await expect(tile).toBeVisible();
    const tileBox = await tile.boundingBox();
    expect(tileBox.width).toBeGreaterThanOrEqual(76);
    expect(tileBox.width).toBeLessThanOrEqual(84);
    expect(tileBox.height).toBeGreaterThanOrEqual(76);
    expect(tileBox.height).toBeLessThanOrEqual(92);
    await expect(tile).toHaveAttribute('aria-label', new RegExp(calendarExpectation.weekday + '.*' + calendarExpectation.month + '.*' + calendarExpectation.day));
    const hierarchy = await page.evaluate(() => ({
      time: Number.parseFloat(getComputedStyle(document.querySelector('[data-testid="appointment-time"]')).fontSize),
      meta: Number.parseFloat(getComputedStyle(document.querySelector('[data-testid="appointment-timezone"]')).fontSize),
    }));
    expect(hierarchy.time).toBeGreaterThan(hierarchy.meta);
    await expect(page.getByRole('button', { name: 'Edit draft', exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Edit draft', exact: true })).toHaveCSS('min-height', '42px');
    const tilePaint = await paint(tile.locator('.wilsyInterviewCalendarMonth'));
    expect(tilePaint.color).toBe('rgb(255, 255, 255)');
    expect(contrast(tilePaint.fill, tilePaint.background)).toBeGreaterThanOrEqual(4.5);
    await page.setViewportSize({ width: 390, height: 900 });
    await expect(tile).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBe(true);
    await page.setViewportSize({ width: 1440, height: 900 });
    const confirm = page.getByRole('button', { name: 'Confirm interview schedule', exact: true });
    await expect(confirm).toBeDisabled();
    await expect(confirm).toHaveCSS('min-height', '42px');
    await page.reload();
    await expect(page.getByRole('button', { name: 'Schedule interview', exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Schedule interview', exact: true }).click();
    await expect(page.getByTestId('draft-appointment-summary')).toContainText('Synthetic certification room; no external meeting');
    await expect(tile).toBeVisible();
    await scheduler.getByRole('button',{name:'Schedule interview',exact:true}).click();
    const recoveredConfirm = page.getByRole('button', { name: 'Confirm interview schedule', exact: true });
    await expect(recoveredConfirm).toBeDisabled();
    await page.getByLabel('Action reason', { exact: true }).fill('Synthetic panel, approved rubric and room independently verified.');
    await expect(recoveredConfirm).toBeEnabled();
    await unobscured(recoveredConfirm);
    await recoveredConfirm.click();
    console.info('[INTERVIEW-CERT] schedule-confirmed');
    await expect(draftSummary).toContainText('Scheduled in EOS');
    await expect(draftSummary.getByTestId('appointment-time')).toContainText('23:30 – 01:00');
    const endDay=await page.evaluate(start=>{
      const end=new Date(new Date(start).getTime()+90*60000);
      const part=options=>new Intl.DateTimeFormat(undefined,options).format(end);
      return part({weekday:'long'})+', '+part({day:'numeric'})+' '+part({month:'long'});
    },localBoundaryStart);
    await expect(draftSummary.getByTestId('appointment-time')).toContainText(endDay);
    await expect(tile).toBeVisible();
    await expect(tile).toHaveCount(1);
    await expect(page.getByTestId('my-work-global-entry')).toHaveCount(0);
    const sessions = await read(request, manager, '/api/hr/hiring/candidates/' + candidate + '/interviews');
    expect(sessions.items).toHaveLength(1);
    let interview = sessions.items[0];
    expect(interview.status).toBe('SCHEDULED');
    expect(interview.booking.panel_principal_ids).toEqual(expect.arrayContaining([manager.principal_id, peer.principal_id]));
    expect(interview.booking.panel_principal_ids).toHaveLength(2);
    expect(interview.booking.assessment_plan_fingerprint).toBe(approved.rubric_fingerprint);
    await page.reload();
    await application.getByRole('button', {name:'Schedule interview', exact:true}).click();
    const manage = scheduler.getByRole('button', {name:'Manage interview', exact:true});
    await expect(manage).toHaveAttribute('aria-expanded','false');
    await expect(tile).toBeVisible();
    await expect(draftSummary).toContainText('Synthetic certification room; no external meeting');
    await manage.click();
    await expect(tile).toBeVisible();
    await scheduler.getByRole('button', {name:'Close interview actions'}).click();
    await expect(tile).toBeVisible();
    await expect(tile).toHaveCount(1);
    await expect(scheduler.getByTestId('interview-inline-actions')).toHaveCount(0);
    // Exact source re-read proves the persisted schedule survives browser refresh.
    expect((await read(request, manager, '/api/hr/hiring/candidates/' + candidate + '/interviews/' + interview.interview_id)).status).toBe('SCHEDULED');
    await scheduler.getByTestId('draft-appointment-summary').screenshot({path:path.join(evidenceDirectory,'interview-scheduled-panel.png')});
    console.info('[INTERVIEW-CERT] schedule-readback');
    const interviewRoute = '/api/hr/hiring/candidates/' + candidate + '/interviews/' + interview.interview_id;
    const portal = interviewRoute + '/portal-access';
    await scheduler.getByRole('button',{name:'Request portal access setup'}).click();
    await expect(page.getByTestId('candidate-enrollment-workflow')).toBeVisible();
    const enrollmentPanel = page.getByTestId('candidate-enrollment-workflow');
    await enrollmentPanel.getByText('Open enrollment workflow').click();
    await expect(enrollmentPanel.getByLabel('Signed identity proof')).toBeVisible();
    await expect(enrollmentPanel.getByRole('button',{name:'Submit enrollment'})).toBeEnabled();
    for(const target of [enrollmentPanel.locator('summary.enrollmentPrimary'),enrollmentPanel.getByRole('button',{name:'Submit enrollment'})]){
      const style=await paint(target);
      expect(contrast(style.fill,style.background)).toBeGreaterThanOrEqual(4.5);
      expect(style.height).toBeGreaterThanOrEqual(42);
      evidence.styles.push(style);
    }
    await enrollmentPanel.screenshot({path:path.join(evidenceDirectory,'enrollment-proposal.png')});
    const requested = await read(request,manager,portal);
    expect(requested).toMatchObject({request_status:'REQUESTED',activation_delivery_verified:false,
      interview_revision:interview.revision,candidate_id:candidate});
    const myWork = await read(request,manager,'/api/my-work');
    expect(myWork.items.some(item=>item.work_item_id==='CANDIDATE_ENROLLMENT:PROPOSAL:'+candidate)).toBe(true);
    const foreignRequest = await request.get(portal,{headers:{...managerHeaders,'X-Tenant-ID':state.foreign_tenant_id}});
    expect([403,404]).toContain(foreignRequest.status());
    const consentPath = '/api/hr/hiring/candidate-portal/interviews/candidates/'+candidate+'/contact-consent';
    expect((await request.get(consentPath,{headers:managerHeaders})).status()).toBe(403);
    await page.reload();
    await application.getByRole('button',{name:'Schedule interview',exact:true}).click();
    await expect(tile).toBeVisible();
    await expect(page.getByTestId('candidate-enrollment-workflow')).toBeVisible();
    expect((await read(request,manager,portal)).request_id).toBe(requested.request_id);
    const scope='/api/hr/candidate-enrollments';
    const workflow=scope+'/candidates/'+candidate;
    const proof=state.engineering_departments.issuer_proof;
    expect(proof.attestation.candidate_id).toBe(candidate);
    const reason='Disposable candidate identity review for the scheduled interview.';
    for(const [path,policy] of [[scope+'/policy',{max_validity_days:5,
      valid_from:new Date(Date.now()-60000).toISOString(),valid_until:new Date(Date.now()+864000000).toISOString()}],
      ['/api/hr/candidate-capacity',{max_active_candidates:1}]]){
      const proposal=await command(request,manager,path+'/proposals',{...policy,reason});
      await command(request,director,path+'/decision',{expected_revision:proposal.revision,decision:'APPROVE',reason},200);
    }
    const file={name:'synthetic.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(proof))};
    await enrollmentPanel.getByText('Open enrollment workflow').click();
    await enrollmentPanel.getByLabel('Signed identity proof').setInputFiles(file);
    const submittedProof=page.waitForResponse(r=>r.url().endsWith(workflow+'/proposals'));
    await enrollmentPanel.getByRole('button',{name:'Submit enrollment'}).click();
    expect((await submittedProof).status()).toBe(201);
    await expect(enrollmentPanel.getByText(/Proposal recorded/)).toBeVisible();
    expect(await read(request,manager,workflow+'/workflow')).toMatchObject({step:'REVIEW',authorized:false});
    expect((await read(request,director,'/api/my-work')).items.some(item=>
      item.work_item_id==='CANDIDATE_ENROLLMENT:REVIEW:'+candidate)).toBe(true);
    const review={expected_revision:1,decision:'APPROVE',valid_until:new Date(Date.now()+86400000).toISOString(),proof,reason};
    await command(request,manager,workflow+'/decision',review,403);
    await check.goto('/my-work');
    await check.getByRole('button',{name:/^Review candidate identity enrollment,/}).click();
    const assignment=check.getByTestId('candidate-enrollment-workflow');
    await assignment.getByLabel('Independent decision').selectOption('APPROVE');
    await expect(assignment.getByLabel('Valid until')).toBeVisible();
    await assignment.getByLabel('Decision reason').fill(reason);
    const date=await check.evaluate(()=>{const day=new Date(Date.now()+86400000);
      return new Date(day.getTime()-day.getTimezoneOffset()*60000).toISOString().slice(0,16);});
    await assignment.getByLabel('Valid until').fill(date);
    await assignment.getByLabel('Signed identity proof').setInputFiles(file);
    const reviewed=check.waitForResponse(r=>r.url().endsWith(workflow+'/decision'));
    await assignment.getByRole('button',{name:'Record decision'}).click();
    expect((await reviewed).status()).toBe(200);
    await expect(check.getByRole('button',{name:/^Review candidate identity enrollment,/})).toHaveCount(0);
    expect(await read(request,manager,workflow+'/workflow')).toMatchObject({step:'PROVISION',authorized:true,
      receipt:{action:'APPROVE',revision:2}});
    console.info('[INTERVIEW-CERT] independent-enrollment-approved');
    const approval=(await read(request,manager,workflow+'/workflow')).receipt.fingerprint;
    const activationPath='/api/hr/candidate-principal-activation/candidates/'+candidate;
    const intent=await command(request,manager,activationPath+'/provision',{proof});
    expect(intent.activation_delivery).toBe('PENDING_ENCRYPTED_OUTBOX');
    expect(await read(request,manager,workflow+'/workflow')).toMatchObject({step:'ACTIVATION',outbox_id:intent.activation_outbox_id});
    const challenge=execFileSync(process.env.BROWSER_CERT_PYTHON,['tests/e2e/candidate_activation_cert.py'],
      {input:intent.activation_outbox_id,encoding:'utf8',stdio:['pipe','pipe','pipe']});
    const applicant=await browser.newContext();
    try {
      const portalPage=await applicant.newPage();
      await portalPage.goto('/candidate-activation/'+candidate+'#token='+challenge);
      const password=randomUUID();
      await portalPage.getByLabel('Choose a password').fill(password);
      expect(new URL(portalPage.url()).hash.length).toBe(0);
      const post=async (name,action)=>{
        const response=portalPage.waitForResponse(r=>r.url().endsWith(activationPath+'/'+name));
        await portalPage.getByRole('button',{name:action}).click();
        const result=await response;
        const body=await result.json();
        expect(result.status(),name+' '+(typeof body.detail==='string'?body.detail:'')).toBe(200);
        return body;
      };
      const factor=await post('mfa-setup','Set up authenticator');
      const otp=offset=>execFileSync(process.env.BROWSER_CERT_PYTHON,['-c',
        "import sys,pyotp,time;print(pyotp.TOTP(sys.stdin.read()).at(int(time.time())+int(sys.argv[1])))",String(offset)],
        {input:factor.secret,encoding:'utf8'}).trim();
      const badCode=['000000','111111','222222','333333'].find(value=>![otp(-30),otp(0),otp(30)].includes(value));
      const bad=await request.post(activationPath+'/mfa-confirm',{data:{activation_token:challenge,
        mfa_challenge_token:factor.mfa_challenge_token,code:badCode}});
      expect(bad.status()).toBe(403);
      expect((await read(request,manager,workflow+'/workflow')).step).toBe('ACTIVATION');
      await portalPage.getByLabel('Authenticator code').fill(otp(0));
      await post('mfa-confirm','Activate account');
      await expect(portalPage.getByText(/Account activated/)).toBeVisible();
      expect((await request.post(activationPath+'/mfa-setup',{data:{activation_token:challenge,password}})).status()).toBe(404);
      await portalPage.getByRole('link',{name:/Sign in to manage/}).click();
      await portalPage.getByLabel('Application email').fill('synthetic-0@example.invalid');
      await portalPage.locator('input[type=password]').fill(password);
      await portalPage.getByRole('button',{name:'Continue securely'}).click();
      await portalPage.getByLabel('Operating capacity').selectOption('CANDIDATE');
      await portalPage.getByRole('button',{name:'Continue to MFA'}).click();
      await portalPage.locator('#mfa-code').fill(otp(30));
      const authResult=portalPage.waitForResponse(r=>r.url().endsWith('/auth/global/verify-mfa'));
      await portalPage.locator('button[type=submit]').click();
      const session=await authResult;
      expect(session.status()).toBe(200);
      const person=await session.json();
      expect((await read(request,person,'/api/auth/workspace-bootstrap')).workspace).toMatchObject({
        businessRole:'CANDIDATE',workspaceId:'CANDIDATE_PORTAL',legalPermissions:[]});
      await expect.poll(()=>portalPage.evaluate(()=>Boolean(localStorage.getItem('wilsy_auth_token')))).toBe(true);
      expect((await read(request,person,consentPath)).status).toBe('NOT_GRANTED');
      expect((await request.get(portal,{headers:headersFor(person)})).status()).toBe(403);
      expect((await request.get(consentPath,{headers:{...headersFor(person),'X-Tenant-ID':state.foreign_tenant_id}})).status()).toBe(403);
      const plan=await read(request,person,'/api/legal-acceptance/status');
      for(const doc of plan.documents.filter(d=>!d.accepted)){
        await command(request,person,'/api/legal-acceptance/accept',{document_id:doc.documentId,
          document_version:doc.version,document_sha3_512:doc.sha3_512,locale:doc.locale||'en-ZA',
          acceptance_method:doc.agreementType==='INSTITUTIONAL_CHARTER'?'ACKNOWLEDGEMENT':'ACCEPTANCE'});
      }
      expect((await read(request,person,'/api/legal-acceptance/status')).status).toBe('COMPLETE');
      await portalPage.goto('/candidate-portal/interviews');
      const consent=portalPage.getByRole('button',{name:'Save my interview contact consent'});
      await expect(consent).toBeDisabled();
      await portalPage.getByLabel('I agree to interview scheduling contact').check();
      await consent.click();
      await expect(portalPage.getByText('Interview notice consent active')).toBeVisible();
      expect((await read(request,person,consentPath)).status).toBe('OPTED_IN');
      expect(await read(request,manager,interviewRoute+'/invitation-readiness')).toMatchObject({status:'READY',can_queue:true});
      expect((await read(request,manager,interviewRoute+'/invitations')).status).toBe('NOT_QUEUED');
      await portalPage.getByLabel('Interview contact consent').screenshot({path:path.join(evidenceDirectory,'candidate-consent.png')});
      console.info('[INTERVIEW-CERT] candidate-mfa-consent');
    }finally{await applicant.close();}
    // Move the midnight layout fixture to an in-session controlled window via EOS.
    const clock = Date.now();
    interview = await command(request,manager,interviewRoute+'/transition',{
      expected_revision:interview.revision,target_status:'SCHEDULED',
      reason_code:'Reschedule the disposable simulation into the current panel window.',
      replacement_booking:{...interview.booking, starts_at:new Date(clock-60000).toISOString(),
        ends_at:new Date(clock+89*60000).toISOString()},
    },200);
    expect(Date.parse(interview.booking.starts_at)).toBeLessThanOrEqual(Date.now());
    expect(Date.parse(interview.booking.ends_at)).toBeGreaterThan(Date.now());
    for (const status of ['CONFIRMED', 'IN_PROGRESS']) {
      interview = await command(request, manager, interviewRoute + '/transition', { expected_revision: interview.revision, target_status: status, reason_code: 'Synthetic execution certificate; no candidate attendance claim.' }, 200);
      expect((await read(request, manager, interviewRoute)).status).toBe(status);
    }
    await command(request, manager, interviewRoute + '/transition', { expected_revision: interview.revision, target_status: 'COMPLETED', reason_code: 'Missing panel scorecards must deny completion.' }, 409);
    const document = custody[0];
    expect(document?.content_digest_sha3_512).toMatch(/^[a-f0-9]{128}$/);
    const attendancePath = interviewRoute + '/panel-attendance';
    for (const reviewer of [manager,peer]) {
      const confirmed = await command(request,reviewer,attendancePath,{
        expected_interview_revision:interview.revision,status:'CONFIRMED',
        reason_code:'Authenticated disposable panel participant joins the simulation.'},200);
      const attended = await command(request,reviewer,attendancePath,{
        expected_interview_revision:interview.revision,expected_attendance_revision:confirmed.revision,
        status:'ATTENDED',reason_code:'Self-acknowledged participation in this disposable panel exercise.'},200);
      expect(attended.principal_id).toBe(reviewer.principal_id);
      expect((await read(request,reviewer,attendancePath)).items).toContainEqual(attended);
    }
    const scorecards = [];
    for (const reviewer of [manager, peer]) {
      const scorecard = await command(request, reviewer, interviewRoute + '/round-scorecards', {
        expected_candidate_revision: current.revision, expected_interview_revision: interview.revision,
        plan_id: approved.plan_id, scores: Object.fromEntries(criteria.map(row => [row.code, 4])),
        evidence_reference: 'candidate-evidence://' + document.evidence_id + '/' + document.evidence_version_id,
        evidence_fingerprint: document.content_digest_sha3_512,
      });
      const persisted = await read(request, reviewer, '/api/hr/hiring/candidates/' + candidate + '/interview-round-scorecards/' + scorecard.scorecard_id);
      expect(persisted).toEqual(scorecard);
      scorecards.push(scorecard);
      await command(request, reviewer, interviewRoute + '/recommendations', { scorecard_id: scorecard.scorecard_id, recommendation: 'ADVANCE', reason_code: 'Synthetic scored competency evidence supports further review.' });
    }
    const completed = await command(request, manager, interviewRoute + '/transition', { expected_revision: interview.revision, target_status: 'COMPLETED', reason_code: 'Both synthetic panel scorecards and recommendations independently read back.' }, 200);
    console.info('[INTERVIEW-CERT] interview-completed');
    expect(completed.status).toBe('COMPLETED');
    const next = await command(request, manager, '/api/hr/hiring/candidates/' + candidate + '/transition', {
      expected_revision: current.revision, target_stage: 'REFERENCE_CHECK', reason: 'Completed synthetic interview and panel evidence permit separate reference review.',
      evidence_reference: 'candidate-evidence://' + document.evidence_id + '/' + document.evidence_version_id, evidence_fingerprint: document.content_digest_sha3_512,
    }, 200);
    const selection = await command(request, director, interviewRoute + '/selection', { expected_candidate_revision: next.revision, decision: 'APPROVE', reason_code: 'Independent Director confirms both synthetic panel recommendations.' });
    expect(await read(request, director, interviewRoute + '/selection')).toEqual(selection);
    const after = await read(request, director, '/api/hr/hiring/candidates/' + candidate);
    expect(after.stage).toBe('REFERENCE_CHECK');
    expect(await read(request, director, planRoute)).toEqual(approved);
    const selected = await command(request,manager,'/api/hr/hiring/candidates/'+candidate+'/transition',{
      expected_revision:after.revision,target_stage:'SELECTED',reason:'Independent decision and synthetic reference review complete.',
      evidence_reference:'candidate-evidence://'+document.evidence_id+'/'+document.evidence_version_id,
      evidence_fingerprint:document.content_digest_sha3_512},200);
    expect(selected.stage).toBe('SELECTED');
    const role = (await read(request,manager,'/api/hr/headcount-requisitions')).items.find(item=>item.requisition_id===rid);
    expect(role.status).toBe('APPROVED');
    const offer = await command(request,manager,'/api/hr/hiring/offers',{
      offer_id:'OFF-'+randomUUID().replaceAll('-','').toUpperCase(),candidate_id:candidate,requisition_id:rid,
      position_title:role.position_title,employment_type:role.employment_type,work_location:role.work_location,
      currency:'ZAR',gross_compensation_minor:3500000,pay_frequency:'MONTHLY',
      start_date:new Date(clock+30*86400000).toISOString().slice(0,10),expires_at:new Date(clock+7*86400000).toISOString()});
    expect(offer.status).toBe('DRAFT');
    expect(await read(request,manager,'/api/hr/hiring/offers/'+offer.offer_id)).toMatchObject({...offer,delivery_state:'NOT_QUEUED'});
    evidence.readback = { approval,interview_id:completed.interview_id,offer_id:offer.offer_id,panel_attendance:2, offer_status:offer.status, plan_revision: approved.revision, interview_revision: completed.revision,
      interview_status: completed.status, scorecard_count: scorecards.length, decision: selection.decision,
      candidate_stage: selected.stage, independent_selector: selection.selector_principal_id === director.principal_id };
    const serialized = JSON.stringify(evidence, null, 2);
    fs.writeFileSync(path.join(evidenceDirectory, 'interview-approval-execution.json'), serialized, { mode: 0o600 });
    fs.writeFileSync(path.join(evidenceDirectory, 'interview-approval-execution.sha3-512'), createHash('sha3-512').update(serialized).digest('hex'), { mode: 0o600 });
  } finally {
    await managerBrowser.context.close();
    await directorBrowser.context.close();
  }
});

/* ARTIFACT: interview-approval-next-action.browser.spec.js
 * VERSION: v1.5.0-PERSISTED-INTERVIEW-JOURNEY
 * AUTHORITY BOUNDARY: Authenticated disposable test commands; no live attendance claims.
 * TENANT POSTURE: One disposable UUID tenant; foreign and canonical scopes denied.
 * FAIL-CLOSED POSTURE: Source denial, incomplete panels and stale revisions fail.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
