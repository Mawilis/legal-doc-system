/**
 * TITLE: WILSY HR19 interview assessment standards task-first React acceptance
 * VERSION: v1.9.0-VERIFIED-DECISION-HANDOFF
 * CHANGELOG: v1.9.0-VERIFIED-DECISION-HANDOFF verifies parent notification only after exact decision readback and completed review closure.
 * HISTORICAL CHANGELOG: v1.8.0-INDEPENDENT-REVIEW-REASONS verifies evidence-first review, explicit decision selection, editable suggestions and stale reason clearing before exact EOS command.
 * HISTORICAL CHANGELOG: v1.7.0-SUBMISSION-HANDOFF-SEMANTICS asserts independent submission and approval semantics, compact handoff and unchanged maker-checker authority.
 * CHANGELOG: v1.6.0-SEMANTIC-STANDARDS-CONTRACT verifies semantic readiness and collapsed exact role references while retaining independent source and command assertions.
 * CHANGELOG: v1.5.2-PENDING-INDEPENDENT-APPROVAL-UX-CERT updates stale exact-status assertions for the verified amber blocked handoff without relaxing distinct-principal decision checks.
 * CHANGELOG: v1.5.2-PENDING-INDEPENDENT-APPROVAL-UX-CERT certifies the successful EOS-approved decision produces explicit green booking-ready guidance instead of legacy generic status copy.
 * HISTORICAL CHANGELOG: v1.5.0-HR20-PENDING-APPROVAL-ACTION-CERT checks submitted maker handoff, checker-specific review action, pending status and no implicit approval; displayed completion state is never mistaken for permission.
 * HISTORICAL CHANGELOG: v1.4.0-HR20-NO-GOLD-TYPOGRAPHY-CERT blocks regression of gold/amber palette, giant uppercase helper-copy, and repetitive training text in governed interview standards; enforced in the HR19 client CI suite.
 * HISTORICAL CHANGELOG: v1.3.0-HR20-ROLE-REASON-CHOICE-CERT certifies three Senior Architect role-scoped suggestions, Other, editable notes, and no preselected business justification or unauthorized submission.
 * HISTORICAL CHANGELOG: v1.2.0-HR20-ACTION-FIRST-ASSESSMENT-ACCEPTANCE verifies submitted drafts open their next governed action before the collapsed rubric, with accessible review and exact EOS decision readback.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify maker draft and independent checker source-readback tasks.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewPlanWorkbench.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewPlanWorkbench and exact tenant HR service.
 * CERTIFICATION / UPDATE DATE: 2026-12-10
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

const mount=(capacity='tenant_hr_manager',principal='manager-A',onDecisionVerified)=>
  render(<HrInterviewPlanWorkbench tenantId={tenant} scopeKey={'tenant:'+principal}
    principalId={principal} capacity={capacity} approvedRoles={[role]} onDecisionVerified={onDecisionVerified}/>);

const standardsSource=readFileSync(resolve(process.cwd(),
  'src/components/hr/HrInterviewPlanWorkbench.jsx'),'utf8');
const bannedGoldTokens=['#fef3c7','#86540d','#fffbeb','#e6bd65'];
const bannedCopy='Suggestions are editable drafts, not claims of completed review. Choose one or write your own reason.';

describe('HR19 role-specific assessment standards workbench',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
  });

  it('fails closed when pale-gold or giant uppercase interview helper text is reintroduced',()=>{
    for(const token of bannedGoldTokens){
      expect(standardsSource.toLowerCase(),
        'Interview standards must not use legacy amber/gold '+token).not.toContain(token);
    }
    expect(standardsSource).not.toContain(bannedCopy);
    // The accessible amber pending-review token is deliberate, not the legacy pale gold helper theme.
    expect(standardsSource).not.toContain('Blocked · Awaiting independent approval');
    expect(standardsSource).toContain('color:#854d0e');
    expect(standardsSource).toContain('var(--wilsy-status-attention-text,#92400e)');
    expect(standardsSource).toContain('data-standard-tone="attention"');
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
    await screen.findByText('Interview assessment plan required');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.getByLabelText('Approved role source')).toHaveTextContent('Approved requisition linked automatically');
    expect(screen.getByRole('combobox',{name:'Approved role for interview standards'})).toHaveValue('REQ-A');
    expect(screen.getByText('Technical references').closest('details')).toHaveTextContent('Requisition: REQ-A');
    expect(screen.getByText('Technical references').closest('details')).not.toHaveAttribute('open');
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
    expect(await screen.findByText(/Assessment draft saved and verified in EOS/)).toBeInTheDocument();
    expect(screen.getByText('Role assessment plans · 1')).toBeInTheDocument();
    expect(screen.getByText('Draft')).toBeInTheDocument();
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
    await screen.findByText('Draft');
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
    await screen.findByText('Submitted · Awaiting reviewer');
    const handoff=screen.getByRole('region',{name:'Interview standard approval handoff'});
    expect(handoff).toHaveTextContent('Waiting for an independent HR Director decision');
    expect(handoff).toHaveTextContent('Scheduling requires an approved assessment. An independently authorized HR Director must review the submitted plan.');
    expect(screen.getByText('Submitted · Awaiting reviewer')).toHaveAttribute('data-standard-tone','attention');
    expect(screen.getByText('Waiting for an independent HR Director decision')).toHaveAttribute('data-standard-tone','attention');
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
    await screen.findByText('Submitted · Awaiting reviewer');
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
    const onDecisionVerified=vi.fn();
    mount('tenant_hr_director','director-B',onDecisionVerified);
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Submitted · Awaiting reviewer');
    expect(screen.queryByRole('button',{name:'Prepare assessment plan'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Open plan actions'}));
    expect(screen.getByRole('region',{name:'Assessment plan next action'})).toBeInTheDocument();
    const details=screen.getByText(/Review role questions, scoring anchors and source evidence/).closest('details');
    expect(details).toHaveAttribute('open');
    expect(screen.getByText(rubric[0].question)).toBeInTheDocument();
    const outcome=screen.getByRole('combobox',{name:/Independent decision/});
    expect(outcome).toHaveValue('');
    expect(screen.queryByRole('group',{name:'Suggested decision reasons'})).not.toBeInTheDocument();
    fireEvent.change(outcome,{target:{value:'REJECT'}});
    fireEvent.click(screen.getByRole('button',{name:/Revise questions to reflect approved role requirements/}));
    expect(screen.getByRole('textbox',{name:'Decision reason'})).toHaveValue('Revise questions to reflect approved role requirements and relevant qualifications.');
    expect(service.transitionHiringInterviewPlan).not.toHaveBeenCalled();
    fireEvent.change(outcome,{target:{value:'APPROVE'}});
    expect(screen.getByRole('textbox',{name:'Decision reason'})).toHaveValue('');
    expect(screen.getByRole('button',{name:'Record independent decision'})).toBeDisabled();
    fireEvent.click(screen.getByRole('button',{name:/Reviewed role-related questions and observable rating anchors/}));
    fireEvent.change(screen.getByRole('textbox',{name:'Decision reason'}),{
      target:{value:'calibrated job requirements confirmed'},
    });
    expect(onDecisionVerified).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button',{name:'Record independent decision'}));
    await waitFor(()=>expect(service.transitionHiringInterviewPlan).toHaveBeenCalledWith(
      'REQ-A',draft.plan_id,{
        expected_revision:2,action:'APPROVE',
        reason_code:'calibrated job requirements confirmed',
      },tenant,expect.any(String),
    ));
    expect(await screen.findByText(/Assessment approved and verified in EOS\./)).toBeInTheDocument();
    expect(onDecisionVerified).toHaveBeenCalledTimes(1);
    expect(onDecisionVerified).toHaveBeenCalledWith({planId:draft.plan_id,requisitionId:'REQ-A',status:'APPROVED',revision:3});
    expect(screen.queryByRole('button',{name:'Record independent decision'})).not.toBeInTheDocument();
    expect(screen.queryByText('Approved assessment ready · 1')).not.toBeInTheDocument();
  });

  it('does not infer approval from denied plan source',async()=>{
    service.getHiringInterviewPlans.mockRejectedValue({response:{status:403}});
    mount();
    fireEvent.change(screen.getByLabelText('Approved role for interview standards'),{
      target:{value:'REQ-A'},
    });
    await waitFor(()=>expect(service.getHiringInterviewPlans).toHaveBeenCalledWith('REQ-A',tenant));
    expect(await screen.findByText(/Interview plan source access denied/)).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Save interview plan draft'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPlanWorkbench.test.jsx
 * VERSION: v1.9.0-VERIFIED-DECISION-HANDOFF
 * AUTHORITY BOUNDARY: Maker/checker tasks remain distinct, source verified.
 * TENANT POSTURE: Exact role/tenant and no synthetic applicant state.
 * FAIL-CLOSED POSTURE: Denied plan source does not render successful command.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
