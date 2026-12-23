/**
 * TITLE: WILSY HR19 candidate scoring visual acceptance
 * VERSION: v1.8.0-COMPLETED-EVIDENCE-RECONCILIATION
 * CHANGELOG: v1.7.0-EMPTY-UNSCORED-CRITERIA asserts the score command omits unselected criteria rather than serializing blank ratings.\n * CHANGELOG: v1.6.0-REQUIRED-PLAN-LABEL-ACCESSIBILITY locates the required approved-plan selector by its accessible label including the required marker; retains duplicate-scorecard suppression coverage.\n * CHANGELOG: v1.5.0-ROUND-SCORECARD-READBACK-GUARD-TEST verifies an existing exact-reviewer round scorecard suppresses duplicate blank scoring.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Test real five-point candidate assessment controls and source denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewScoreInput.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewScoreInput, exact tenant HR transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.4.0-HR21-OBSERVATION-SCORECARD-TEST verifies plan-driven competency labels, per-criterion observations and rating capture without an upload dependency.
 * HISTORICAL CHANGELOG: v1.4.0-HR21-OBSERVATION-SCORECARD-TEST verifies every actual 1–5 reviewer choice, intermediate ratings, and unchanged bound interview and plan identity.
 * HISTORICAL CHANGELOG: v1.2.1-HR19-ABSENT-LABEL-QUERY uses a nonthrowing absent-text query to verify the obsolete static disclaimer is not rendered.
 * HISTORICAL CHANGELOG: v1.2.0-HR19-FROZEN-PLAN-SCORING-READBACK ensures interactive scoring is bound to the approved plan fingerprint frozen in scheduled interview source.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-APPROVED-PLAN-SCORE-RENDER-TEST verifies source-approved job plan selection and anchored questions precede actual round scoring controls.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-SOURCE-SCORING-RENDER-TEST exercises authorized active
 *   interview selection, accessible score controls and no-unverified-session state.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA Section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic IDs only; no applicant data.
 * TENANT BOUNDARY: Current candidate and principal exact scope.
 * AUTHORITY BOUNDARY: UI does not admit a panel or override EOS denies.
 * FINANCIAL AUTHORITY BOUNDARY: No budget or payment execution.
 */
import React from 'react';
import {describe,it,expect,vi,beforeEach} from 'vitest';
import {render,screen,fireEvent,within,waitFor} from '@testing-library/react';
import HrInterviewScoreInput from '../../components/hr/HrInterviewScoreInput.jsx';
import * as hrService from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewSessions:vi.fn(),
  getHiringInterviewPlans:vi.fn(),
  getHiringInterviewRoundScorecards:vi.fn(),
}));
const tenantId='TENANT-A';
const candidate={candidate_id:'CND-A',revision:3,stage:'INTERVIEW',requisition_id:'REQ-A'};
const interview={
  tenant_id:tenantId,interview_id:'IVS-'+'A'.repeat(32),
  candidate_id:'CND-A',candidate_revision:3,revision:4,status:'IN_PROGRESS',
  booking:{interview_type:'STRUCTURED',starts_at:'2027-01-11T10:00:00+00:00',
    panel_principal_ids:['manager-A'],
    competency_codes:['role_competence','problem_solving','communication','professional_conduct'],
    assessment_plan_id:'IAP-'+'B'.repeat(32),
    assessment_plan_fingerprint:'a'.repeat(128)},
};

const plan={
  tenant_id:tenantId,requisition_id:'REQ-A',status:'APPROVED',
  plan_id:'IAP-'+'B'.repeat(32),plan_version:1,
  rubric_fingerprint:'a'.repeat(128),
  criteria:[
    'role_competence','problem_solving','communication','professional_conduct',
  ].map(code=>({
    code,weight_basis_points:2500,
    question:'Describe a job-related example that demonstrates '+code+'.',
    anchors:{'1':'No relevant work behaviour','3':'Adequate relevant work behaviour',
      '5':'Strong consistent role evidence'},
  })),
};

function Harness({principalId='manager-A'}) {
  const [form,setForm]=React.useState({
    interview_id:'',expected_interview_revision:0,plan_id:'',
    scores:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
  });
  return <><HrInterviewScoreInput tenantId={tenantId} candidate={candidate}
    principalId={principalId} scopeKey={'scope-'+principalId} value={form} onChange={setForm}/>
    <output data-testid="source-body">{JSON.stringify(form)}</output></>;
}

describe('HR19 candidate-bound accessible score bars',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    hrService.getHiringInterviewPlans.mockResolvedValue([plan]);
    hrService.getHiringInterviewRoundScorecards.mockResolvedValue({items:[],total:0,limit:100,offset:0,hasMore:false});
    hrService.getHiringInterviewSessions.mockResolvedValue({
      items:[interview],total:1,limit:100,offset:0,hasMore:false,
    });
  });

  it('requires an assigned current interview and records four actual 1–5 form scores',async()=>{
    render(<Harness/>);
    const chooser=await screen.findByLabelText('Assigned interview *');
    fireEvent.change(chooser,{target:{value:interview.interview_id}});
    fireEvent.change(screen.getByLabelText(/^Approved role assessment plan/),{
      target:{value:plan.plan_id},
    });
    const group=screen.getByRole('radiogroup',{name:'Role competence rating'});
    fireEvent.click(within(group).getByRole('radio',{name:'4'}));
    fireEvent.change(screen.getByRole('textbox',{name:'Observed evidence supporting Role competence'}),{target:{value:'Explained an architecture decision and its trade-offs.'}});
    expect(within(group).getByRole('radio',{name:'4'})).toBeChecked();
    expect(screen.getByText(/Unsaved ratings · 1 of 4 evidenced criteria/)).toBeInTheDocument();
    expect(screen.getByText('4 / 5 · Strong evidence')).toBeInTheDocument();
    const output=JSON.parse(screen.getByTestId('source-body').textContent);
    expect(output.interview_id).toBe(interview.interview_id);
    expect(output.expected_interview_revision).toBe(4);
    expect(output.plan_id).toBe(plan.plan_id);
    expect(screen.getByText(plan.criteria[0].question)).toBeInTheDocument();
    expect(output.scores.role_competence).toBe('4');
    expect(output.observations.role_competence).toBe('Explained an architecture decision and its trade-offs.');
    expect(output.scores.problem_solving).toBeUndefined();
    expect(screen.queryByText(/Scores are source-verified interview evidence/i)).not.toBeInTheDocument();
  });

  it.each([
    [1,'Not demonstrated'],[2,'Limited evidence'],[3,'Evidence demonstrated'],
    [4,'Strong evidence'],[5,'Consistently demonstrated'],
  ])('records reviewer-selected rating %i without inventing a candidate decision',async(rating,meaning)=>{
    render(<Harness/>);
    fireEvent.change(await screen.findByLabelText('Assigned interview *'),{
      target:{value:interview.interview_id},
    });
    fireEvent.change(screen.getByLabelText(/^Approved role assessment plan/),{
      target:{value:plan.plan_id},
    });
    const group=screen.getByRole('radiogroup',{name:'Role competence rating'});
    const radio=within(group).getByRole('radio',{name:String(rating)});
    fireEvent.click(radio);
    fireEvent.change(screen.getByRole('textbox',{name:'Observed evidence supporting Role competence'}),{target:{value:'Explained a specific relevant example with clear reasoning.'}});
    expect(radio).toBeChecked();
    expect(screen.getByText(rating+' / 5 · '+meaning)).toBeInTheDocument();
    const result=JSON.parse(screen.getByTestId('source-body').textContent);
    expect(result.scores.role_competence).toBe(String(rating));
    expect(result.observations.role_competence).toBe('Explained a specific relevant example with clear reasoning.');
    expect(result.scores.problem_solving).toBeUndefined();
    expect(result.interview_id).toBe(interview.interview_id);
    expect(result.plan_id).toBe(plan.plan_id);
    expect(result.expected_interview_revision).toBe(interview.revision);
    expect(screen.getByText(/Scores alone never decide hiring/)).toBeInTheDocument();
  });

  it('shows verified existing scorecard and withholds duplicate blank assessment for the same reviewer and revision',async()=>{
    hrService.getHiringInterviewRoundScorecards.mockResolvedValue({
      items:[{
        tenant_id:tenantId,candidate_id:candidate.candidate_id,
        interview_id:interview.interview_id,interview_revision:interview.revision,
        reviewer_principal_id:'manager-A',scorecard_id:'IRS-'+'C'.repeat(32),
        fingerprint:'d'.repeat(128),
      }],total:1,limit:100,offset:0,hasMore:false,
    });
    render(<Harness/>);
    fireEvent.change(await screen.findByLabelText('Assigned interview *'),{
      target:{value:interview.interview_id},
    });
    expect(await screen.findByTestId('scorecard-already-recorded')).toHaveTextContent(
      'IRS-'+'C'.repeat(32),
    );
    expect(screen.queryByRole('radiogroup',{name:'Role competence rating'})).not.toBeInTheDocument();
  });


  it('offers a completed legacy interview only when this reviewer has no exact-revision scorecard',async()=>{
    const completed={...interview,status:'COMPLETED'};
    hrService.getHiringInterviewSessions.mockResolvedValue({
      items:[completed],total:1,limit:100,offset:0,hasMore:false,
    });
    render(<Harness/>);
    const chooser=await screen.findByLabelText('Assigned interview *');
    expect(within(chooser).getByRole('option',{name:/STRUCTURED/})).toHaveValue(interview.interview_id);
    fireEvent.change(chooser,{target:{value:interview.interview_id}});
    expect(await screen.findByTestId('completed-interview-assessment-reconciliation'))
      .toHaveTextContent('EOS preserves the completion record');
    expect(screen.getByLabelText(/^Approved role assessment plan/)).toBeInTheDocument();
  });

  it('does not present another principal an interview as an authorized scoring session',async()=>{
    render(<Harness principalId="manager-B"/>);
    expect(await screen.findByText(/No active interview assigned to your current principal/))
      .toBeInTheDocument();
    expect(screen.queryByRole('radiogroup',{name:'Role competence rating'})).not.toBeInTheDocument();
  });

  it('denies scoring controls when the source read fails',async()=>{
    hrService.getHiringInterviewSessions.mockRejectedValue({response:{status:403}});
    render(<Harness/>);
    await waitFor(()=>expect(screen.getByRole('alert')).toHaveTextContent('access denied'));
    expect(screen.queryByRole('radiogroup',{name:'Role competence rating'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewScoreInput.test.jsx
 * VERSION: v1.7.0-EMPTY-UNSCORED-CRITERIA
 * AUTHORITY BOUNDARY: No panel authority inferred from client state.
 * TENANT POSTURE: Exact source-scoped assigned reviewer tests.
 * FAIL-CLOSED POSTURE: Missing/denied source renders no rating operation.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
