/**
 * TITLE: WILSY HR19 interview reviewer and checker React certification
 * VERSION: v1.15.1-CURRENT-TASK-FIRST-COPY
 * CHANGELOG: v1.15.1-CURRENT-TASK-FIRST-COPY aligns selection and first-hire approver assertions with the rendered source-backed task-first wording; no checker or decision authority changes.
 * CHANGELOG: v1.10.0-CURRENT-APPROVER-REVALIDATION verifies current approver identity, maker-checker eligibility, selector authority revalidation and exact panel binding before Selected handoff.
 * CHANGELOG: v1.8.0-NAMED-SELECTION-APPROVER verifies the actual eligible HR Director is shown, multi-director maker-checker is enforced, and stale selector authority or panel evidence cannot advance candidates.
 * CHANGELOG: v1.6.0-EXACT-PANEL-EVIDENCE-GATE binds stage progression fixtures to exact scorecard IDs, fingerprints and interview revisions.
 * CHANGELOG: v1.6.0-EXACT-PANEL-EVIDENCE-GATE verifies the completed-interview to Reference checks action and the independently approved Reference checks to Selected action without granting EOS authority.
 * CHANGELOG: v1.6.0-EXACT-PANEL-EVIDENCE-GATE verifies that HR Manager is directed to advance an approved candidate to Selected before offer creation.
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
  getHiringInterviewSelectionAuthority: vi.fn(),
  recordHiringInterviewRecommendation: vi.fn(),
  decideHiringInterviewSelection: vi.fn(),
  decideFounderFirstHireInterviewSelection: vi.fn(),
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
  interview_revision:4,scorecard_fingerprint:scorecard.fingerprint,
  recommendation:'ADVANCE',recommendation_id:'IRV-A',fingerprint:'b'.repeat(128),
};
const decision = {
  tenant_id:tenant,candidate_id:'CND-A',interview_id:interview.interview_id,
  candidate_revision:4,decision:'APPROVE',candidate_revision:4,authority_basis:'SOLE_HR_DIRECTOR',
  selector_principal_id:'director-A',
  panel_basis:[['manager-A',review.fingerprint]],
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
    service.getHiringInterviewSelectionAuthority.mockResolvedValue({
      candidate_revision:4,authority_basis:'SOLE_HR_DIRECTOR',
      items:[{principal_id:'director-A',display_name:'Director A',capacity:'tenant_hr_director'}],
    });
  });

  it('opens the native scorecard directly from the interview review when none is recorded',async()=>{
    service.getHiringInterviewRoundScorecards.mockResolvedValue({items:[],total:0,limit:100,offset:0,hasMore:false});
    const onOpenScorecard=vi.fn();
    mount({onOpenScorecard});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/No scorecard has been recorded for this interview round/);
    fireEvent.click(screen.getByRole('button',{name:'Complete interview scorecard'}));
    expect(onOpenScorecard).toHaveBeenCalledWith(interview);
    expect(screen.queryByLabelText('My verified scorecard')).not.toBeInTheDocument();
  });

  it('records scorecard-linked reviewer work and verifies exact EOS readback',async()=>{
    service.recordHiringInterviewRecommendation.mockResolvedValue(review);
    service.getHiringInterviewRecommendations
      .mockResolvedValueOnce({items:[]})
      .mockResolvedValueOnce({items:[review]});
    mount();
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/EOS source read verified · This does not confirm attendance/);
    fireEvent.change(screen.getByLabelText('Verified scorecard'),{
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

  it('exposes the HR Manager action to advance a completed, fully recommended interview to reference checks',async()=>{
    const complete={...interview,status:'COMPLETED'};
    const onOpenStageTransition=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    mount({onOpenStageTransition});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    fireEvent.click(await screen.findByRole('button',{name:'Advance to reference checks'}));
    expect(onOpenStageTransition).toHaveBeenCalledWith(candidate);
  });

  it('does not grant stage-transition actions to tenant-owner capacity',async()=>{
    const complete={...interview,status:'COMPLETED'};
    const onOpenStageTransition=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    mount({capacity:'tenant_owner',onOpenStageTransition});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/Panel recommendations: 1 of 1 recorded/);
    expect(screen.queryByRole('button',{name:'Advance to reference checks'})).not.toBeInTheDocument();
    expect(onOpenStageTransition).not.toHaveBeenCalled();
  });

  it('exposes the HR Manager action to advance an independently approved candidate to Selected',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,status:'COMPLETED'};
    const onOpenStageTransition=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection.mockResolvedValue(decision);
    mount({candidate:current,onOpenStageTransition});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    fireEvent.click(await screen.findByRole('button',{name:'Advance approved candidate to Selected'}));
    expect(onOpenStageTransition).toHaveBeenCalledWith(current,expect.objectContaining({
      selectionApprovalVerified:true,
      decisionId:decision.decision_id,
      decisionFingerprint:decision.fingerprint,
      candidateRevision:4,
      panelBasis:decision.panel_basis,
    }));
  });

  it('blocks candidate advancement when a legacy approval is not bound to current panel evidence',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,status:'COMPLETED'};
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection.mockResolvedValue({
      ...decision,panel_basis:undefined,
    });
    mount({candidate:current,onOpenStageTransition:vi.fn()});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByRole('alert');
    expect(screen.queryByRole('button',{name:'Advance approved candidate to Selected'})).not.toBeInTheDocument();
    expect(screen.getByText(/does not match the current immutable panel evidence or candidate revision/i)).toBeInTheDocument();
  });

  it('blocks an existing approval when its selector is no longer a current eligible office-holder',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection.mockResolvedValue(decision);
    service.getHiringInterviewSelectionAuthority.mockResolvedValue({
      candidate_revision:4,authority_basis:'INDEPENDENT_HR_DIRECTOR',
      items:[{principal_id:'director-B',display_name:'Director B',capacity:'tenant_hr_director'}],
    });
    mount({candidate:current,onOpenStageTransition:vi.fn()});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByRole('alert');
    expect(screen.queryByRole('button',{name:'Advance approved candidate to Selected'})).not.toBeInTheDocument();
    expect(screen.getByText(/current HR Director authority or panel evidence could not be verified/i)).toBeInTheDocument();
  });

  it('renders the source-verified COMPLETED interview status in WILSY green',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    mount({candidate:current});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    const status=await screen.findByText('Selected interview · COMPLETED');
    expect(status).toHaveAttribute('data-status','COMPLETED');
    expect(status).toHaveStyle({color:'#166534',backgroundColor:'#dcfce7'});
  });

  it('puts the eligible Director decision form before session navigation and evidence',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    mount({candidate:current,principalId:'director-A',
      capacity:'tenant_hr_director',scopeKey:'tenant-A:director-A:session2'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    const decisionForm=await screen.findByText('Independent selection decision');
    const sessionPicker=screen.getByLabelText('Select interview session');
    expect(decisionForm.compareDocumentPosition(sessionPicker)
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.getByRole('button',{name:'Record independent decision'})).toBeInTheDocument();
  });

  it('shows independent HR Director selection only after completed evidence',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,status:'COMPLETED'};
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
    await screen.findByText('Selection approved · current');
    expect(screen.getByText(/SELECTION APPROVED · The HR Director decision is complete\. The HR Manager is now responsible/)).toBeInTheDocument();
    expect(screen.queryByText(/must complete the separate candidate-stage transition/i)).not.toBeInTheDocument();
  });

  it('does not query the HR Director directory for a manager before the Founder first-hire decision exists',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection.mockRejectedValue({response:{status:404}});
    mount({candidate:current,capacity:'tenant_hr_manager'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/switch to the verified canonical Founder\/Owner capacity/i);
    expect(service.getHiringInterviewSelectionAuthority).not.toHaveBeenCalled();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
  });

  it('records the canonical Founder first-hire decision and verifies immutable EOS readback',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,status:'COMPLETED'};
    const founderDecision={...decision,candidate_revision:4,
      authority_basis:'CANONICAL_FOUNDER_FIRST_HIRE',selector_principal_id:'founder-A'};
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection
      .mockRejectedValueOnce({response:{status:404}})
      .mockResolvedValueOnce(founderDecision);
    service.getHiringInterviewSelectionAuthority.mockResolvedValue({
      tenant_id:tenant,candidate_id:'CND-A',interview_id:complete.interview_id,
      candidate_revision:4,authority_basis:'CANONICAL_FOUNDER_FIRST_HIRE',
      decision_route:'FOUNDER_FIRST_HIRE',
      items:[{principal_id:'founder-A',display_name:'Verified canonical Founder',capacity:'founder_first_hire'}],
    });
    service.decideFounderFirstHireInterviewSelection.mockResolvedValue(founderDecision);
    mount({candidate:current,principalId:'founder-A',capacity:'tenant_owner',
      scopeKey:'tenant-A:founder-A:session3'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText('Founder first-hire selection decision');
    fireEvent.click(screen.getByRole('checkbox'));
    fireEvent.click(screen.getByRole('button',{name:'Record Founder first-hire decision'}));
    await waitFor(()=>expect(service.decideFounderFirstHireInterviewSelection)
      .toHaveBeenCalledWith('CND-A',complete.interview_id,{
        expected_candidate_revision:4,decision:'APPROVE',
        reason_code:"Founder reviewed completed interview and panel evidence for the company's first hire.",
        founder_exception_acknowledged:true,
      },tenant,expect.any(String)));
    await screen.findByText('Selection approved · current');
    expect(service.getHiringInterviewSelection).toHaveBeenCalledTimes(2);
    expect(screen.getByText(/Candidate-stage advancement is a separate action/)).toBeInTheDocument();
  });

  it('revalidates a recorded Founder approval for the HR Manager Selected-stage handoff',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    const complete={...interview,status:'COMPLETED'};
    const founderDecision={...decision,candidate_revision:4,
      authority_basis:'CANONICAL_FOUNDER_FIRST_HIRE',selector_principal_id:'founder-A'};
    const onOpenStageTransition=vi.fn();
    service.getHiringInterviewSessions.mockResolvedValue({items:[complete],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelection.mockResolvedValue(founderDecision);
    service.getHiringInterviewSelectionAuthority.mockResolvedValue({
      candidate_revision:4,authority_basis:'CANONICAL_FOUNDER_FIRST_HIRE',
      decision_route:'FOUNDER_FIRST_HIRE',
      items:[{principal_id:'founder-A',display_name:'Verified canonical Founder',capacity:'founder_first_hire'}],
    });
    mount({candidate:current,onOpenStageTransition});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/FOUNDER DECISION APPROVED/);
    fireEvent.click(await screen.findByRole('button',{name:'Advance approved candidate to Selected'}));
    expect(onOpenStageTransition).toHaveBeenCalledWith(current,expect.objectContaining({
      selectionApprovalVerified:true,
      decisionId:founderDecision.decision_id,
      decisionFingerprint:founderDecision.fingerprint,
      candidateRevision:4,
      panelBasis:founderDecision.panel_basis,
    }));
    expect(service.getHiringInterviewSelectionAuthority).toHaveBeenCalledWith(
      'CND-A',complete.interview_id,tenant,
    );
  });

  it('never renders a checker action for HR Manager capacity',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    mount({candidate:current});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/EOS source read verified · This does not confirm attendance/);
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
    expect(screen.getByText(/For WILSY's first hire, switch to the verified Founder\/Owner capacity/)).toBeInTheDocument();
  });

  it('withholds checker action from a panel HR Director when another eligible director must decide',async()=>{
    const current={...candidate,stage:'REFERENCE_CHECK',revision:4};
    service.getHiringInterviewSessions.mockResolvedValue({items:[{...interview,status:'COMPLETED'}],
      total:1,limit:100,offset:0,hasMore:false});
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[review]});
    service.getHiringInterviewSelectionAuthority.mockResolvedValue({
      candidate_revision:4,authority_basis:'INDEPENDENT_HR_DIRECTOR',
      items:[{principal_id:'director-B',display_name:'Director B',capacity:'tenant_hr_director'}],
    });
    mount({candidate:current,principalId:'director-A',capacity:'tenant_hr_director'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByText(/Required approver: Director B/);
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
  });

  it('retains denied state without exposing an actionable decision',async()=>{
    service.getHiringInterviewSessions.mockRejectedValue({response:{status:403}});
    mount({candidate:{...candidate,stage:'REFERENCE_CHECK',revision:4},
      principalId:'director-A',capacity:'tenant_hr_director'});
    fireEvent.click(screen.getByRole('button',{name:'Open review'}));
    await screen.findByRole('alert');
    expect(screen.getByText('Evidence access denied')).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewDecisionWorkspace.test.jsx
 * VERSION: v1.15.1-CURRENT-TASK-FIRST-COPY
 * AUTHORITY BOUNDARY: Synthetic browser tests cannot grant EOS permissions.
 * TENANT POSTURE: Exact source scope, no PII or cross-tenant actions.
 * FAIL-CLOSED POSTURE: Denied, missing and non-checker states withhold command.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
