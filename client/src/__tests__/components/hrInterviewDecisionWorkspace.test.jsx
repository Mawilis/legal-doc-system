/**
 * TITLE: WILSY HR19 interview reviewer and checker React certification
 * VERSION: v1.9.0-CONFIRMED-SESSION-EXECUTION-HANDOFF
 * CHANGELOG: v1.9.0-CONFIRMED-SESSION-EXECUTION-HANDOFF verifies internally confirmed, revision-matched sessions retain the exact-session handoff without creating attendance, scorecards or decisions.
 * CHANGELOG: v1.8.0-INTERVIEW-NEXT-ACTION-SIMPLIFICATION verifies the recovery action is adjacent to the plain-language mismatch explanation, audit details are collapsed by default, and the session selector uses readable round names without changing evidence or authority.
 * CHANGELOG: v1.3.0-INTERVIEW-CURRENT-EOS-SOURCE-BANNER checks the current fail-closed EOS read-verification banner without accepting attendance, complete scorecards or selection from a source read.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Test real mounted React controls for reviewer evidence and independent
 *          selection with explicit current source, 403 and non-checker posture.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewDecisionWorkspace.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewDecisionWorkspace; hrService mock only.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.3.0-INTERVIEW-CURRENT-EOS-SOURCE-BANNER accepts the same reviewer name shown in both session context and immutable recommendation evidence.
 * HISTORICAL CHANGELOG: v1.2.0-HR19-CURRENT-ROUND-ONLY-RECOMMENDATION-TEST tests reviewer recommendations only with current IRS source scorecards; V1 history is separate read-only evidence.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-ROUND-SCORECARD-MERGED-READBACK verifies combined source-scoped V1 history and V2 interview-round scoring read while preserving maker/checker UX.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-TASK-FIRST-SOURCE-READBACK certifies reviewer/readback,
 *            independent checker, non-checker and denied source boundaries.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic opaque IDs without applicant PII.
 * TENANT BOUNDARY: Distinct exact tenant and principal in every source assertion.
 * AUTHORITY BOUNDARY: Browser does not grant checker or reviewer IAM.
 * FINANCIAL AUTHORITY BOUNDARY: No offer budget or payment execution.
 */
import React from 'react';
import {beforeEach, describe, expect, it, vi} from 'vitest';
import {render, screen, fireEvent, waitFor} from '@testing-library/react';

import HrInterviewDecisionWorkspace from '../../components/hr/HrInterviewDecisionWorkspace.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js', () => ({
  getHiringInterviewSessions: vi.fn(),
  getHiringInterviewRecommendations: vi.fn(),
  getHiringInterviewScorecards: vi.fn(),
  getHiringInterviewRoundScorecards: vi.fn(),
  getHiringInterviewSelection: vi.fn(),
  recordHiringInterviewRecommendation: vi.fn(),
  decideHiringInterviewSelection: vi.fn(),
}));

const tenant = 'tenant-synthetic-A';
const candidate = {candidate_id:'CND-A',requisition_id:'REQ-A',
  revision:3,stage:'INTERVIEW'};
const interview = {
  tenant_id:tenant,interview_id:'IVS-'+'A'.repeat(32),candidate_id:'CND-A',
  candidate_revision:3,requisition_id:'REQ-A',revision:4,status:'IN_PROGRESS',
  booking:{interview_type:'STRUCTURED',panel_principal_ids:['manager-A'],
    starts_at:'2027-01-11T10:00:00+00:00'},
};
const scorecard = {
  tenant_id:tenant,candidate_id:'CND-A',scorecard_id:'IRS-'+'F'.repeat(32),
  candidate_revision:3,interview_id:interview.interview_id,
  interview_revision:4,plan_id:'IAP-'+'B'.repeat(32),plan_version:1,
  reviewer_principal_id:'manager-A',fingerprint:'a'.repeat(128),
  scores:{role_competence:4,problem_solving:3,
    communication:4,professional_conduct:3},
};
const review = {
  tenant_id:tenant,candidate_id:'CND-A',interview_id:interview.interview_id,
  reviewer_principal_id:'manager-A',scorecard_id:scorecard.scorecard_id,
  recommendation:'ADVANCE',recommendation_id:'IRV-A',fingerprint:'b'.repeat(128),
};
const decision = {
  tenant_id:tenant,candidate_id:'CND-A',interview_id:interview.interview_id,
  candidate_revision:4,decision:'APPROVE',
  decision_id:'ISD-A',fingerprint:'c'.repeat(128),
};

const mount = (extra = {}) => render(<HrInterviewDecisionWorkspace
  tenantId={tenant} principalId="manager-A" scopeKey="tenant-A:manager-A:session1"
  candidate={candidate} capacity="tenant_hr_manager" {...extra}/>);

describe('HR19 reviewer and independent checker evidence surface',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewSessions.mockResolvedValue({items:[interview],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[]});
    service.getHiringInterviewScorecards.mockResolvedValue({
      items:[],total:0,limit:100,offset:0,hasMore:false,
    });
    service.getHiringInterviewRoundScorecards.mockResolvedValue({
      items:[scorecard],total:1,limit:100,offset:0,hasMore:false,
    });
    service.getHiringInterviewSelection.mockRejectedValue({response:{status:404}});
  });

  it('records scorecard-linked reviewer work and verifies exact EOS readback',async()=>{
    service.recordHiringInterviewRecommendation.mockResolvedValue(review);
    service.getHiringInterviewRecommendations
      .mockResolvedValueOnce({items:[]})
      .mockResolvedValueOnce({items:[review]});
    mount();
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/Interview records loaded. Attendance, assessment and hiring decisions are checked separately/);
    fireEvent.change(screen.getByLabelText('My verified scorecard'),{
      target:{value:scorecard.scorecard_id},
    });
    fireEvent.click(screen.getByRole('button',{name:'Record my recommendation'}));
    await waitFor(()=>expect(service.recordHiringInterviewRecommendation)
      .toHaveBeenCalledWith('CND-A',interview.interview_id, {
        scorecard_id:scorecard.scorecard_id,recommendation:'ADVANCE',
        reason_code:'ROLE_COMPETENCIES_ASSESSED',
      },tenant,expect.any(String)));
    await screen.findByText('Reviewer recommendation verified by immutable EOS evidence.');
    expect(screen.getAllByText(/Reviewer manager-A/).length).toBeGreaterThan(0);
  });

  it('shows independent HR Director selection only after completed evidence',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,candidate_revision:4,status:'COMPLETED'};
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection
      .mockRejectedValueOnce({response:{status:404}})
      .mockResolvedValueOnce(decision);
    service.decideHiringInterviewSelection.mockResolvedValue(decision);
    mount({candidate:current,principalId:'director-A',
      capacity:'tenant_hr_director',scopeKey:'tenant-A:director-A:session2'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText('Independent selection decision');
    fireEvent.click(screen.getByRole('button',{name:'Record independent decision'}));
    await waitFor(()=>expect(service.decideHiringInterviewSelection)
      .toHaveBeenCalledWith('CND-A',complete.interview_id, {
        expected_candidate_revision:4,decision:'APPROVE',
        reason_code:'PANEL_EVIDENCE_REVIEWED',
      },tenant,expect.any(String)));
    await screen.findByText('Selection approved · verified');
  });

  it('never renders a checker action for HR Manager capacity',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    mount({candidate:current});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/Interview records loaded. Attendance, assessment and hiring decisions are checked separately/);
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
  });

  it('puts the plain-language recovery action beside the historical mismatch and keeps audit details collapsed',async()=>{
    const onContinueOperations=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,candidate_revision:2}],
      total:1,limit:100,offset:0,hasMore:false});
    mount({onContinueOperations});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    expect(await screen.findByText('A new interview is needed for this applicant')).toBeVisible();
    expect(screen.getByText(/The earlier interview belongs to an older version of the applicant record/))
      .toBeVisible();
    const handoff=screen.getByTestId('continue-interview-operations');
    expect(handoff).toBeVisible();
    expect(handoff).toHaveTextContent('Continue interview operations');
    const audit=screen.getByText('Technical details / Audit evidence').closest('details');
    expect(audit).not.toHaveAttribute('open');
    fireEvent.click(audit.querySelector('summary'));
    expect(audit).toHaveAttribute('open');
    expect(audit).toHaveTextContent('Interview candidate revision: 2');
    fireEvent.click(handoff);
    expect(onContinueOperations).toHaveBeenCalledExactlyOnceWith(interview.interview_id);
    expect(service.getHiringInterviewSessions).toHaveBeenCalledWith('CND-A',tenant,{limit:100,offset:0});
    expect(service.recordHiringInterviewRecommendation).not.toHaveBeenCalled();
    expect(service.decideHiringInterviewSelection).not.toHaveBeenCalled();
  });

  it('opens the exact scheduled interview operations without recording attendance or a decision',async()=>{
    const scheduled={...interview,status:'SCHEDULED'};
    const onContinueOperations=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[scheduled],
      total:1,limit:100,offset:0,hasMore:false});
    mount({onContinueOperations});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    const handoff=await screen.findByTestId('continue-interview-operations');
    expect(handoff).toBeVisible();
    expect(handoff).toHaveTextContent('Continue interview operations');
    fireEvent.click(handoff);
    expect(onContinueOperations).toHaveBeenCalledTimes(1);
    expect(onContinueOperations).toHaveBeenCalledWith(scheduled.interview_id);
    expect(service.recordHiringInterviewRecommendation).not.toHaveBeenCalled();
    expect(service.decideHiringInterviewSelection).not.toHaveBeenCalled();
  });

  it('keeps confirmed current-revision interviews actionable so the operator can start the real interview',async()=>{
    const confirmed={...interview,status:'CONFIRMED'};
    const onContinueOperations=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[confirmed],
      total:1,limit:100,offset:0,hasMore:false});
    mount({onContinueOperations});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    expect(await screen.findByText(/arrangements are internally confirmed/i)).toBeVisible();
    const handoff=screen.getByTestId('continue-interview-operations');
    expect(handoff).toBeVisible();
    fireEvent.click(handoff);
    expect(onContinueOperations).toHaveBeenCalledExactlyOnceWith(confirmed.interview_id);
    expect(service.recordHiringInterviewRecommendation).not.toHaveBeenCalled();
    expect(service.decideHiringInterviewSelection).not.toHaveBeenCalled();
  });

  it('fails closed when either source revision is unavailable and exposes both audit values',async()=>{
    const onContinueOperations=vi.fn();
    const {candidate_revision,...withoutRevision}=interview;
    service.getHiringInterviewSessions.mockResolvedValue({items:[withoutRevision],
      total:1,limit:100,offset:0,hasMore:false});
    mount({onContinueOperations});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    expect(await screen.findByText(/source revisions could not be compared/i)).toBeVisible();
    expect(screen.queryByTestId('continue-interview-operations')).not.toBeInTheDocument();
    const audit=screen.getByText('Technical details / Audit evidence').closest('details');
    fireEvent.click(audit.querySelector('summary'));
    expect(audit).toHaveTextContent('Interview candidate revision: Unavailable');
    expect(audit).toHaveTextContent('Current applicant revision: 3');
    expect(service.recordHiringInterviewRecommendation).not.toHaveBeenCalled();
    expect(service.decideHiringInterviewSelection).not.toHaveBeenCalled();
    expect(onContinueOperations).not.toHaveBeenCalled();
  });

  it('uses readable interview round labels and hides technical revision details by default',async()=>{
    const onContinueOperations=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[
      {...interview,candidate_revision:2,booking:{...interview.booking,interview_type:'TECHNICAL'}},
      {...interview,interview_id:'IVS-'+'C'.repeat(32),booking:{...interview.booking,interview_type:'STRUCTURED'}},
    ],total:2,limit:100,offset:0,hasMore:false});
    mount({onContinueOperations});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    const picker=await screen.findByLabelText('Interview round');
    expect(picker.options[0].textContent).toContain('Technical assessment');
    expect(picker.options[1].textContent).toContain('Structured interview');
    expect(screen.getByText('Technical details / Audit evidence').closest('details'))
      .not.toHaveAttribute('open');
  });

  it('retains denied state without exposing an actionable decision',async()=>{
    service.getHiringInterviewSessions.mockRejectedValue({response:{status:403}});
    mount({candidate:{...candidate,stage:'REFERENCE_CHECK',revision:4},
      principalId:'director-A',capacity:'tenant_hr_director'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByRole('alert');
    expect(screen.getByText('You do not have access to these interview records.')).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewDecisionWorkspace.test.jsx
 * VERSION: v1.8.0-INTERVIEW-NEXT-ACTION-SIMPLIFICATION
 * AUTHORITY BOUNDARY: Synthetic browser tests cannot grant EOS permissions.
 * TENANT POSTURE: Exact source scope, no PII or cross-tenant actions.
 * FAIL-CLOSED POSTURE: Denied, missing and non-checker states withhold command.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
