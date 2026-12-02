/**
 * TITLE: WILSY HR19 interview assessment standards task-first React acceptance
 * VERSION: v1.9.1-HR21-FOUNDER-MISSING-ROUTE-ALERT-CERT
 * CHANGELOG: v1.9.1-HR21-FOUNDER-MISSING-ROUTE-ALERT-CERT verifies missing live Founder POST endpoint reports an inline alert and never simulates approval.
 * HISTORICAL CHANGELOG: v1.9.0-HR21-FOUNDER-DECISION-RENDERED-ACCEPTANCE validates WILSY Founder acknowledgement, risk checkbox, authorized command transport and exact source receipt independently of customer checker.
 * HISTORICAL CHANGELOG: v1.8.1-HR21-SUBMISSION-COPY-CERT aligns the pending HR Manager handoff assertion with concise Director decision copy, without changing maker-checker behavior.\n * HISTORICAL CHANGELOG: v1.8.0-HR21-INDEPENDENT-CHECKER-BLOCKER-CERT rejects false own-decision CTA on same principal and still permits read-only evidence; checker authorization remains distinct.\n * HISTORICAL CHANGELOG: v1.7.1-HR21-SAME-IDENTITY-CAPACITY-EXPLANATION certifies that same-principal checker refusal explains capacity switching is not independent review.\n * HISTORICAL CHANGELOG: v1.7.0-HR21-SCHEDULER-ROLE-HANDOFF-CERT pins source-backed candidate requisition handoff from interview scheduling to the existing Director assessment review without manufacturing permission.
 * HISTORICAL CHANGELOG: v1.6.0-HR21-DIRECTOR-EVIDENCE-FIRST-ACCEPTANCE checks submitted role evidence/anchors are expanded on review, requires explicit review acknowledgement, and clarifies same-principal maker-checker denial.\n * HISTORICAL CHANGELOG: v1.5.1-HR20-APPROVAL-ACTION-COPY-CERT certifies the successful EOS-approved decision produces explicit green booking-ready guidance instead of legacy generic status copy.
 * HISTORICAL CHANGELOG: v1.5.0-HR20-PENDING-APPROVAL-ACTION-CERT checks submitted maker handoff, checker-specific review action, pending status and no implicit approval; displayed completion state is never mistaken for permission.
 * HISTORICAL CHANGELOG: v1.4.0-HR20-NO-GOLD-TYPOGRAPHY-CERT blocks regression of gold/amber palette, giant uppercase helper-copy, and repetitive training text in governed interview standards; enforced in the HR19 client CI suite.
 * HISTORICAL CHANGELOG: v1.3.0-HR20-ROLE-REASON-CHOICE-CERT certifies three Senior Architect role-scoped suggestions, Other, editable notes, and no preselected business justification or unauthorized submission.
 * HISTORICAL CHANGELOG: v1.2.0-HR20-ACTION-FIRST-ASSESSMENT-ACCEPTANCE verifies submitted drafts open their next governed action before the collapsed rubric, with accessible review and exact EOS decision readback.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify maker draft and independent checker source-readback tasks.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewPlanWorkbench.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewPlanWorkbench and exact tenant HR service.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.3.0-HR20-ROLE-REASON-CHOICE-CERT certifies role-basis references originate only from EOS, not manual client values.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-ROLE-STANDARDS-RENDERED-CERT certifies operational
 *   role plan preparation, questions, weights, submission and decision boundaries.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic approved role and no applicant records.
 * TENANT BOUNDARY: Authenticated capacity and exact approved requisition.
 * AUTHORITY BOUNDARY: Maker and HR Director checker never share commands.
 * FINANCIAL AUTHORITY BOUNDARY: No funding or offer decision.
 */
import React from 'react';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewPlanWorkbench from '../../components/hr/HrInterviewPlanWorkbench.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewPlans:vi.fn(),
  createHiringInterviewPlan:vi.fn(),
  transitionHiringInterviewPlan:vi.fn(),
  decideWilsyFounderInterviewPlan:vi.fn(),
}));
const tenant='TENANT-A';
const role={id:'REQ-A',title:'Senior Architect',status:'APPROVED'};
const rubric=[
  'role_competence','problem_solving','communication','professional_conduct',
].map(code=>({
  code,question:'Describe a job-related example demonstrating '+code+'.',
  weight_basis_points:2500,
  anchors:{
    '1':'No observable job-related evidence demonstrated.',
    '3':'Adequate job-related evidence demonstrated.',
    '5':'Strong consistent evidence of relevant work.',
  },
}));
const draft={
  tenant_id:tenant,requisition_id:'REQ-A',plan_id:'IAP-'+'A'.repeat(32),
  plan_version:1,job_analysis_reference:'approved-requisition://REQ-A/revision/3/fingerprint/'+'f'.repeat(128),
  criteria:rubric,rubric_fingerprint:'f'.repeat(128),
  status:'DRAFT',revision:1,created_by_principal_id:'manager-A',
};
const submitted={...draft,status:'SUBMITTED',revision:2};
const approved={...draft,status:'APPROVED',revision:3,
  decided_by_principal_id:'director-B'};

const mount=(capacity='tenant_hr_manager',principal='manager-A',tenantScope=tenant)=>
  render(<HrInterviewPlanWorkbench tenantId={tenantScope} scopeKey={'tenant:'+principal}
    principalId={principal} capacity={capacity} approvedRoles={[role]}/>);

const hiringDashboardSource=readFileSync(resolve(process.cwd(),
  'src/components/hr/HrDashboard.jsx'),'utf8');
const standardsSource=readFileSync(resolve(process.cwd(),
  'src/components/hr/HrInterviewPlanWorkbench.jsx'),'utf8');
const bannedGoldTokens=['#fef3c7','#92400e','#854d0e','#86540d','#fffbeb','#e6bd65'];
const bannedCopy='Suggestions are editable drafts, not claims of completed review. Choose one or write your own reason.';

describe('HR19 role-specific assessment standards workbench',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
  });

  it('returns scheduler to exact source-approved role without resetting requisition selection',()=>{
    expect(hiringDashboardSource).toContain("approvedRole?.id===candidate.requisition_id");
    expect(hiringDashboardSource).toContain("'&requisitionId='+encodeURIComponent(approvedRole.id)");
    expect(hiringDashboardSource).toContain("navigate('/people/hiring?workspace=interviews'+query)");
    expect(standardsSource).toContain("rows.some(plan=>plan.plan_id===requestedPlan && plan.status==='SUBMITTED')");
    expect(standardsSource).toContain("approvedRoles.some(option=>option.id===requested)");
  });

  it('fails closed when pale-gold or giant uppercase interview helper text is reintroduced',()=>{
    for(const token of bannedGoldTokens){
      expect(standardsSource.toLowerCase(),
        'Interview standards must not use legacy amber/gold '+token).not.toContain(token);
    }
    expect(standardsSource).not.toContain(bannedCopy);
    expect(standardsSource).toContain('/* Scoped text contract:');
    expect(standardsSource).toContain('text-transform:none !important;letter-spacing:normal !important;');
    expect(standardsSource).toContain('font-size:12px !important;line-height:1.45 !important;');
    expect(standardsSource).toContain('color:#334155 !important;-webkit-text-fill-color:#334155 !important;');
    expect(standardsSource).toContain('.wilsyPlanNextAction .wilsyReasonSuggestion');
  });

  it('prepares job questions and requires a verified source draft before declaring success',async()=>{
    service.createHiringInterviewPlan.mockResolvedValue(draft);
    service.getHiringInterviewPlans.mockResolvedValueOnce([])
      .mockResolvedValueOnce([draft]);
    mount();
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Role assessment plans · 0');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.getByLabelText('Approved role source')).toHaveTextContent('REQ-A');
    const questions=screen.getAllByLabelText('Role-related question *');
    questions.forEach((node,i)=>fireEvent.change(node,{target:{value:rubric[i].question}}));
    for(const key of ['1','3','5']){
      for(const [index,label] of ['Role competence','Problem solving','Communication','Professional conduct'].entries()){
        const panel=screen.getByLabelText(label+' score '+key+' anchor');
        panel.closest('details').open=true;
        fireEvent.change(panel,{target:{value:rubric[index].anchors[key]}});
      }
    }
    fireEvent.click(screen.getByRole('button',{name:'Save interview plan draft'}));
    await waitFor(()=>expect(service.createHiringInterviewPlan).toHaveBeenCalledWith(
      'REQ-A',expect.objectContaining({
        plan_version:1,criteria:expect.arrayContaining([
          expect.objectContaining({code:'role_competence'}),
        ]),
      }),tenant,expect.any(String),
    ));
    const actual=service.createHiringInterviewPlan.mock.calls[0][1];
    expect(actual).not.toHaveProperty('job_analysis_reference');
    expect(await screen.findByText(/saved as a draft and verified in EOS/)).toBeInTheDocument();
    expect(screen.getByText('Role assessment plans · 1')).toBeInTheDocument();
    expect(screen.getByText('DRAFT')).toBeInTheDocument();
    expect(screen.getByRole('region',{name:'Assessment plan next action'})).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Submit for approval'})).toBeDisabled();
    expect(screen.getByText(/Review role questions, scoring anchors and source evidence/)).toBeInTheDocument();
    expect(screen.getByText(/Review role questions, scoring anchors and source evidence/).closest('details')).not.toHaveAttribute('open');
  });

  it('offers three job-specific editable reasons plus Other without preselecting justification',async()=>{
    service.getHiringInterviewPlans.mockResolvedValueOnce([draft]);
    mount();
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('DRAFT');
    fireEvent.click(screen.getByRole('button',{name:'Open plan actions'}));
    const suggestions=screen.getByRole('group',{name:'Suggested submission reasons'});
    const buttons=Array.from(suggestions.querySelectorAll('button'));
    expect(buttons).toHaveLength(4);
    expect(buttons[0]).toHaveTextContent('architecture decisions and control trade-offs');
    expect(buttons[1]).toHaveTextContent('solution reliability and operational risk');
    expect(buttons[2]).toHaveTextContent('stakeholder communication and design accountability');
    const reason=screen.getByLabelText('Submission reason');
    expect(reason).toHaveValue('');
    expect(screen.getByRole('button',{name:'Submit for approval'})).toBeDisabled();
    fireEvent.click(buttons[1]);
    expect(reason.value).toContain('solution reliability');
    expect(buttons[1]).toHaveAttribute('aria-pressed','true');
    fireEvent.change(reason,{target:{value:'Senior Architect scoring guide ready for reviewer validation'}});
    expect(reason.value).toContain('reviewer validation');
    fireEvent.click(screen.getByRole('button',{name:/Other · Write your own reason/}));
    expect(reason).toHaveValue('');
    fireEvent.change(reason,{target:{value:'Review independent role evidence criteria'}});
    expect(screen.getByRole('button',{name:'Submit for approval'})).toBeEnabled();
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('shows the maker a pending HR Director handoff without granting maker a checker decision',async()=>{
    service.getHiringInterviewPlans.mockResolvedValueOnce([submitted]);
    mount();
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    const handoff=screen.getByRole('region',{name:'Interview standard approval handoff'});
    expect(handoff).toHaveTextContent('Next action · Independent HR Director approval');
    expect(handoff).toHaveTextContent('must decide before booking');
    expect(screen.getByText('Awaiting decision · 1')).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Check approval status'})).toBeEnabled();
    expect(screen.queryByRole('button',{name:'Review and decide'})).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('shows the independent checker a source-backed approval action',async()=>{
    service.getHiringInterviewPlans.mockResolvedValueOnce([submitted]);
    mount('tenant_hr_director','director-B');
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    expect(screen.getByRole('region',{name:'Interview standard approval handoff'}))
      .toHaveTextContent('Your next action · Review submitted interview standard');
    fireEvent.click(screen.getByRole('button',{name:'Review and decide'}));
    expect(screen.getByRole('region',{name:'Assessment plan next action'})).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Record independent decision'})).toBeDisabled();
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('allows independent checker to inspect and decide a submitted plan',async()=>{
    service.getHiringInterviewPlans.mockResolvedValueOnce([submitted])
      .mockResolvedValueOnce([approved]);
    service.transitionHiringInterviewPlan.mockResolvedValue(approved);
    mount('tenant_hr_director','director-B');
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    expect(screen.queryByRole('button',{name:'Prepare assessment plan'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Open plan actions'}));
    expect(screen.getByRole('region',{name:'Assessment plan next action'})).toBeInTheDocument();
    const details=screen.getByText(/Assessment evidence for Director review/).closest('details');
    expect(details).toHaveAttribute('open');
    expect(details.querySelectorAll('details[open]')).toHaveLength(4);
    expect(screen.getByText(rubric[0].question)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Decision reason *'),{
      target:{value:'calibrated job requirements confirmed'},
    });
    expect(screen.getByRole('button',{name:'Record independent decision'})).toBeDisabled();
    fireEvent.click(screen.getByLabelText('I reviewed the submitted questions and scoring anchors'));
    expect(screen.getByRole('button',{name:'Record independent decision'})).toBeEnabled();
    fireEvent.click(screen.getByRole('button',{name:'Record independent decision'}));
    await waitFor(()=>expect(service.transitionHiringInterviewPlan).toHaveBeenCalledWith(
      'REQ-A',draft.plan_id,{
        expected_revision:2,action:'APPROVE',
        reason_code:'calibrated job requirements confirmed',
      },tenant,expect.any(String),
    ));
    expect(await screen.findByText(/Assessment approved and verified in EOS. Interview booking may now proceed./)).toBeInTheDocument();
  });

  it('shows a submitted maker-checker conflict without revealing a decision action',async()=>{
    service.getHiringInterviewPlans.mockResolvedValueOnce([
      {...submitted,created_by_principal_id:'director-B'},
    ]);
    mount('tenant_hr_director','director-B');
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    expect(screen.getByRole('region',{name:'Interview standard approval handoff'})).toHaveTextContent('Independent reviewer required');
    expect(screen.queryByRole('button',{name:'Review and decide'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Inspect submitted evidence'}));
    expect(screen.getByText(/Assessment evidence for Director review/).closest('details'))
      .toHaveAttribute('open');
    expect(screen.getByText(rubric[0].question)).toBeInTheDocument();
    expect(screen.getByText(/Independent review requires a different person, not merely a different/))
      .toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Record independent decision'}))
      .not.toBeInTheDocument();
    expect(screen.getByText(/A separate human reviewer needs a genuine authenticated principal/)).toBeInTheDocument();
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('offers solely WILSY Founder an explicitly risk-acknowledged source decision',async()=>{
    const own={...submitted,tenant_id:'WILSYTENANT-4CD2FZ4O',
      created_by_principal_id:'founder-A'};
    const decided={...own,status:'APPROVED',revision:3,
      decided_by_principal_id:'founder-A',
      decision_control_mode:'FOUNDER_COMPENSATING_CONTROL',
      control_risk_acknowledged:true};
    service.getHiringInterviewPlans.mockResolvedValueOnce([own])
      .mockResolvedValueOnce([decided]);
    service.decideWilsyFounderInterviewPlan.mockResolvedValue(decided);
    mount('tenant_hr_director','founder-A','WILSYTENANT-4CD2FZ4O');
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    expect(screen.getByRole('region',{name:'Interview standard approval handoff'}))
      .toHaveTextContent('Founder decision');
    fireEvent.click(screen.getByRole('button',{name:'Review and decide as Founder'}));
    expect(screen.getByText(/Assessment evidence for Director review/).closest('details'))
      .toHaveAttribute('open');
    const decide=screen.getByRole('button',{name:'Record Founder decision in EOS'});
    expect(decide).toBeDisabled();
    fireEvent.change(screen.getByLabelText('Founder decision reason'),{
      target:{value:'Scoring criteria and anchors meet approved Senior Architect role basis.'},
    });
    fireEvent.click(screen.getByLabelText('I reviewed the Founder assessment evidence'));
    expect(decide).toBeDisabled();
    fireEvent.click(screen.getByLabelText('I accept Founder self-review control risk'));
    expect(decide).toBeEnabled();
    fireEvent.click(decide);
    await waitFor(()=>expect(service.decideWilsyFounderInterviewPlan)
      .toHaveBeenCalledWith('REQ-A',own.plan_id,{
        expected_revision:2,action:'APPROVE',
        reason_code:'Scoring criteria and anchors meet approved Senior Architect role basis.',
        reviewed_evidence:true,accepts_self_review_risk:true,
      },'WILSYTENANT-4CD2FZ4O',expect.any(String)));
    expect(await screen.findByText(/Founder decision verified in EOS/))
      .toBeInTheDocument();
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('shows a missing EOS Founder route beside the decision without false approval',async()=>{
    const own={...submitted,tenant_id:'WILSYTENANT-4CD2FZ4O',
      created_by_principal_id:'founder-A'};
    service.getHiringInterviewPlans.mockResolvedValueOnce([own]);
    service.decideWilsyFounderInterviewPlan.mockRejectedValueOnce({
      response:{status:404,data:{detail:'Not Found'}},
    });
    mount('tenant_hr_director','founder-A','WILSYTENANT-4CD2FZ4O');
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('SUBMITTED');
    fireEvent.click(screen.getByRole('button',{name:'Review and decide as Founder'}));
    fireEvent.change(screen.getByLabelText('Founder decision reason'),{
      target:{value:'Reviewed all four job-related criteria and accept control risk.'},
    });
    fireEvent.click(screen.getByLabelText('I reviewed the Founder assessment evidence'));
    fireEvent.click(screen.getByLabelText('I accept Founder self-review control risk'));
    fireEvent.click(screen.getByRole('button',{name:'Record Founder decision in EOS'}));
    const panel=screen.getByRole('region',{name:'WILSY Founder decision'});
    await waitFor(()=>expect(panel.querySelector('[role="alert"]'))
      .toHaveTextContent('route is not available in the running EOS backend'));
    expect(panel).toHaveTextContent('no decision was recorded');
    expect(panel).not.toHaveTextContent('Assessment approved; scheduling may proceed');
    expect(service.decideWilsyFounderInterviewPlan).toHaveBeenCalledTimes(1);
  });

  it('does not infer approval from denied plan source',async()=>{
    service.getHiringInterviewPlans.mockRejectedValue({response:{status:403}});
    mount();
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    expect(await screen.findByRole('alert')).toHaveTextContent('access denied');
    expect(screen.queryByRole('button',{name:'Save interview plan draft'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPlanWorkbench.test.jsx
 * VERSION: v1.9.1-HR21-FOUNDER-MISSING-ROUTE-ALERT-CERT
 * AUTHORITY BOUNDARY: Maker/checker tasks remain distinct, source verified.
 * TENANT POSTURE: Exact role/tenant and no synthetic applicant state.
 * FAIL-CLOSED POSTURE: Denied plan source does not render successful command.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
