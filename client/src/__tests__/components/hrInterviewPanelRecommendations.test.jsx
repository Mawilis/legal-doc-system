/**
 * TITLE: WILSY HR19 interviewer and panel recommendations mounted workflow acceptance
 * VERSION: v1.7.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verify every assigned reviewer, exact-revision scorecard status,
 *          own-principal recommendation and immutable EOS readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewPanelRecommendations.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewPanelRecommendations and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * CHANGELOG: v1.7.0-COMPLETED-REVISION-EVIDENCE-CORRELATION proves an existing scorecard and recommendation from the pre-completion revision remain verified after the session revision increments.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic reviewer identities only.
 * TENANT BOUNDARY: Exact tenant/candidate/interview/revision.
 * AUTHORITY BOUNDARY: UI can submit only signed-in reviewer's own recommendation.
 * FINANCIAL AUTHORITY BOUNDARY: No offer authority.
 */
import React from 'react';
import {describe,it,expect,vi,beforeEach} from 'vitest';
import {render,screen,fireEvent,waitFor,within} from '@testing-library/react';
import HrInterviewPanelRecommendations from '../../components/hr/HrInterviewPanelRecommendations.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewRecommendations:vi.fn(),
  listHiringInterviewPanelOptions:vi.fn(),
  recordHiringInterviewRecommendation:vi.fn(),
}));
const tenant='TENANT-A',candidate='CND-A',interviewId='IVS-'+'A'.repeat(32);
const principal='reviewer-A',other='reviewer-B',digest='a'.repeat(128);
const interview={tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
  revision:6,candidate_revision:3,status:'IN_PROGRESS',
  booking:{panel_principal_ids:[principal,other]}};
const scorecards=[
  {tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
    interview_revision:6,candidate_revision:3,reviewer_principal_id:principal,
    scorecard_id:'IRS-'+'1'.repeat(32),fingerprint:digest},
  {tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
    interview_revision:6,candidate_revision:3,reviewer_principal_id:other,
    scorecard_id:'IRS-'+'2'.repeat(32),fingerprint:'b'.repeat(128)},
];
const mount=()=>render(<HrInterviewPanelRecommendations tenantId={tenant}
  candidateId={candidate} principalId={principal} scopeKey="scope-A"
  interview={interview} scorecards={scorecards}/>);
beforeEach(()=>{
  vi.clearAllMocks();
  service.getHiringInterviewRecommendations.mockResolvedValue({items:[]});
  service.listHiringInterviewPanelOptions.mockResolvedValue({items:[
    {principal_id:principal,first_name:'Alex',last_name:'Reviewer'},
    {principal_id:other,first_name:'Bea',last_name:'Reviewer'},
  ]});
});
describe('EOS panel-wide recommendations',()=>{
  it('shows every assigned reviewer and distinguishes verified scorecard from outstanding recommendation',async()=>{
    mount();
    const panel=await screen.findByRole('region',{name:'Assigned panel recommendations'});
    expect(await within(panel).findByText('Alex Reviewer · You')).toBeInTheDocument();
    expect(within(panel).getByText('Bea Reviewer')).toBeInTheDocument();
    expect(within(panel).getAllByText(/Verified scorecard: Yes/)).toHaveLength(2);
    expect(within(panel).getByText('Your recommendation ready to submit')).toBeInTheDocument();
    expect(within(panel).getByText('Recommendation outstanding')).toBeInTheDocument();
    expect(within(panel).getByTestId('panel-overall-status')).toHaveStyle({color:'#9a3412',backgroundColor:'#fff7ed'});
    expect(within(panel).getByTestId('panel-reviewer-status-0')).toHaveStyle({color:'#1d4ed8',backgroundColor:'#eff6ff'});
    expect(within(panel).getByTestId('panel-reviewer-status-1')).toHaveStyle({color:'#9a3412',backgroundColor:'#fff7ed'});
    const action=within(panel).getByRole('button',{name:'Advance candidate'});
    expect(action).toBeEnabled();
    expect(action).toHaveStyle({backgroundColor:'#12345a',color:'#ffffff',WebkitTextFillColor:'#ffffff',opacity:'1'});
    expect(action).toHaveClass('hr-panel-primary-action');
    expect(within(panel).getByRole('button',{name:'Refresh panel evidence'})).toHaveClass('hr-panel-refresh-action');
    const recommendation=within(panel).getByRole('combobox',{name:'Your independent recommendation'});
    fireEvent.change(recommendation,{target:{value:'HOLD'}});
    expect(within(panel).getByRole('button',{name:'Request further interview'})).toBeEnabled();
    expect(within(panel).getByText('Your recommendation ready to submit')).toBeInTheDocument();
    fireEvent.change(recommendation,{target:{value:'DECLINE'}});
    expect(within(panel).getByRole('button',{name:'Do not advance'})).toBeEnabled();
    fireEvent.change(recommendation,{target:{value:'ADVANCE'}});
  });
  it('submits only the signed-in reviewer and verifies exact immutable readback',async()=>{
    service.recordHiringInterviewRecommendation.mockResolvedValue({fingerprint:'c'.repeat(128)});
    service.getHiringInterviewRecommendations
      .mockResolvedValueOnce({items:[]})
      .mockResolvedValueOnce({items:[{
        tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
        interview_revision:6,reviewer_principal_id:principal,
        scorecard_id:scorecards[0].scorecard_id,scorecard_fingerprint:digest,
        recommendation:'ADVANCE',fingerprint:'c'.repeat(128),
      }]});
    mount();
    const panel=await screen.findByRole('region',{name:'Assigned panel recommendations'});
    fireEvent.click(await within(panel).findByRole('button',{name:'Advance candidate'}));
    await waitFor(()=>expect(service.recordHiringInterviewRecommendation).toHaveBeenCalledWith(
      candidate,interviewId,{
        scorecard_id:scorecards[0].scorecard_id,
        recommendation:'ADVANCE',reason_code:'INDEPENDENT_ASSESSMENT_REVIEWED',
      },tenant,expect.any(String),
    ));
    expect(await within(panel).findByText('Your independent recommendation is recorded and verified.')).toBeInTheDocument();
    expect(service.recordHiringInterviewRecommendation.mock.calls[0][2])
      .not.toHaveProperty('reviewer_principal_id');
    expect(service.recordHiringInterviewRecommendation.mock.calls[0][2])
      .not.toHaveProperty('other');
  });
  it('renders a one-person assignment as an interviewer workflow, not a panel',async()=>{
    const single={...interview,booking:{panel_principal_ids:[principal]}};
    render(<HrInterviewPanelRecommendations tenantId={tenant}
      candidateId={candidate} principalId={principal} scopeKey="scope-A"
      interview={single} scorecards={scorecards}/>);
    const region=await screen.findByRole('region',{name:'Assigned interviewer evidence'});
    expect(within(region).getByText('Interviewer assessment and recommendation')).toBeInTheDocument();
    expect(within(region).getByText('Your recommendation ready to submit')).toBeInTheDocument();
    expect(within(region).queryByText('Panel assessments and recommendations')).not.toBeInTheDocument();
    expect(within(region).getByRole('button',{name:'Advance candidate'})).toBeEnabled();
    expect(within(region).getByText(/assigned interviewer submits from their own authenticated identity/i)).toBeInTheDocument();
  });
  it('retains the original scorecard and recommendation after completion increments the session revision',async()=>{
    const completed={...interview,revision:7,status:'COMPLETED',
      booking:{panel_principal_ids:[principal]}};
    service.getHiringInterviewRecommendations.mockResolvedValue({items:[{
      tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
      interview_revision:6,reviewer_principal_id:principal,
      scorecard_id:scorecards[0].scorecard_id,scorecard_fingerprint:digest,
      recommendation:'ADVANCE',fingerprint:'c'.repeat(128),
    }]});
    render(<HrInterviewPanelRecommendations tenantId={tenant}
      candidateId={candidate} principalId={principal} scopeKey="scope-A"
      interview={completed} scorecards={[scorecards[0]]}/>);
    const region=await screen.findByRole('region',{name:'Assigned interviewer evidence'});
    expect(within(region).getByTestId('panel-overall-status'))
      .toHaveTextContent('Interviewer assessment verified');
    expect(within(region).getByText('Verified scorecard: Yes · '+scorecards[0].scorecard_id)).toBeInTheDocument();
    expect(within(region).getByText('Recommendation verified')).toBeInTheDocument();
    expect(within(region).getByText('Independent recommendation: ADVANCE')).toBeInTheDocument();
    expect(within(region).queryByTestId('completed-interview-evidence-exception')).not.toBeInTheDocument();
    expect(within(region).queryByRole('button',{name:'Advance candidate'})).not.toBeInTheDocument();
  });

  it('surfaces a completed single-interviewer record with missing evidence as an EOS reconciliation exception',async()=>{
    const singleCompleted={...interview,status:'COMPLETED',booking:{panel_principal_ids:[principal]}};
    render(<HrInterviewPanelRecommendations tenantId={tenant}
      candidateId={candidate} principalId={principal} scopeKey="scope-A"
      interview={singleCompleted} scorecards={[]}/>);
    const region=await screen.findByRole('region',{name:'Assigned interviewer evidence'});
    expect(within(region).getByText('Interviewer assessment and recommendation')).toBeInTheDocument();
    expect(within(region).getByTestId('completed-interview-evidence-exception')).toHaveTextContent(
      'EOS records late submissions separately without rewriting the completed session',
    );
    expect(within(region).getByTestId('panel-overall-status')).toHaveTextContent(
      'Interview completed · reviewer evidence outstanding',
    );
    expect(within(region).queryByRole('button',{name:'Advance candidate'})).not.toBeInTheDocument();
    expect(within(region).queryByText('Panel action outstanding')).not.toBeInTheDocument();
  });

  it('allows the assigned interviewer to submit a missing recommendation for a completed exact revision',async()=>{
    const singleCompleted={...interview,status:'COMPLETED',booking:{panel_principal_ids:[principal]}};
    service.recordHiringInterviewRecommendation.mockResolvedValue({fingerprint:'c'.repeat(128)});
    service.getHiringInterviewRecommendations
      .mockResolvedValueOnce({items:[]})
      .mockResolvedValueOnce({items:[{
        tenant_id:tenant,candidate_id:candidate,interview_id:interviewId,
        interview_revision:6,reviewer_principal_id:principal,
        scorecard_id:scorecards[0].scorecard_id,scorecard_fingerprint:digest,
        recommendation:'ADVANCE',fingerprint:'c'.repeat(128),
      }]});
    render(<HrInterviewPanelRecommendations tenantId={tenant}
      candidateId={candidate} principalId={principal} scopeKey="scope-A"
      interview={singleCompleted} scorecards={[scorecards[0]]}/>);
    const region=await screen.findByRole('region',{name:'Assigned interviewer evidence'});
    expect(within(region).getByTestId('completed-interview-evidence-exception'))
      .toHaveTextContent('Only the assigned reviewer can add missing evidence');
    const action=within(region).getByRole('button',{name:'Advance candidate'});
    expect(action).toBeEnabled();
    fireEvent.click(action);
    await waitFor(()=>expect(service.recordHiringInterviewRecommendation).toHaveBeenCalledWith(
      candidate,interviewId,{
        scorecard_id:scorecards[0].scorecard_id,
        recommendation:'ADVANCE',reason_code:'INDEPENDENT_ASSESSMENT_REVIEWED',
      },tenant,expect.any(String),
    ));
    expect(await within(region).findByText('Your independent recommendation is recorded and verified.')).toBeInTheDocument();
  });

  it('does not offer another reviewer action and fails closed when the own scorecard is absent',async()=>{
    render(<HrInterviewPanelRecommendations tenantId={tenant}
      candidateId={candidate} principalId={principal} scopeKey="scope-A"
      interview={interview} scorecards={scorecards.filter(row=>row.reviewer_principal_id!==principal)}/>);
    const panel=await screen.findByRole('region',{name:'Assigned panel recommendations'});
    expect(within(panel).getByText('Bea Reviewer')).toBeInTheDocument();
    expect(within(panel).getByText('Complete and save your own approved assessment before submitting a recommendation.')).toBeInTheDocument();
    expect(within(panel).queryByRole('button',{name:'Submit recommendation for Bea Reviewer'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPanelRecommendations.test.jsx
 * VERSION: v1.7.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * AUTHORITY BOUNDARY: Synthetic reviewer test identities; no delegated actions.
 * TENANT POSTURE: Exact synthetic tenant and interview revision.
 * FAIL-CLOSED POSTURE: Missing own scorecard or mismatched readback cannot submit.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
