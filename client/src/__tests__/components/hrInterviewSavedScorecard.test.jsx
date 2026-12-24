/**
 * TITLE: WILSY HR19 saved interview scorecard viewer acceptance
 * VERSION: v1.6.0-STATUS-COLOURED-SCORE-CHART
 * CHANGELOG: v1.6.0-STATUS-COLOURED-SCORE-CHART asserts verified high score bars use green status colour rather than navy.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewSavedScorecard.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewSavedScorecard and immutable round-scorecard transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * COMPLIANCE: AGENTS.md; POPIA Section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic test evidence only; no candidate PII or live source writes.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 * CHANGELOG: v1.5.0-COMPLETED-REVISION-EVIDENCE-CORRELATION proves the read-only viewer accepts the sealed scorecard's immediately preceding IN_PROGRESS revision after interview completion.
 * CHANGELOG: v1.4.2-REPEATED-RUBRIC-ANCHOR-ASSERTION verifies all four criterion-level anchor comparison controls without changing the read-only scorecard UI.
 * CHANGELOG: v1.4.1-REPEATED-EVIDENCE-QUALITY-ASSERTION uses an all-matches assertion because each criterion independently renders its evidence-quality cue.
 * CHANGELOG: v1.4.0-WEIGHTED-SUMMARY-EVIDENCE-CALIBRATION verifies the approved-weight summary, text-based evidence coaching, rating-anchor comparison and immutable receipt.\n * CHANGELOG: v1.3.0-READONLY-CONTROL-ASSERTION distinguishes the viewer's hide control from prohibited scorecard mutation actions.\n * CHANGELOG: v1.2.0-FOUR-CRITERION-READBACK-TEST verifies all four canonical competencies and handles repeated ratings in the rendered immutable ledger.\n * CHANGELOG: v1.1.0-EXACT-IMMUTABLE-SCORECARD-READBACK verifies the exact sealed scorecard and approved rubric are fetched before evidence is rendered.
 * CHANGELOG: v1.0.0-IMMUTABLE-ROUND-SCORECARD-READBACK verifies an assigned reviewer can open the exact saved scorecard, view recorded ratings and observations, and cannot mutate the record.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Ensure saved interview evidence is viewable after submission without reopening scoring.
 * TENANT BOUNDARY: Exact tenant, candidate, interview, reviewer and revision.
 * AUTHORITY BOUNDARY: Read-only client surface; no command transport.
 */
import React from 'react';
import {describe,it,expect,vi,beforeEach} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewSavedScorecard from '../../components/hr/HrInterviewSavedScorecard.jsx';
import * as hrService from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({getHiringInterviewPlans:vi.fn(),getHiringInterviewRoundScorecard:vi.fn()}));
const tenantId='TENANT-A';
const candidateId='CND-A';
const requisitionId='REQ-A';
const principalId='reviewer-A';
const interview={interview_id:'IVS-'+'A'.repeat(32),revision:4};
const scorecard={
  tenant_id:tenantId,candidate_id:candidateId,requisition_id:requisitionId,
  interview_id:interview.interview_id,interview_revision:4,candidate_revision:3,
  reviewer_principal_id:principalId,plan_id:'IAP-'+'B'.repeat(32),
  plan_version:2,plan_fingerprint:'a'.repeat(128),
  schema:'wilsy.hr.interview_round_scorecard.v3',
  version:'v1.2.0-HR21-STRUCTURED-OBSERVATION-LEDGER',
  scorecard_id:'IRS-'+'C'.repeat(32),fingerprint:'d'.repeat(128),
  created_at:'2026-12-23T18:00:00Z',
  scores:{role_competence:4,problem_solving:3,communication:5,professional_conduct:4},
  observations:{role_competence:'Explained the design trade-offs clearly.',
    problem_solving:'Identified the main constraint and compared workable alternatives.',
    communication:'Communicated the constraints and outcome clearly.',
    professional_conduct:'Explained the professional responsibilities and safeguards.'},
};
const plan={tenant_id:tenantId,requisition_id:requisitionId,status:'APPROVED',
  plan_id:scorecard.plan_id,plan_version:2,rubric_fingerprint:scorecard.plan_fingerprint,
  criteria:[
    {code:'role_competence',title:'Role competence',question:'Explain a role-related design decision.',
      weight_basis_points:2500,anchors:{'1':'Weak','3':'Adequate','5':'Strong'}},
    {code:'problem_solving',title:'Problem solving',question:'Explain your approach to a problem.',
      weight_basis_points:2500,anchors:{'1':'Weak','3':'Adequate','5':'Strong'}},
    {code:'communication',title:'Communication',question:'Explain how you communicated.',
      weight_basis_points:2500,anchors:{'1':'Weak','3':'Adequate','5':'Strong'}},
    {code:'professional_conduct',title:'Professional conduct',question:'Explain professional safeguards.',
      weight_basis_points:2500,anchors:{'1':'Weak','3':'Adequate','5':'Strong'}},
  ]};

describe('saved interview scorecard viewer',()=>{
  beforeEach(()=>{vi.clearAllMocks();hrService.getHiringInterviewPlans.mockResolvedValue([plan]);hrService.getHiringInterviewRoundScorecard.mockResolvedValue(scorecard);});
  it('shows weighted score, evidence coaching, anchor calibration and immutable receipt against the exact approved plan',async()=>{
    render(<HrInterviewSavedScorecard tenantId={tenantId} candidateId={candidateId}
      requisitionId={requisitionId} principalId={principalId} scopeKey="scope-A"
      interview={interview} scorecard={scorecard}/>);
    fireEvent.click(screen.getByRole('button',{name:'View saved scorecard'}));
    expect(await screen.findByText('Explained the design trade-offs clearly.')).toBeInTheDocument();
    expect(screen.getAllByText('4 / 5')).toHaveLength(2);
    expect(screen.getByText('5 / 5')).toBeInTheDocument();
    expect(screen.getByText('Saved interview scorecard')).toBeInTheDocument();
    expect(screen.getByTestId('scorecard-score-summary')).toHaveTextContent('4.00');
    expect(screen.getByTestId('scorecard-immutable-receipt')).toHaveTextContent('Verified · Immutable');
    expect(screen.getByTestId('scorecard-immutable-receipt')).toHaveTextContent(principalId);
    expect(screen.getAllByText('Thin · needs strengthening')).toHaveLength(2);
    expect(screen.getAllByText('Compare with approved rating anchors')).toHaveLength(4);
    expect(screen.getByText(/does not shortlist, request another interview, compare candidates or create an offer\./)).toBeInTheDocument();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:/^(save|submit|record|edit)\b/i})).not.toBeInTheDocument();
    expect(hrService.getHiringInterviewPlans).toHaveBeenCalledWith(requisitionId,tenantId);
  });
  it('shows the original immutable scorecard from the preceding IN_PROGRESS revision after completion',async()=>{
    const completedInterview={...interview,status:'COMPLETED',revision:5};
    render(<HrInterviewSavedScorecard tenantId={tenantId} candidateId={candidateId}
      requisitionId={requisitionId} principalId={principalId} scopeKey="scope-A"
      interview={completedInterview} scorecard={scorecard}/>);
    fireEvent.click(screen.getByRole('button',{name:'View saved scorecard'}));
    expect(await screen.findByText('Explained the design trade-offs clearly.')).toBeInTheDocument();
    expect(screen.getByTestId('scorecard-immutable-receipt')).toHaveTextContent('Interview revision 4');
    expect(screen.getByTestId('scorecard-immutable-receipt')).toHaveTextContent('Verified · Immutable');
  });

  it('colours verified 4/5 and 5/5 score bars green rather than navy',async()=>{
    render(<HrInterviewSavedScorecard tenantId={tenantId} candidateId={candidateId}
      requisitionId={requisitionId} principalId={principalId} scopeKey="scope-A"
      interview={interview} scorecard={scorecard}/>);
    fireEvent.click(screen.getByRole('button',{name:'View saved scorecard'}));
    await screen.findByText('Explained the design trade-offs clearly.');
    const bar=screen.getByRole('img',{name:'Role Competence 5 out of 5'}).firstChild;
    expect(bar).toHaveStyle({background:'#16a34a'});
  });

  it('fails closed when the approved rubric fingerprint does not match',async()=>{
    hrService.getHiringInterviewPlans.mockResolvedValue([{...plan,rubric_fingerprint:'b'.repeat(128)}]);
    render(<HrInterviewSavedScorecard tenantId={tenantId} candidateId={candidateId}
      requisitionId={requisitionId} principalId={principalId} scopeKey="scope-A"
      interview={interview} scorecard={scorecard}/>);
    fireEvent.click(screen.getByRole('button',{name:'View saved scorecard'}));
    expect(await screen.findByRole('alert')).toHaveTextContent('exact approved assessment plan');
    expect(screen.queryByText('Explained the design trade-offs clearly.')).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewSavedScorecard.test.jsx
 * VERSION: v1.5.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * AUTHORITY BOUNDARY: Synthetic acceptance test; no live scorecard writes.
 * TENANT POSTURE: Exact tenant/candidate/reviewer/interview revision.
 * FAIL-CLOSED POSTURE: Mismatched sealed scorecard or rubric is not rendered.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
