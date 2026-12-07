/**
 * TITLE: WILSY OS HR21 Task-First Interview Scheduling Regression Certificate
 * VERSION: v1.6.0-STATUS-TRUTH-CONTRACT
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.6.0-STATUS-TRUTH-CONTRACT locks readable disabled Save and inline future/start/end duration checks without relying on native form validation alone.
 * CHANGELOG: v1.6.0-STATUS-TRUTH-CONTRACT guards real draft saving without meeting or multi-person panel guesses and verifies recoverable named reviewer errors.
 * CHANGELOG: v1.6.0-STATUS-TRUTH-CONTRACT asserts current named reviewer options, non-disclosing UI and persistent exact ID booking payload.
 * CHANGELOG: v1.6.0-STATUS-TRUTH-CONTRACT checks type-to-EOS payload binding, visible type-dependent guidance, verified reviewer-name display and fail-closed panel booking without a named eligibility source.
 * ABSOLUTE CANONICAL PATH: client/src/__tests__/components/InterviewScheduleFirstContract.test.js
 * CHANGELOG: v1.6.0-STATUS-TRUTH-CONTRACT guards the single-column active interview form, compact approved assessment and sticky footer action; preserves authorized EOS draft transitions.
 * HISTORICAL CHANGELOG: v1.0.0-SCHEDULE-FIRST-READABLE-SAVE guards approved-plan action priority,
 *          task-first scheduling fields, exact EOS draft readback and high-contrast save.
 * AUTHORITY BOUNDARY: Source-contract tests do not authorize booking or simulate provider delivery.
 * TENANT BOUNDARY: No tenant data, candidate identity or approval is invented.
 * These source-contract assertions complement (do not replace) authenticated
 * browser, EOS approval, calendar and Mongo readback integration tests.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

const source = filename => readFileSync(new URL('../../components/hr/' + filename, import.meta.url), 'utf8');
const operations = source('HrInterviewOperationsWorkspace.jsx');
const standards = source('HrInterviewPlanWorkbench.jsx');
const dashboard = source('HrDashboard.jsx');

describe('HR interview scheduling is task-first and readable', () => {
  it('does not offer assessment preparation when the role has an approved plan', () => {
    expect(standards).toContain("submittedPlans.length===0&&approvedPlans.length===0");
    expect(standards).toContain("Prepare assessment plan");
  });
  it('keeps standards administration secondary to actual candidate scheduling', () => {
    expect(dashboard).toContain('data-testid="interview-standards-disclosure"');
    expect(dashboard).toContain('<summary');
    expect(dashboard).toContain('<HrInterviewPlanWorkbench');
    expect(dashboard).toContain("get('standards')==='1'");
    expect(dashboard).toContain("get('planId')");
    expect(dashboard).toContain("'&standards=1'");
    expect(dashboard).not.toContain('<details open data-testid="interview-standards-disclosure"');
  });
  it('presents date/time and meeting work before frozen scoring context', () => {
    const timing = operations.indexOf('aria-label="Interview format and timing"');
    const meeting = operations.indexOf('aria-label="Location and panel"');
    const assessment = operations.indexOf('aria-label="Assessment standard"');
    expect(timing).toBeGreaterThan(-1);
    expect(meeting).toBeGreaterThan(timing);
    expect(assessment).toBeGreaterThan(meeting);
    expect(operations).toContain('ref={startTimeRef}');
    expect(operations).toContain('scrollIntoView?.(');
    expect(operations).toContain('<details className="wilsyInterviewCompetencies">');
  });
  it('makes one full-width scheduling activity without an empty assessment sidebar', () => {
    expect(operations).toContain('.wilsyInterviewSections{display:grid;grid-template-columns:minmax(0,1fr);');
    expect(operations).toContain('<h4>Choose the interview time</h4>');
    expect(operations).toContain('<h4>Confirm meeting and interviewers</h4>');
    expect(operations).toContain('wilsyInterviewSupport');
    expect(operations).toContain('plans.length===1');
    expect(operations).toContain('wilsyInterviewApprovedPlan');
    expect(operations).toContain('<h4>Approved assessment</h4>');
    expect(operations).toContain('Set an available future slot.');
  });
  it('preserves source-owned draft command and exact EOS readback', () => {
    expect(operations).toContain('hrService.createHiringInterviewSession(');
    expect(operations).toContain('hrService.getHiringInterviewSession(');
    expect(operations).toContain("proven.status !== 'DRAFT'");
    expect(operations).toContain('Meeting-provider details, invitations and candidate confirmation are separate verified actions.');
  });
  it('connects interview type to an exact EOS booking payload and type-specific guidance', () => {
    expect(operations).toContain('interview_type: form.interview_type');
    expect(operations).toContain('value={form.interview_type}');
    expect(operations).toContain('interview_type:kind');
    expect(operations).toContain('interviewTypeDescriptions[form.interview_type]');
    expect(operations).toContain("form.interview_type === 'PANEL'");
    expect(operations).toContain('panelCount>=2');
  });
  it('does not expose principal IDs to HR schedulers and fails closed without verified named panel membership', () => {
    expect(dashboard).toContain('reviewerName={resolveOperatorName(authUser)}');
    expect(operations).toContain('readableReviewer');
    expect(operations).not.toContain('Authorized interviewer principal IDs');
    expect(operations).toContain('!panelReady');
    expect(operations).toContain('listHiringInterviewPanelOptions');
    expect(operations).toContain('option.first_name} {option.last_name');
    expect(operations).toContain('type="checkbox"');
    expect(operations).toContain('Open People workforce directory');
    expect(operations).toContain('panel_principal_ids: panel');
  });
  it('allows unscheduled draft preservation while enforcing meeting and panel scheduling gates', () => {
    expect(operations).toContain('const booking = (requireMeeting = false)');
    expect(operations).toContain('if (requireMeeting && !form.location_reference.trim())');
    expect(operations).toContain('location_reference: form.location_reference.trim()');
    expect(operations).toContain('panelOptionsStatus');
    expect(operations).toContain("form.interview_type === 'PANEL' && requireMeeting");
    expect(operations).toContain('booking(true)');
    expect(operations).toContain('record.status===\'DRAFT\' && !record.booking?.location_reference');
    expect(operations).toContain('A verified meeting reference or physical location is required before confirming');
    expect(operations).toContain('Save the panel draft now');
    expect(operations).toContain('interviewTimeReady');
    expect(operations).toContain('durationMinutes <= 480');
    expect(operations).toContain('new Date(form.starts_at).getTime() > Date.now()');
  });
  it('opens the source-owned scheduling transition after a verified draft', () => {
    const readback = operations.indexOf("proven.status !== 'DRAFT'");
    const nextAction = operations.indexOf('setActiveId(saved.interview_id);');
    expect(nextAction).toBeGreaterThan(readback);
    expect(operations).toContain("record.status==='DRAFT'?'Schedule interview':'Manage interview'");
    expect(operations).toContain("next === 'SCHEDULED' ? 'Confirm interview schedule'");
    expect(operations).toContain('ref={nextActionRef}');
    expect(operations).toContain('No calendar invitation sent');
    expect(operations).toContain("message==='Interview draft verified in EOS.'");
  });
  it('does not fade the save text and retains explicit disabled semantics', () => {
    expect(operations).toContain('className="wilsyInterviewSave"');
    expect(operations).toContain('disabled={busy || status !== \'VERIFIED\' || !draftReady}');
    expect(operations).toContain('button:disabled {opacity:1 !important;');
    expect(operations).toContain('.wilsyInterviewSave:disabled');
    expect(operations).toContain('-webkit-text-fill-color:#334155 !important;');
    expect(operations).toContain('.wilsyInterviewSave:not(:disabled)');
    expect(operations).toContain('-webkit-text-fill-color:#ffffff !important;');
    expect(operations).toContain('position:sticky;bottom:61px;');
    expect(operations.indexOf('{formFields}', operations.indexOf('onSubmit={create}')))
      .toBeLessThan(operations.indexOf('className="wilsyInterviewSubmit"', operations.indexOf('onSubmit={create}')));
  });
});
