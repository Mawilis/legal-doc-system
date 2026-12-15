/**
 * TITLE: WILSY OS HR21 Task-First Interview Scheduling Regression Certificate
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Test exact HR interview-source authority, task-first UX and semantic status text.
 * COLLABORATION / OWNERSHIP: HR19/HR21 interview operations source, consent and onboarding test owners.
 * COMPLIANCE: AGENTS.md; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Source-only synthetic checks; no live candidate information.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 * VERSION: v1.15.0-CALENDAR-APPOINTMENT-PRESENTATION-CERT
 * CHANGELOG: v1.15.0-CALENDAR-APPOINTMENT-PRESENTATION-CERT guards calendar-tile source readback, aligned appointment facts, compact validation and edit-draft placement.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT updates obsolete banner/badge assertions to verify the actual mandated semantic foreground and separate onboarding, consent and dispatch authority; no production gate weakened.\n * HISTORICAL CHANGELOG: v1.10.0-COMPACT-INVITATION-SOURCE-CONTRACT checks a restrained status stripe, accessible compact source label and 36px primary action instead of the former oversized amber presentation card.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT prohibits duplicate static invitation warning and requires consent-gated invitation child state, amber until queued, purple pending, independently verified green delivery.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT enforces separate EOS scheduled and unverified invitation labels, with provider and own attendance in secondary expandable evidence sections.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT prevents false-green undelivered invitations, checks exception priority, pending action colors and scoped contrast overrides while retaining exact EOS authority.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT locks readable disabled Save and inline future/start/end duration checks without relying on native form validation alone.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT guards real draft saving without meeting or multi-person panel guesses and verifies recoverable named reviewer errors.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT asserts current named reviewer options, non-disclosing UI and persistent exact ID booking payload.
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT checks type-to-EOS payload binding, visible type-dependent guidance, verified reviewer-name display and fail-closed panel booking without a named eligibility source.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/InterviewScheduleFirstContract.test.js
 * CHANGELOG: v1.12.0-FOCUSED-INTERVIEW-COMPACTNESS-CERT guards the single-column active interview form, compact approved assessment and sticky footer action; preserves authorized EOS draft transitions.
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
const invitation = source('HrInterviewInvitationStatus.jsx');
const calendar = source('HrInterviewCalendarStatus.jsx');
const attendance = source('HrInterviewPanelAttendance.jsx');

describe('HR interview source-driven status priority and readable colors', () => {
  it('makes the scheduled interview a next-action surface without implying delivery', () => {
    expect(operations).not.toContain('data-testid="interview-next-action"');
    expect(operations).not.toContain('Next action · Review candidate invitation and consent');
    expect(operations).toContain('<HrInterviewInvitationStatus');
    expect(invitation).toContain('const showQueue=notQueued;');
    expect(invitation).toContain("data-wilsy-interview-invitation-tone");
    expect(invitation).toContain("const tone=errorState?'danger'");
    expect(operations).toContain('Scheduled in EOS');
    expect(operations).not.toContain('Invitation · see live source status');
    expect(invitation).toContain('Candidate portal access not established');
    expect(invitation).toContain('Request portal access setup');
    expect(operations).toContain('interview-calendar-support');
    expect(operations).toContain('interview-panel-support');
    expect(operations).toContain('EOS source reference and revision');
    expect(operations).not.toContain('Action required · Send and verify the candidate invitation');
  });
  it('only turns candidate invitation green after genuine recipient delivery', () => {
    expect(invitation).toContain("['RECIPIENT_DELIVERED','CANDIDATE_CONFIRMED']");
    expect(invitation).toContain("['DELIVERY_FAILED','RECONCILIATION_REQUIRED','CANCELLED',");
    expect(invitation).toContain("data-wilsy-interview-invitation-tone=");
    expect(invitation).not.toContain("borderLeft:'4px solid '+invitationTone.border");
    expect(invitation).toContain('data-wilsy-status-family={tone}');
    expect(invitation).toContain("minHeight:36,fontSize:12");
    expect(invitation).toContain("aria-label=\"Current invitation source status\"");
    expect(invitation).toContain("onClick={()=>void queue()}");
  });
  it('shows calendar absence as pending and errors ahead of earlier verified jobs', () => {
    expect(calendar).toContain('const calendarTone=calendarException');
    expect(calendar).toContain("data-wilsy-calendar-tone=");
    expect(calendar).toContain("Calendar event not yet verified");
    expect(calendar).toContain("provider calendar invitation");
  });
  it('distinguishes own panel response, verification and exceptions', () => {
    expect(attendance).toContain("data-wilsy-panel-attendance-tone=");
    expect(attendance).toContain("['CONFIRMED','ATTENDED']");
    expect(attendance).toContain("['DECLINED','ABSENT']");
    expect(attendance).toContain("onClick={()=>void act(status)}");
  });
  it('overrides legacy global important text styles only in verified status regions', () => {
    expect(operations).toContain('[data-wilsy-status-family="attention"]');
    expect(operations).toContain('[data-wilsy-status-family="danger"]');
    expect(operations).toContain('[data-wilsy-status-family="success"]');
    expect(operations).toContain('--wilsy-status-attention-text, #92400e');
    expect(operations).toContain('--wilsy-status-danger-text, #991b1b');
    expect(operations).toContain('--wilsy-status-success-text, #166534');
  });
});

describe('HR interview scheduling is task-first and readable', () => {
  it('removes inactive hiring boards and places verified session work before optional tools', () => {
    expect(dashboard).toContain("!(hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey)");
    expect(dashboard).toContain('data-testid="focused-interview-compact-header"');
    expect(dashboard).toContain("aria-label={hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey");
    expect(operations).toContain("records.length > 0 && !expanded");
    expect(operations).toContain('data-testid="interview-secondary-tools"');
    expect(operations.indexOf("records.map(record =>")).toBeGreaterThan(-1);
    expect(operations.indexOf('data-testid="interview-secondary-tools"'))
      .toBeGreaterThan(operations.indexOf('records.map(record =>'));
    expect(operations).toContain('data-testid="interview-inline-actions"');
    expect(operations.indexOf('data-testid="interview-inline-actions"'))
      .toBeLessThan(operations.indexOf('HrInterviewInvitationStatus key='));
  });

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
    expect(operations).toContain('data-testid="interview-scheduling-context"');
    expect(operations).toContain('data-testid="interview-availability-boundary"');
    expect(operations).toContain('missing provider data is never treated as available');
    expect(operations).toContain("option.job_title || 'Authorized interviewer'");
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
    expect(operations).toContain("const needsLocation = record.status==='DRAFT'");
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
    expect(operations).toContain('calendar invitation and candidate attendance remain separate');
    expect(operations).toContain("message==='Interview draft verified in EOS.'");
    expect(operations).toContain("record.status==='DRAFT' ? 'Confirm interview schedule' : 'Conduct and assess interview'");
    expect(operations).toContain('data-testid="draft-appointment-summary"');
    expect(operations).toContain('Edit draft');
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

/* ARTIFACT: client/src/__tests__/components/InterviewScheduleFirstContract.test.js
 * VERSION: v1.15.0-CALENDAR-APPOINTMENT-PRESENTATION-CERT
 * AUTHORITY BOUNDARY: No scripted UI source check implies candidate authentication.
 * TENANT POSTURE: Candidate isolation preserved by EOS.
 * FAIL-CLOSED POSTURE: No consent/delivery inferred from scheduling.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
