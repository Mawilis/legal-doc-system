/**
 * TITLE: WILSY HR19 frozen-approved-rubric interview booking React acceptance
 * VERSION: v1.46.0-HISTORICAL-ATTENDANCE-REVIEW
 * CHANGELOG: v1.46.0-HISTORICAL-ATTENDANCE-REVIEW certifies read-only historical panel-attendance review, removal of reconciliation after downstream evidence, and a separate current-candidate interview next action.
 * CHANGELOG: v1.45.0-RECONCILIATION-BLOCKER-DETAILS certifies that a downstream-evidence 409 triggers the tenant-scoped read-only diagnostic, renders the exact blocker and source revisions, and disables duplicate reconciliation.
 * CHANGELOG: v1.45.0-RECONCILIATION-BLOCKER-DETAILS guards exact post-acknowledgement readback mismatch reporting, HTTP/EOS code retention, list-refresh failure distinction and no-duplicate-command safety.
 * CHANGELOG: v1.43.0-RECONCILIATION-ACK-READBACK-DISTINCTION guards distinct handling for a rejected EOS command versus a command receipt whose persisted readback fails, including no-retry guidance and bounded EOS code display.
 * CHANGELOG: v1.42.0-RECONCILIATION-BLOCKER-CALLOUT asserts EOS downstream-evidence blockers render as a labelled, assertive amber callout rather than unstyled ordinary status text, with success kept distinct.
 * CHANGELOG: v1.42.0-RECONCILIATION-BLOCKER-CALLOUT locks reconciliation action foreground/background contrast for enabled, disabled and hover states plus keyboard-visible focus without changing command eligibility.
 * CHANGELOG: v1.40.0-BLOCK-STALE-RESCHEDULE-ACCEPTANCE verifies stale source mismatch blocks ordinary rescheduling as well as lifecycle actions.
 * CHANGELOG: v1.39.0-REASON-GATED-SOURCE-RECONCILIATION-ACCEPTANCE verifies stale revision blocking and reason-gated reconciliation visibility.
 * CHANGELOG: v1.38.0-CURRENT-CANDIDATE-REVISION-FIXTURE supplies exact current candidate revision to interview fixtures so stale-source gates are tested accurately.
 * CHANGELOG: v1.37.0-PERSISTENT-APPOINTMENT-CERT Checks a single source-backed summary and exact creator controls.
 * HISTORICAL CHANGELOG: v1.36.0-SCHEDULED-APPOINTMENT-TIMEZONE-CERT derives both appointment time and timezone assertions from the runtime formatter rather than assuming the developer machine's local zone.
 * HISTORICAL CHANGELOG: v1.35.0-SCHEDULED-APPOINTMENT-TIMEZONE-CERT derives the appointment assertion from the runtime timezone rather than assuming the developer machine's local offset.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies Manage interview directly reveals an adjacent grouped, focusable governed-reason form before invitation/provider details, preserving disabled state and source ownership.
 * HISTORICAL CHANGELOG: v1.28.0-CANDIDATE-ACCESS-SEMANTIC-CERT tests candidate portal source state.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE asserts existing interview actions precede secondary tools and the redundant sessions header is not rendered; preserves separate create/refresh actions and authoritative source commands.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE checks retained optional controls by text within native closed details, avoiding inaccessible-name assumptions for offscreen actions.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify only approved role standard can create a candidate interview.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and HR transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE asserts a required reason, stage-aware concise copy, hidden audit prose and unchanged disabled scheduling gate, replacing obsolete verbose-copy expectations.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE tests governed candidate portal access readback and correct semantic text states, without weakening consent and provider delivery boundaries.\n * HISTORICAL CHANGELOG: v1.27.1-ASYNC-CONSENT-READINESS-ASSERTIONS waits for both independent EOS invitation status and consent-readiness responses before testing enabled queue, without skipping either authority.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE provides exact tenant/readiness mock for queue and verifies missing candidate opt-in suppresses the HR queue command before HTTP 409 while preserving other interview lifecycle tests.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE aligns two stale tests with the present concise EOS QUEUED readback status and next action while retaining the pending-not-delivered invariant.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE asserts a small primary action, concise status and human-readable consent blocker without weakening source and authorization tests.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE tests separate exact-revision NOT_QUEUED and QUEUED readbacks without timing-sensitive rerender or invented delivery evidence.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE confirms the redundant parent warning is removed, unqueued remains amber, independently read queued becomes purple without delivery claims, and missing candidate opt-in is explained rather than bypassed.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE locks queue-button white-on-navy enabled and slate-on-pale disabled text, scoped against global CSS overrides without bypassing current-principal source authorization.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE imports within for calendar disclosure assertions and supplies scoped invitation and attendance readback/command mocks, preventing false failures and unhandled React exceptions without changing production source.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE requires two independently truthful status badges, foregrounded invitation action and collapsed secondary calendar/panel readbacks; calendar tests explicitly open supporting details.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE asserts current actual scheduling CTA receives scoped high-contrast white enabled / slate disabled CSS despite the global shell text override.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE mounts an existing EOS Draft, confirms missing meeting and reason are visible beside disabled schedule, focuses missing location, then enables confirmation only when truthful requirements are supplied.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE aligns assertions with the accessible verified-DRAFT status and unchanged no-invitation boundary without treating a draft as scheduled.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE mounts the verified draft action and asserts accessible reason explanation, contextual example and no premature scheduling action.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies success uses accessible green border and explicit saved-vs-scheduled/invitation semantics only after exact source readback.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE mounts the production-shaped EOS 422 details array and asserts precise stale server schema feedback at Save, preserving date and no invented receipt.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE includes booking dates, panel and approved rubric in the verified mock receipt rather than inventing a source row with no booking payload.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies wall-clock time becomes timezone-aware UTC ISO, EOS source 503 is surfaced beside Save and entered values survive refusal.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies save errors are shown adjacent to submit, datetime fields survive validation refusal, and exact-child readback completes without dependence on stale index pages.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE checks missing backend route diagnosis and current-panel retry, independently of unscheduled draft creation.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE confirms that incomplete panel scheduling intent persists as DRAFT without guessing identity, while the actual schedule transition is independently gated by EOS.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE tests real EOS drafts without fabricated meeting links and updated user-facing labels. Panel booking still requires independently current eligibility.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE fixes the stale-empty mocked EOS listing after successful draft creation and requires the actual next scheduling reason/disabled confirmation to render; no fabricated lifecycle transition.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies exact IAM-named reviewer checkbox selection reaches the source-owned booking payload, while no eligible directory member prevents panel creation.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE confirms the selected technical type reaches the real EOS booking command, approved plan stays linked, and panel drafts fail closed without authorized named reviewers.
 * CHANGELOG: v1.31.0-CONTEXTUAL-COPY-ACCEPTANCE verifies one approved plan is automatically selected, absence blocks booking and the HR source command preserves exact plan fingerprint.\n * HISTORICAL CHANGELOG: v1.6.0-HR21-VERIFIED-PROVIDER-STATE-UX-CERT verifies authoritative provider readback is distinct from invitation and RSVP claims; verifies source denial remains visible.
 * HISTORICAL CHANGELOG: v1.5.0-HR21-CALENDAR-STATUS-READBACK-CERT keeps frozen booking tests aligned with the authorized calendar status source, never equating event custody with invitation or RSVP.
 * HISTORICAL CHANGELOG: v1.4.0-HR21-INVITATION-STATUS-TRUTH-CERT blocks reintroduced gold invitations and requires queued/provider/delivery/RSVP source-truth status separation.\n * HISTORICAL CHANGELOG: v1.3.0-HR21-ACTIONABLE-PANEL-COLLISION-ACCEPTANCE certifies collision denial copy, red failure semantics and no invented provider/candidate confirmation.\n * HISTORICAL CHANGELOG: v1.2.0-HR20-ACTION-FIRST-STANDARDS-ACCEPTANCE certifies an absent approved plan shows actionable approval first and no unsaveable booking form.
 * HISTORICAL CHANGELOG: v1.1.1-HR20-APPROVED-PLAN-ACCESSIBLE-LABEL matches the accessible approved-plan label with its inline explanatory help when no plan exists, preserving denial.
 * HISTORICAL CHANGELOG: v1.1.0-HR20-ZERO-SESSION-SCHEDULER-ACCEPTANCE certifies the first-session scheduler auto-opens from the real empty register while approved plans and absent-plan denial remain mandatory.
 * HISTORICAL CHANGELOG: v1.0.1-HR19-TIMEZONE-LABEL-ACCEPTANCE matches explicit local timezone labels instead of assuming unlabeled dates.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-IMMUTABLE-BOOKING-PLAN-RENDER exercises role plan
 * selection, source receipt, no-plans denial and no fabricated booking.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic candidate/reviewer IDs, no PII.
 * TENANT BOUNDARY: Exact principal, tenant and candidate stage scoped page.
 * AUTHORITY BOUNDARY: UI never approves a scoring plan or assigns IAM grants.
 * FINANCIAL AUTHORITY BOUNDARY: No compensation, finance or employment actions.
 */
import React from 'react';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe,it,beforeEach,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor,within} from '@testing-library/react';
import HrInterviewOperationsWorkspace,{describeInterviewSchedulingFailure} from '../../components/hr/HrInterviewOperationsWorkspace.jsx';
import HrInterviewInvitationStatus from '../../components/hr/HrInterviewInvitationStatus.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewSessions:vi.fn(),
  getHiringInterviewCalendarEvents:vi.fn(),
  getHiringInterviewInvitation:vi.fn(),
  getHiringInterviewInvitationReadiness:vi.fn(),
  getHiringCandidatePortalAccess:vi.fn(),
  getHiringCandidateEnrollment:vi.fn(),
  requestHiringCandidatePortalAccess:vi.fn(),
  queueHiringInterviewInvitation:vi.fn(),
  getHiringInterviewPanelAttendance:vi.fn(),
  acknowledgeHiringInterviewPanelAttendance:vi.fn(),
  getHiringInterviewPlans:vi.fn(),
  listHiringInterviewPanelOptions:vi.fn(),
  createHiringInterviewSession:vi.fn(),
  getHiringInterviewSession:vi.fn(),
  getHiringInterviewReconciliationDiagnostics:vi.fn(),
  transitionHiringInterviewSession:vi.fn(),
  reconcileHiringInterviewCandidateSource:vi.fn(),
}));

const candidate={candidate_id:'CND-A',requisition_id:'REQ-A',
  stage:'INTERVIEW',revision:3};
const tenant='TENANT-A';
const plan={tenant_id:tenant,requisition_id:'REQ-A',status:'APPROVED',
  plan_id:'IAP-'+'B'.repeat(32),rubric_fingerprint:'a'.repeat(128),
  plan_version:1,criteria:[
    'role_competence','problem_solving','communication','professional_conduct',
  ].map(code=>({code})),
};
const id='IVS-'+'A'.repeat(32);
const sourceRecord={tenant_id:tenant,candidate_id:'CND-A',candidate_revision:3,created_by_principal_id:'manager-A',
  interview_id:id,revision:1,status:'DRAFT',booking:{
    interview_type:'STRUCTURED',channel:'VIDEO',
    location_reference:'',starts_at:'2027-01-10T09:00:00+00:00',
    ends_at:'2027-01-10T10:00:00+00:00',
    panel_principal_ids:['manager-A'],
    competency_codes:plan.criteria.map(row=>row.code),
    assessment_plan_id:plan.plan_id,
    assessment_plan_fingerprint:plan.rubric_fingerprint,
  }};
const mount=()=>render(<HrInterviewOperationsWorkspace tenantId={tenant}
  principalId="manager-A" scopeKey="TENANT-A:manager-A" candidate={candidate}/>);

const invitationSource=readFileSync(resolve(process.cwd(),
  'src/components/hr/HrInterviewInvitationStatus.jsx'),'utf8');
const interviewSource=readFileSync(resolve(process.cwd(),
  'src/components/hr/HrInterviewOperationsWorkspace.jsx'),'utf8');

describe('HR21 source-owned invitation warning resolution',()=>{
  const scheduled={
    ...sourceRecord,status:'SCHEDULED',created_by_principal_id:'manager-A',revision:2,
  };
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewInvitationReadiness.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,status:'READY',can_queue:true,
    });
    service.getHiringCandidatePortalAccess.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,request_status:'NOT_REQUESTED',
      enrollment_status:'ENROLLED',activation_delivery_status:'NOT_VERIFIED',
      activation_delivery_verified:false,can_request:false,request_id:null,
    });
    service.getHiringCandidateEnrollment.mockResolvedValue({step:'PROPOSAL',revision:0,authorized:true});
  });
  it('shows amber unqueued action and purple pending only from exact independent invitation readback',async()=>{
    service.getHiringInterviewInvitation.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,revision:0,status:'NOT_QUEUED',
    });
    const first=render(<HrInterviewInvitationStatus tenantId={tenant}
      candidateId="CND-A" principalId="manager-A" scopeKey="TENANT-A:manager-A"
      interview={scheduled}/>);
    const pendingAction=await screen.findByRole('region',{name:'Candidate interview invitation status'});
    await waitFor(()=>expect(pendingAction).toHaveAttribute('data-wilsy-interview-invitation-tone','success'));
    expect(await within(pendingAction).findByRole('button',{name:'Queue invitation'})).toBeEnabled();
    first.unmount();
    service.getHiringInterviewInvitation.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,revision:1,status:'QUEUED',invitation_id:'IVI-'+'A'.repeat(32),
    });
    render(<HrInterviewInvitationStatus tenantId={tenant}
      candidateId="CND-A" principalId="manager-A" scopeKey="TENANT-A:manager-A"
      interview={scheduled}/>);
    const pending=await screen.findByRole('region',{name:'Candidate interview invitation status'});
    await waitFor(()=>expect(pending).toHaveAttribute('data-wilsy-interview-invitation-tone','progress'));
    expect(within(pending).getByLabelText('Current invitation source status')).toHaveTextContent('Queued — dispatch pending');
    expect(within(pending).getByText('Dispatch and delivery have not been verified.')).toBeInTheDocument();
    expect(within(pending).queryByRole('button',{name:'Queue invitation'})).not.toBeInTheDocument();
    expect(within(pending).queryByText('Delivery verified')).not.toBeInTheDocument();
  });
  it('renders a compact task-first invitation surface with concise source-backed status',async()=>{
    service.getHiringInterviewInvitation.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,revision:0,status:'NOT_QUEUED',
    });
    render(<HrInterviewInvitationStatus tenantId={tenant}
      candidateId="CND-A" principalId="manager-A" scopeKey="TENANT-A:manager-A"
      interview={scheduled}/>);
    const section=await screen.findByRole('region',{name:'Candidate interview invitation status'});
    await waitFor(()=>expect(section).toHaveAttribute('data-wilsy-interview-invitation-tone','success'));
    expect(within(section).getByText('Candidate invitation')).toBeInTheDocument();
    expect(within(section).getByLabelText('Current invitation source status')).toHaveTextContent('Contact consent verified');
    const action=await within(section).findByRole('button',{name:'Queue invitation'});
    expect(action).toHaveStyle({minHeight:'36px',fontSize:'12px'});
    expect(within(section).getByRole('button',{name:'Refresh status'})).toBeInTheDocument();
    expect(within(section).getByText('Consent and delivery evidence')).toBeInTheDocument();
    expect(within(section).queryByText(/Action required/)).not.toBeInTheDocument();
  });

  it('blocks HR queue before a POST when EOS says candidate contact consent is missing',async()=>{
    service.getHiringInterviewInvitation.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,status:'NOT_QUEUED',
    });
    service.getHiringInterviewInvitationReadiness.mockResolvedValueOnce({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,status:'CANDIDATE_CONSENT_REQUIRED',can_queue:false,
    });
    render(<HrInterviewInvitationStatus tenantId={tenant}
      candidateId="CND-A" principalId="manager-A" scopeKey="TENANT-A:manager-A"
      interview={scheduled}/>);
    const source=await screen.findByRole('region',{name:'Candidate interview invitation status'});
    expect(await within(source).findByText('Candidate consent required'))
      .toBeInTheDocument();
    expect(within(source).getByRole('button',{name:/Queue invitation unavailable/}))
      .toBeDisabled();
    expect(within(source).getByText('Candidate enrollment verified'))
      .toHaveAttribute('data-wilsy-status-family','success');
    expect(within(source).getByText('Candidate must opt in through their verified portal access.'))
      .toHaveAttribute('data-wilsy-status-family','attention');
    expect(service.queueHiringInterviewInvitation).not.toHaveBeenCalled();
  });

  it('reports real consent and enrollment blockers without claiming queue success',async()=>{
    service.getHiringInterviewInvitation.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,revision:0,status:'NOT_QUEUED',
    });
    service.queueHiringInterviewInvitation.mockRejectedValueOnce({
      response:{status:409,data:{detail:'INTERVIEW_CANDIDATE_CONTACT_CONSENT_REQUIRED'}},
    });
    render(<HrInterviewInvitationStatus tenantId={tenant}
      candidateId="CND-A" principalId="manager-A" scopeKey="TENANT-A:manager-A"
      interview={scheduled}/>);
    fireEvent.click(await screen.findByRole('button',{name:'Queue invitation'}));
    expect(await screen.findByText(/Candidate contact consent missing.*opt in independently/i)).toBeInTheDocument();
    expect(screen.getByRole('region',{name:'Candidate interview invitation status'}))
      .toHaveAttribute('data-wilsy-interview-invitation-tone','attention');
  });
});

describe('HR interview reconciliation action accessibility contract',()=>{
  it('keeps enabled, disabled, hover and keyboard-focus states readable',()=>{
    expect(interviewSource).toContain('className="wilsyInterviewReconcileAction"');
    expect(interviewSource).toContain('className="wilsyInterviewNewCurrentAction"');
    expect(interviewSource).toMatch(/wilsyInterviewNewCurrentAction:not\(:disabled\)[\s\S]*?-webkit-text-fill-color:#ffffff !important/);
    expect(interviewSource).toMatch(/\[data-wilsy-interview-scheduler\]\s+button\.wilsyInterviewReconcileAction:not\(:disabled\)[\s\S]*?-webkit-text-fill-color:#ffffff !important/);
    expect(interviewSource).toMatch(/\[data-wilsy-interview-scheduler\]\s+button\.wilsyInterviewReconcileAction:disabled[\s\S]*?-webkit-text-fill-color:#334155 !important/);
    expect(interviewSource).toMatch(/\[data-wilsy-interview-scheduler\]\s+button\.wilsyInterviewReconcileAction:not\(:disabled\):hover[\s\S]*?-webkit-text-fill-color:#ffffff !important/);
    expect(interviewSource).toMatch(/\[data-wilsy-interview-scheduler\]\s+button\.wilsyInterviewReconcileAction:focus-visible[\s\S]*?outline:3px solid #2563eb !important/);
    expect(interviewSource).toContain('disabled={busy||reconciliationBlocked||reconciliationReason.trim().length<12}');
    expect(interviewSource).toContain('data-wilsy-reconciliation-outcome="blocked"');
    expect(interviewSource).toContain('Automatic reconciliation blocked');
    expect(interviewSource).toContain('role="alert" aria-live="assertive"');
    expect(interviewSource).toContain("background:'var(--wilsy-surface-danger-subtle, #fff1f2)'");
    expect(interviewSource).toContain('data-wilsy-reconciliation-outcome="success"');
    expect(interviewSource).toContain('let commandAccepted = false;');
    expect(interviewSource).toContain('commandAccepted = true;');
    expect(interviewSource).toContain('Do not retry or submit another command.');
    expect(interviewSource).toContain('const safeCode = typeof code');
    expect(interviewSource).toContain('INTERVIEW_RECONCILIATION_CREATOR_AUTHORITY_REQUIRED');
    expect(interviewSource).toContain("mismatch.code = 'INTERVIEW_RECONCILIATION_READBACK_MISMATCH'");
    expect(interviewSource).toContain("readbackMismatches.push('CANDIDATE_REVISION')");
    expect(interviewSource).toContain("readbackMismatches.push('INTERVIEW_REVISION')");
    expect(interviewSource).toContain("readbackMismatches.push('APPOINTMENT_OR_PANEL_OR_PLAN')");
    expect(interviewSource).toContain('let readbackVerified = false;');
    expect(interviewSource).toContain('commandAccepted && readbackVerified');
    expect(interviewSource).toContain('Mismatched fields:');
    expect(interviewSource).toContain('Read the interview and reconciliation audit before proceeding.');
  });
});

describe('HR21 invitation state contrast and source truth',()=>{
  it('keeps Queue candidate invitation legible against global theme colour overrides',()=>{
    expect(invitationSource).toContain('className="wilsyInterviewQueueAction"');
    expect(invitationSource).toContain('className="wilsyInterviewQueueAction"');
    expect(invitationSource).toContain('color:#ffffff !important');
    expect(invitationSource).toContain('-webkit-text-fill-color:#ffffff !important');
    expect(invitationSource).toContain("disabled={busy||!canQueue||state!=='VERIFIED'}");
    expect(invitationSource).toContain('-webkit-text-fill-color:#334155 !important');
    expect(invitationSource).toContain('const showQueue=notQueued;');
  });

  it('rejects legacy gold and distinguishes queued, accepted, delivered and RSVP states',()=>{
    expect(invitationSource).toContain('--wilsy-status-attention-text, #92400e');
    expect(invitationSource).not.toContain('#fef3c7');
    expect(invitationSource).toContain("QUEUED:['Awaiting dispatch worker','#6b21a8']");
    expect(invitationSource).toContain("PROVIDER_ACCEPTED:['Provider accepted · Delivery pending','#6b21a8']");
    expect(invitationSource).toContain("RECIPIENT_DELIVERED:['Provider delivery receipt verified','#166534']");
    expect(invitationSource).toContain("CANDIDATE_CONFIRMED:['Candidate response verified','#166534']");
    expect(invitationSource).toContain('Dispatch and delivery have not been verified.');
    expect(invitationSource).toContain("source?.status==='QUEUED'");
  });
});

describe('HR21 actionable calendar collision and capacity error semantics',()=>{
  it('maps occupied reviewer slot to a clear next action without asserting delivery',()=>{
    for(const code of ['INTERVIEW_PANEL_SLOT_ALREADY_RESERVED',
      'INTERVIEW_PANEL_SLOT_LEGACY_CONFLICT',
      'INTERVIEW_PANEL_SLOT_CONCURRENT_RESERVATION']){
      const value=describeInterviewSchedulingFailure({response:{status:409,data:{detail:code}}});
      expect(value).toContain('overlapping WILSY interview');
      expect(value).toContain('Choose another time');
      expect(value).toContain('No appointment was changed');
    }
    expect(describeInterviewSchedulingFailure({
      response:{status:403,data:{detail:'FORBIDDEN'}},
    })).toContain('EOS denied');
    expect(describeInterviewSchedulingFailure({
      response:{status:503,data:{detail:'INTERVIEW_PANEL_SLOT_SOURCE_UNAVAILABLE'}},
    })).toContain('could not be verified');
    expect(describeInterviewSchedulingFailure({response:{status:409}})).toContain('Refresh');
  });
});

describe('HR19 frozen source-assessment booking',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[],total:0,limit:20,offset:0,hasMore:false,
    });
    service.getHiringInterviewPlans.mockResolvedValue([plan]);
    service.listHiringInterviewPanelOptions.mockResolvedValue({
      schema:'WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1', tenant_id:tenant,
      candidate_id:'CND-A',principal_id:'manager-A',items:[],limit:50,
      offset:0,has_more:false,next_offset:null,
    });
    service.getHiringInterviewCalendarEvents.mockResolvedValue({scope:'CURRENT_INTERVIEW_EVENT_JOBS',limit:20,has_more:false,items:[]});
    service.getHiringInterviewInvitationReadiness.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      interview_revision:2,status:'READY',can_queue:true,
    });
    service.getHiringInterviewInvitation.mockResolvedValue({
      invitation_id:'INV-TEST', interview_revision:1, status:'NOT_QUEUED', revision:1,
    });
    service.getHiringInterviewPanelAttendance.mockResolvedValue({
      interview_revision:1, items:[],
    });
    service.createHiringInterviewSession.mockResolvedValue(sourceRecord);
    service.getHiringInterviewSession.mockResolvedValue(sourceRecord);
  });

  it('sends the exact approved plan ID and immutable digest in a real booking command',async()=>{
    mount();
    expect(await screen.findByRole('button',{name:'Close scheduler'})).toBeInTheDocument();
    expect(screen.getByText(/Approved standard · Version 1 · Source verified/)).toBeInTheDocument();
    expect(screen.queryByLabelText(/^EOS-approved interview assessment plan/)).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/^Start ·/),{
      target:{value:'2027-01-10T09:00'},
    });
    fireEvent.change(screen.getByLabelText(/^End ·/),{
      target:{value:'2027-01-10T10:00'},
    });
    fireEvent.change(screen.getByLabelText(/Video meeting reference/),{
      target:{value:'approved-location-ref'},
    });
    // The EOS list is a separate authoritative read: after a verified create,
    // it must include the new child for the next-action editor to mount.
    // Keeping the original empty-list mock here concealed a stale projection.
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{...sourceRecord,booking:{
        interview_type:'STRUCTURED', channel:'VIDEO',
        starts_at:'2027-01-10T09:00:00Z',ends_at:'2027-01-10T10:00:00Z',
        location_reference:'approved-location-ref',
        panel_principal_ids:['manager-A'],
        competency_codes:plan.criteria.map(row=>row.code),
        assessment_plan_id:plan.plan_id,
        assessment_plan_fingerprint:plan.rubric_fingerprint,
      }}],total:1,limit:20,offset:0,hasMore:false,
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalledWith(
      'CND-A',expect.objectContaining({
        requisition_id:'REQ-A',expected_candidate_revision:3,
        booking:expect.objectContaining({
          assessment_plan_id:plan.plan_id,
          assessment_plan_fingerprint:plan.rubric_fingerprint,
          panel_principal_ids:['manager-A'],
          competency_codes:plan.criteria.map(row=>row.code),
        }),
      }),tenant,expect.any(String),
    ));
    await screen.findByRole('status',{name:'Interview draft saved successfully'});
    expect(await screen.findByLabelText('Action reason')).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Confirm interview schedule'})).toBeDisabled();
  });

  it('serializes browser-local interview datetime inputs as UTC instants without changing the selected appointment',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    const start='2027-01-10T09:00';
    const end='2027-01-10T10:00';
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:start}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:end}});
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalled());
    const booking=service.createHiringInterviewSession.mock.calls[0][1].booking;
    expect(booking.starts_at).toBe(new Date(start).toISOString());
    expect(booking.ends_at).toBe(new Date(end).toISOString());
    expect(new Date(booking.ends_at).getTime()-new Date(booking.starts_at).getTime())
      .toBe(60*60*1000);
    expect(booking.starts_at).toMatch(/Z$/);
  });

  it('reports response-based EOS error codes beside Save even when the server returns no field errors',async()=>{
    service.createHiringInterviewSession.mockRejectedValueOnce({
      response:{status:503,data:{detail:'INTERVIEW_TRANSACTION_UNAVAILABLE'}}
    });
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    const error=await screen.findByTestId('interview-save-error');
    expect(error).toHaveTextContent(/Interview service unavailable/);
    expect(screen.getByLabelText(/^Start ·/)).toHaveValue('2027-01-10T09:00');
  });

  it('recognizes the real EOS validation envelope for obsolete Python booking schema',async()=>{
    service.createHiringInterviewSession.mockRejectedValueOnce({response:{
      status:422,data:{
        success:false,error_code:'VALIDATION_ERROR',
        message:'Request parameter or body validation failed.',
        details:[{field:'body.booking.location_reference',
          message:'Extra inputs are not permitted',code:'extra_forbidden'}],
      },
    }});
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{
      target:{value:'2027-01-10T09:00'},
    });
    fireEvent.change(screen.getByLabelText(/^End ·/),{
      target:{value:'2027-01-10T10:00'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    const error=await screen.findByTestId('interview-save-error');
    expect(error).toHaveTextContent(/Running Python EOS schema is out of date/);
    expect(error).toHaveTextContent(/booking.location_reference/);
    expect(error).toHaveTextContent(/extra_forbidden/);
    expect(error).toHaveTextContent(/Restart the synced EOS process/);
    expect(screen.getByLabelText(/^Start ·/)).toHaveValue('2027-01-10T09:00');
    expect(screen.getByLabelText(/^End ·/)).toHaveValue('2027-01-10T10:00');
    expect(service.getHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('shows HTTP and field-validation failures directly beside Save without losing interview dates',async()=>{
    service.createHiringInterviewSession.mockRejectedValueOnce({
      response:{status:422,data:{detail:[{
        loc:['body','booking','starts_at'],type:'datetime_parsing',
      }]}}
    });
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{
      target:{value:'2027-01-10T09:00'},
    });
    fireEvent.change(screen.getByLabelText(/^End ·/),{
      target:{value:'2027-01-10T10:00'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    const inline=await screen.findByTestId('interview-save-error');
    expect(inline).toHaveTextContent(/rejected the interview date\/time values/);
    expect(inline).toHaveTextContent(/HTTP 422/);
    expect(screen.getByLabelText(/^Start ·/)).toHaveValue('2027-01-10T09:00');
    expect(screen.getByLabelText(/^End ·/)).toHaveValue('2027-01-10T10:00');
    expect(screen.getByRole('button',{name:'Save interview draft'})).toBeEnabled();
    expect(service.getHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('uses accessible white-on-blue schedule text when enabled and dark-on-pale when disabled',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[sourceRecord],total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    fireEvent.click(await screen.findByRole('button',{name:'Schedule interview'}));
    const schedule=screen.getByRole('button',{name:'Confirm interview schedule'});
    expect(schedule).toHaveClass('wilsyInterviewScheduleAction');
    expect(schedule).toBeDisabled();
    fireEvent.change(screen.getByRole('textbox',{name:'Meeting location or provider reference'}),{
      target:{value:'Approved private meeting room'},
    });
    fireEvent.change(screen.getByRole('textbox',{name:'Action reason'}),{
      target:{value:'Meeting and approved assessment independently confirmed.'},
    });
    expect(schedule).toBeEnabled();
    expect(schedule).toHaveClass('wilsyInterviewScheduleAction');
    const css=[...document.querySelectorAll('style')].map(node=>node.textContent||'').join('\n');
    expect(css).toContain('button.wilsyInterviewScheduleAction:not(:disabled)');
    expect(css).toMatch(/button\.wilsyInterviewScheduleAction:not\(:disabled\)[\s\S]*?-webkit-text-fill-color:#ffffff !important/);
    expect(css).toMatch(/button\.wilsyInterviewScheduleAction:disabled[\s\S]*?-webkit-text-fill-color:#334155 !important/);
  });

  it('explains exactly why the existing Draft cannot be scheduled and enables confirmation only after required inputs',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[sourceRecord],total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    const open=await screen.findByRole('button',{name:'Schedule interview'});
    fireEvent.click(open);
    const blocked=await screen.findByRole('status',{name:'Scheduling prerequisites'});
    expect(blocked).toHaveTextContent('Outstanding scheduling confirmation');
    expect(blocked).toHaveTextContent('Enter an approved physical location');
    expect(blocked).toHaveTextContent('Enter a truthful reason');
    const confirm=screen.getByRole('button',{name:'Confirm interview schedule'});
    expect(confirm).toBeDisabled();
    expect(confirm).toHaveAttribute('aria-describedby','wilsy-interview-schedule-disabled-help');
    fireEvent.click(screen.getByRole('button',{name:'Enter meeting details'}));
    const location=screen.getByRole('textbox',{name:'Meeting location or provider reference'});
    expect(location).toHaveFocus();
    fireEvent.change(location,{target:{value:'Approved on-site interview room'}});
    expect(confirm).toBeDisabled();
    fireEvent.change(screen.getByRole('textbox',{name:'Action reason'}),{
      target:{value:'Approved assessment and meeting arrangements have been independently confirmed.'},
    });
    expect(screen.queryByRole('status',{name:'Scheduling prerequisites'})).not.toBeInTheDocument();
    expect(confirm).toBeEnabled();
    expect(screen.getByText(/Scheduling details are complete/)).toBeInTheDocument();
    expect(service.transitionHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('keeps the required governed reason with concise draft-specific guidance',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    const reason=await screen.findByRole('textbox',{name:'Action reason'});
    expect(reason).toBeRequired();
    expect(reason).toHaveAttribute('maxLength','120');
    expect(reason).toHaveAttribute('placeholder','Why is this interview ready to schedule?');
    expect(screen.getByText('Draft — confirm the appointment details.')).toBeInTheDocument();
    expect(screen.queryByText(/EOS stores your reason with the interview decision/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Approved assessment and interview arrangements confirmed/)).not.toBeInTheDocument();
    expect(screen.getByText('Interview evidence guidance')).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Confirm interview schedule'})).toBeDisabled();
  });

  it('gives exact-EOS-verified draft a prominent accessible success status without claiming scheduling',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    const success=await screen.findByRole('status',{name:'Interview draft saved successfully'});
    expect(success).toHaveTextContent('Appointment saved and verified');
    expect(success).toHaveTextContent('Not yet scheduled');
    expect(success).toHaveTextContent('calendar invitation and candidate attendance remain separate');
    expect(success).not.toHaveStyle({border:'1px solid #86b894',background:'#ecfdf3'});
    expect(screen.getAllByText('Draft').length).toBeGreaterThanOrEqual(1);
    expect(service.transitionHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('renders a saved appointment summary and only exposes location editing when requested', async()=>{
    const persisted={...sourceRecord,booking:{...sourceRecord.booking,
      interview_type:'TECHNICAL',channel:'ONSITE',location_reference:'Boardroom 2',
    }};
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[persisted],total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    fireEvent.click(await screen.findByRole('button',{name:'Schedule interview'}));
    expect(screen.getByRole('region',{name:'Confirm interview schedule'})).toBeInTheDocument();
    const summary=screen.getByTestId('draft-appointment-summary');
    expect(summary).toHaveTextContent('Appointment saved and verified');
    expect(summary).toHaveTextContent('Technical assessment');
    expect(summary).toHaveTextContent('On-site');
    expect(summary).toHaveTextContent('Boardroom 2');
    expect(summary).toHaveTextContent('60 minutes');
    expect(screen.getByTestId('appointment-calendar-tile')).toHaveClass('wilsyInterviewCalendarTile');
    expect(screen.getByTestId('appointment-calendar-tile')).toHaveTextContent('January');
    expect(screen.getByTestId('appointment-calendar-tile')).toHaveTextContent('Sunday');
    const expectedStartTime=new Intl.DateTimeFormat(undefined,{hour:'2-digit',minute:'2-digit',hourCycle:'h23'})
      .format(new Date(sourceRecord.booking.starts_at));
    expect(screen.getByTestId('appointment-time')).toHaveTextContent(expectedStartTime);
    const expectedTimeZone=Intl.DateTimeFormat().resolvedOptions().timeZone;
    expect(screen.getByTestId('appointment-timezone')).toHaveTextContent(expectedTimeZone);
    expect(screen.getByRole('button',{name:'Edit draft'})).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Enter meeting details'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Edit draft'}));
    expect(screen.getByLabelText(/^Start ·/)).toBeVisible();
    expect(screen.getByRole('button',{name:'Confirm interview schedule'})).toBeDisabled();
  });

  it('does not turn a verified exact-child save into an error because the list is stale',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{
      target:{value:'2027-01-10T09:00'},
    });
    fireEvent.change(screen.getByLabelText(/^End ·/),{
      target:{value:'2027-01-10T10:00'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    expect(await screen.findByRole('status',{name:'Interview draft saved successfully'})).toBeInTheDocument();
    expect(screen.queryByTestId('interview-save-error')).not.toBeInTheDocument();
    expect(await screen.findByLabelText('Action reason')).toBeInTheDocument();
    expect(service.getHiringInterviewSessions).toHaveBeenCalledTimes(1);
  });

  it('saves a source-backed draft without demanding a fabricated video meeting link',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    expect(screen.getByLabelText(/Video meeting reference/)).toHaveValue('');
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalledWith(
      'CND-A',expect.objectContaining({booking:expect.objectContaining({
        location_reference:'',interview_type:'STRUCTURED',
      })}),tenant,expect.any(String),
    ));
    expect(service.transitionHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('connects the interview type selection to the persisted EOS draft payload',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText('Interview type'),{target:{value:'TECHNICAL'}});
    expect(screen.getByText(/Technical assessment · use the approved role criteria/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    fireEvent.change(screen.getByLabelText(/Video meeting reference/),{
      target:{value:'approved-location-ref'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalledWith(
      'CND-A',expect.objectContaining({
        booking:expect.objectContaining({
          interview_type:'TECHNICAL',panel_principal_ids:['manager-A'],
        }),
      }),tenant,expect.any(String),
    ));
  });

  it('saves incomplete panel planning as EOS DRAFT without invented reviewers or invitation delivery',async()=>{
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText('Interview type'),{target:{value:'PANEL'}});
    expect(await screen.findByText(/No additional authorized, named reviewers on this verified page/)).toBeInTheDocument();
    expect(screen.queryByLabelText(/Authorized interviewer principal IDs/)).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    expect(screen.getByRole('button',{name:'Save interview draft'})).toBeEnabled();
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalledWith(
      'CND-A',expect.objectContaining({booking:expect.objectContaining({
        interview_type:'PANEL',panel_principal_ids:['manager-A'],location_reference:'',
      })}),tenant,expect.any(String),
    ));
    expect(service.transitionHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('distinguishes an out-of-date Python EOS endpoint and offers a real retry',async()=>{
    service.listHiringInterviewPanelOptions.mockRejectedValueOnce({response:{status:404}});
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText('Interview type'),{target:{value:'PANEL'}});
    expect(await screen.findByText(/running Python EOS server does not expose/)).toBeInTheDocument();
    const retry=screen.getByRole('button',{name:'Retry interviewer verification'});
    fireEvent.click(retry);
    await waitFor(()=>expect(service.listHiringInterviewPanelOptions).toHaveBeenCalledTimes(2));
    expect(await screen.findByText(/No additional authorized, named reviewers on this verified page/))
      .toBeInTheDocument();
  });

  it('selects a named, individually verified second reviewer without exposing principal IDs',async()=>{
    service.listHiringInterviewPanelOptions.mockResolvedValue({
      schema:'WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1',
      tenant_id:tenant,candidate_id:'CND-A',principal_id:'manager-A',
      items:[{principal_id:'manager-B',first_name:'Alex',last_name:'Taylor'}],
      limit:50,offset:0,has_more:false,next_offset:null,
    });
    mount();
    await screen.findByRole('button',{name:'Close scheduler'});
    fireEvent.change(screen.getByLabelText('Interview type'),{target:{value:'PANEL'}});
    const reviewer = await screen.findByRole('checkbox',{name:'Alex Taylor'});
    fireEvent.click(reviewer);
    expect(reviewer).toBeChecked();
    expect(screen.queryByLabelText('Authorized interviewer principal IDs')).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/^Start ·/),{target:{value:'2027-01-10T09:00'}});
    fireEvent.change(screen.getByLabelText(/^End ·/),{target:{value:'2027-01-10T10:00'}});
    fireEvent.change(screen.getByLabelText(/Video meeting reference/),{
      target:{value:'approved-location-ref'},
    });
    fireEvent.click(screen.getByRole('button',{name:'Save interview draft'}));
    await waitFor(()=>expect(service.createHiringInterviewSession).toHaveBeenCalledWith(
      'CND-A',expect.objectContaining({booking:expect.objectContaining({
        interview_type:'PANEL',panel_principal_ids:['manager-A','manager-B'],
      })}),tenant,expect.any(String),
    ));
  });

  it('prioritizes truthful scheduled, invitation and secondary source statuses',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{...sourceRecord,status:'SCHEDULED'}],total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    expect(await screen.findByText('Scheduled in EOS')).toBeVisible();
    expect(screen.queryByText('Invitation · see live source status')).not.toBeInTheDocument();
    expect(screen.queryByRole('status',{name:'Interview next action'})).not.toBeInTheDocument();
    expect(await screen.findByRole('region',{name:'Candidate interview invitation status'}))
      .toHaveAttribute('data-wilsy-interview-invitation-tone','danger');
    const calendar=screen.getByTestId('interview-calendar-support');
    expect(calendar).not.toHaveAttribute('open');
    expect(screen.getByTestId('interview-panel-support')).not.toHaveAttribute('open');
    expect(screen.getByText(/Calendar provider synchronization/)).toBeInTheDocument();
  });

  it('keeps the calendar appointment summary after scheduling and opens governed rescheduling',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{...sourceRecord,status:'SCHEDULED',revision:2}],total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    expect(await screen.findByTestId('draft-appointment-summary')).toBeInTheDocument();
    fireEvent.click(await screen.findByRole('button',{name:'Manage interview'}));
    const summary=await screen.findByTestId('draft-appointment-summary');
    expect(summary).toHaveTextContent('Scheduled in EOS');
    expect(summary).toHaveTextContent('January');
    expect(summary).toHaveTextContent('Sunday');
    const reschedule=within(summary).getByRole('button',{name:'Reschedule interview'});
    fireEvent.click(reschedule);
    expect(await screen.findByRole('button',{name:'Save reschedule'})).toBeInTheDocument();
    expect(screen.getByRole('region',{name:'Conduct and assess interview'})).toBeInTheDocument();
  });

  it('prioritizes an existing interview and collapses unused create or refresh controls',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{...sourceRecord,status:'SCHEDULED',revision:2}],
      total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    const manage=await screen.findByRole('button',{name:'Manage interview'});
    const session=manage.closest('article');
    expect(session).toBeTruthy();
    expect(screen.queryByRole('heading',{name:'Interview sessions'})).not.toBeInTheDocument();
    const secondary=screen.getByTestId('interview-secondary-tools');
    expect(secondary).not.toHaveAttribute('open');
    expect(session.compareDocumentPosition(secondary) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(within(secondary).getByText('Create interview')).toBeTruthy();
    expect(within(secondary).getByText('Refresh interviews')).toBeTruthy();
    fireEvent.click(manage);
    const task=screen.getByRole('region',{name:'Conduct and assess interview'});
    expect(manage.compareDocumentPosition(task) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(task.compareDocumentPosition(secondary) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('opens the governed reason immediately below Manage interview, not beneath invitation and calendar',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{...sourceRecord,status:'SCHEDULED',revision:2}],
      total:1,limit:20,offset:0,hasMore:false,
    });
    mount();
    const manage=await screen.findByRole('button',{name:'Manage interview'});
    expect(manage).toHaveAttribute('aria-expanded','false');
    expect(screen.queryByRole('region',{name:'Conduct and assess interview'}))
      .not.toBeInTheDocument();
    fireEvent.click(manage);
    const section=screen.getByRole('region',{name:'Conduct and assess interview'});
    const open=screen.getByRole('button',{name:'Close interview actions'});
    expect(open).toHaveAttribute('aria-expanded','true');
    expect(open).toHaveAttribute('aria-controls',section.id);
    expect(section).toHaveAttribute('data-testid','interview-inline-actions');
    expect(open.compareDocumentPosition(section) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    const invitation=await screen.findByRole('region',{name:'Candidate interview invitation status'});
    expect(section.compareDocumentPosition(invitation) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(section.compareDocumentPosition(screen.getByTestId('interview-calendar-support'))
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    const reason=within(section).getByRole('textbox',{name:'Action reason'});
    expect(reason).toHaveFocus();
    const confirm=within(section).getByRole('button',{name:'Record internal confirmation'});
    expect(confirm).toBeDisabled();
    fireEvent.change(reason,{target:{value:'Verified participant agreement through an independent lawful channel.'}});
    expect(confirm).toBeEnabled();
    expect(service.transitionHiringInterviewSession).not.toHaveBeenCalled();
    fireEvent.click(open);
    expect(screen.queryByRole('region',{name:'Conduct and assess interview'}))
      .not.toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Manage interview'}))
      .toHaveAttribute('aria-expanded','false');
    expect(screen.getByTestId('draft-appointment-summary')).toBeInTheDocument();
  });

  it('shows provider status only from verified EOS calendar event jobs',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{
        ...sourceRecord,booking:{interview_type:'STRUCTURED',channel:'VIDEO',
          starts_at:'2027-01-10T09:00:00Z',ends_at:'2027-01-10T10:00:00Z',
          panel_principal_ids:['assigned-other'],competency_codes:['role_competence']},
        status:'CONFIRMED',
      }],total:1,limit:20,offset:0,hasMore:false,
    });
    service.getHiringInterviewCalendarEvents.mockResolvedValue({
      scope:'CURRENT_INTERVIEW_EVENT_JOBS',limit:20,has_more:false,
      items:[{job_id:'JOB-A',tenant_id:tenant,interview_id:id,
        interview_revision:1,revision:3,status:'PROVIDER_VERIFIED',
        provider:'GOOGLE',provider_event_id:'EVENT-A'}],
    });
    mount();
    const support=await screen.findByTestId('interview-calendar-support');
    fireEvent.click(within(support).getByText(/Calendar provider synchronization/));
    expect(await screen.findByText('Calendar event verified')).toBeInTheDocument();
    expect(service.getHiringInterviewCalendarEvents).toHaveBeenCalledWith('CND-A',id,tenant);
    expect(screen.getByText(/Provider event verification does not establish candidate invitation delivery/))
      .toBeInTheDocument();
    expect(screen.queryByText('Candidate response verified')).not.toBeInTheDocument();
  });

  it('does not suppress EOS calendar access denials',async()=>{
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[{
        ...sourceRecord,booking:{interview_type:'STRUCTURED',channel:'VIDEO',
          starts_at:'2027-01-10T09:00:00Z',ends_at:'2027-01-10T10:00:00Z',
          panel_principal_ids:['assigned-other'],competency_codes:['role_competence']},
        status:'CONFIRMED',
      }],total:1,limit:20,offset:0,hasMore:false,
    });
    service.getHiringInterviewCalendarEvents.mockRejectedValue({response:{status:403}});
    mount();
    const support=await screen.findByTestId('interview-calendar-support');
    fireEvent.click(within(support).getByText(/Calendar provider synchronization/));
    expect(await screen.findByText(/Calendar source access denied by EOS/))
      .toBeInTheDocument();
    expect(screen.queryByText('Calendar event verified')).not.toBeInTheDocument();
  });

  it('offers approval as the first action without an unsaveable scheduler',async()=>{
    service.getHiringInterviewPlans.mockResolvedValue([]);
    const onOpenStandards=vi.fn();
    render(<HrInterviewOperationsWorkspace tenantId={tenant}
      principalId="manager-A" scopeKey="TENANT-A:manager-A"
      candidate={candidate} onOpenStandards={onOpenStandards}/>);
    await screen.findByText('Approve the interview standard before scheduling');
    expect(screen.getByRole('region',{name:'Interview booking prerequisite'})).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Save interview draft'})).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/^EOS-approved interview assessment plan/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Prepare interview standards'}));
    expect(onOpenStandards).toHaveBeenCalledTimes(1);
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('shows exact historical attendance evidence and offers a separate current-candidate interview',async()=>{
    const staleScheduled={
      ...sourceRecord,status:'SCHEDULED',revision:2,candidate_revision:3,
      booking:{
        ...sourceRecord.booking,location_reference:'approved-location-ref',
        starts_at:'2027-01-10T09:00:00Z',ends_at:'2027-01-10T10:00:00Z',
      },
    };
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[staleScheduled],total:1,limit:20,offset:0,hasMore:false,
    });
    service.reconcileHiringInterviewCandidateSource.mockRejectedValue({
      response:{status:409,data:{detail:'INTERVIEW_RECONCILIATION_DOWNSTREAM_EVIDENCE_EXISTS'}},
    });
    service.getHiringInterviewReconciliationDiagnostics.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      candidate_stage:'INTERVIEW',candidate_revision:4,
      requisition_id:'REQ-A',interview_revision:2,interview_candidate_revision:3,
      interview_status:'SCHEDULED',downstream_evidence_exists:true,
      automatic_reconciliation_allowed:false,
      blockers:[{source:'Legacy scorecards',count:1,candidate_revision:3,
        interview_revision:2,status:'SUBMITTED'}],
      attendance_records:[{reviewer_principal_id:'manager-A',status:'CONFIRMED',interview_revision:2,recorded_at:'2026-12-16T10:00:00+00:00'}],
    });
    render(<HrInterviewOperationsWorkspace tenantId={tenant}
      principalId="manager-A" scopeKey="TENANT-A:manager-A"
      candidate={{...candidate,revision:4}}/>);
    const region=await screen.findByRole('region',{
      name:'Review historical interview evidence',
    });
    expect(await within(region).findByTestId('historical-panel-attendance-review')).toHaveTextContent(/Status: CONFIRMED/);
    const attendanceStatus = within(region).getByText('CONFIRMED');
    expect(attendanceStatus).toHaveAttribute('data-wilsy-status-family', 'success');
    expect(attendanceStatus).toHaveStyle({color:'var(--wilsy-status-success-text)',WebkitTextFillColor:'var(--wilsy-status-success-text)'});
    expect(region).toHaveTextContent(/Interview revision 2/);
    expect(region).toHaveTextContent(/Recorded/);
    expect(region).toHaveTextContent(/Create a separate interview to assess candidate revision 4/);
    expect(within(region).getByTestId('new-interview-reason')).toHaveTextContent(/No historical attendance, booking, scorecard or decision evidence may be transferred/);
    expect(service.getHiringInterviewReconciliationDiagnostics).toHaveBeenCalledWith('CND-A',id,tenant);
    expect(within(region).queryByRole('button',{
      name:'Reconcile interview with current candidate',
    })).toBeNull();
    expect(service.reconcileHiringInterviewCandidateSource).not.toHaveBeenCalled();
    fireEvent.click(within(region).getByRole('button',{
      name:'Create new interview for current candidate',
    }));
    expect(await screen.findByRole('button',{name:'Close scheduler'})).toBeInTheDocument();
  });

  it('requires a reason before reconciling a scheduled revision-3 interview to current candidate revision 4',async()=>{
    const staleScheduled={
      ...sourceRecord,status:'SCHEDULED',revision:2,candidate_revision:3,
      booking:{
        ...sourceRecord.booking,location_reference:'approved-location-ref',
        starts_at:'2027-01-10T09:00:00Z',ends_at:'2027-01-10T10:00:00Z',
      },
    };
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[staleScheduled],total:1,limit:20,offset:0,hasMore:false,
    });
    service.getHiringInterviewReconciliationDiagnostics.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:id,
      candidate_stage:'INTERVIEW',candidate_revision:4,
      requisition_id:'REQ-A',interview_revision:2,interview_candidate_revision:3,
      interview_status:'SCHEDULED',downstream_evidence_exists:false,
      automatic_reconciliation_allowed:true,blockers:[],attendance_records:[],
    });
    render(<HrInterviewOperationsWorkspace tenantId={tenant}
      principalId="manager-A" scopeKey="TENANT-A:manager-A"
      candidate={{...candidate,revision:4}}/>);
    const region=await screen.findByRole('region',{
      name:'Reconcile interview with current candidate',
    });
    expect(within(region).getByText(/references candidate revision 3/)).toBeInTheDocument();
    const action=within(region).getByRole('button',{
      name:'Reconcile interview with current candidate',
    });
    expect(action).toBeDisabled();
    fireEvent.change(within(region).getByLabelText('Reason for reconciling this interview *'),{
      target:{value:'Approved profile recovery requires this scheduled interview to follow candidate revision four.'},
    });
    expect(action).toBeEnabled();
    expect(service.reconcileHiringInterviewCandidateSource).not.toHaveBeenCalled();
    expect(screen.queryByRole('button',{name:'Reschedule interview'})).not.toBeInTheDocument();
  });
});

describe('independent interview plan and register source verification',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewSessions.mockResolvedValue({
      items:[],total:0,limit:20,offset:0,hasMore:false,
    });
    service.getHiringInterviewPlans.mockResolvedValue([plan]);
    service.listHiringInterviewPanelOptions.mockResolvedValue({
      schema:'WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1',tenant_id:tenant,
      candidate_id:'CND-A',principal_id:'manager-A',items:[],
      limit:50,offset:0,has_more:false,next_offset:null,
    });
  });

  it('retains a verified interview register when the independent approved-plan source is unavailable',async()=>{
    service.getHiringInterviewPlans.mockRejectedValue({response:{status:503,data:{detail:'INTERVIEW_PLAN_TRANSACTION_UNAVAILABLE'}}});
    mount();
    expect(await screen.findByTestId('interview-plan-source-unavailable'))
      .toHaveTextContent('Approved interview plan source unavailable');
    expect(screen.getByTestId('interview-plan-source-diagnostic'))
      .toHaveTextContent('HTTP 503 · INTERVIEW_PLAN_TRANSACTION_UNAVAILABLE');
    expect(screen.queryByText('Interview register unavailable. No appointment status is inferred.'))
      .not.toBeInTheDocument();
    expect(screen.queryByText('This role has no approved scoring plan yet.'))
      .not.toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Close scheduler'})).toBeDisabled();
    expect(service.getHiringInterviewSessions).toHaveBeenCalledWith('CND-A',tenant);
    expect(service.getHiringInterviewPlans).toHaveBeenCalledWith('REQ-A',tenant);
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('retains the verified approved plan when the independent interview register is unavailable',async()=>{
    service.getHiringInterviewSessions.mockRejectedValue({response:{status:503,data:{detail:'INTERVIEW_DATABASE_UNAVAILABLE'}}});
    mount();
    expect(await screen.findByText('Interview register unavailable. No appointment status is inferred.'))
      .toBeInTheDocument();
    expect(screen.getByTestId('interview-register-source-unavailable'))
      .toHaveTextContent('HTTP 503 · INTERVIEW_DATABASE_UNAVAILABLE');
    expect(screen.queryByTestId('interview-plan-source-unavailable'))
      .not.toBeInTheDocument();
    expect(screen.queryByText('This role has no approved scoring plan yet.'))
      .not.toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Create interview'})).toBeDisabled();
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });

  it('distinguishes a verified empty plan result from a failed plan read',async()=>{
    service.getHiringInterviewPlans.mockResolvedValue([]);
    const onOpenStandards=vi.fn();
    render(<HrInterviewOperationsWorkspace tenantId={tenant}
      principalId="manager-A" scopeKey="TENANT-A:manager-A"
      candidate={candidate} onOpenStandards={onOpenStandards}/>);
    expect(await screen.findByText('Approve the interview standard before scheduling'))
      .toBeInTheDocument();
    expect(screen.queryByTestId('interview-plan-source-unavailable'))
      .not.toBeInTheDocument();
    expect(screen.queryByText('Interview register unavailable. No appointment status is inferred.'))
      .not.toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Prepare interview standards'}))
      .toBeInTheDocument();
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx
 * VERSION: v1.46.0-HISTORICAL-ATTENDANCE-REVIEW
 * AUTHORITY BOUNDARY: Only current approved role plan booking input.
 * TENANT POSTURE: No cross-tenant source data or invented candidate.
 * FAIL-CLOSED POSTURE: No accepted plan means no scheduled or saved interview.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
