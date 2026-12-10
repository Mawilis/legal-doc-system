/**
 * TITLE: WILSY HR19 structured assessment template operations certification
 * VERSION: v1.5.0-COMPACT-RECRUITMENT-EDITOR
 * CHANGELOG: v1.5.0-COMPACT-RECRUITMENT-EDITOR exercises collapsed template controls, recruitment-specific starter and live save validation without source writes.
 * CHANGELOG: v1.4.0-SEMANTIC-ROLE-PROVENANCE verifies semantic readiness and collapsed exact role references while retaining independent source and command assertions.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify non-authoritative starter templates reduce manual drafting
 *   without inventing approved job-analysis evidence or making EOS mutations.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewPlanTemplates.test.jsx
 * COLLABORATION / OWNERSHIP: HR20 occupational template catalogue and HrInterviewPlanWorkbench mounted certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-10
 * SECURITY / PRIVACY POSTURE: Synthetic approved job titles only; no candidate data or live tenants.
 * CHANGELOG: v1.3.0-HR20-SERVER-LINKED-ROLE-BASIS verifies no manual evidence ID and truthful server-linked approved requisition basis.
 * HISTORICAL CHANGELOG: v1.2.0-HR20-ONE-STEP-STARTERS certifies template auto-fill from role and family selection with no EOS write until explicit save.
 * HISTORICAL CHANGELOG: v1.1.4-HR20-MISMATCH-AWARENESS verifies mismatched occupational families remain visibly flagged and do not prefill evidence or execute EOS writes.
 * HISTORICAL CHANGELOG: v1.1.3-HR20-RATING-GUIDE-ACCESSIBILITY verifies preparation guidance, collapsed anchor editing and individually labeled rating anchors.
 * HISTORICAL CHANGELOG: v1.1.2-HR20-MULTI-ANCHOR-ASSERTION confirms three distinct legal score anchors rather than assuming one matching value.
 * HISTORICAL CHANGELOG: v1.1.1-HR20-REPOSITORY-GOVERNANCE-HEADER supplies the mandatory sovereign header fields without weakening coverage.
 * HISTORICAL CHANGELOG: v1.1.0-HR20-MULTISECTOR-MOUNTED validates real multi-sector catalogue selection, original source-appropriate anchors and no synthetic EOS writes.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-TEMPLATE-PRODUCTIVITY-MOUNTED verifies the Senior Architect-only source editing path.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * TENANT BOUNDARY: Synthetic HR Manager and approved requisition only.
 * AUTHORITY BOUNDARY: Source permissions and independent approval remain in EOS.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import React from 'react';
import {describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewPlanWorkbench from '../../components/hr/HrInterviewPlanWorkbench.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewPlans:vi.fn(),
  createHiringInterviewPlan:vi.fn(),
  transitionHiringInterviewPlan:vi.fn(),
}));

const role={id:'REQ-A',title:'Senior Architect',status:'APPROVED'};
const mount=(capacity='tenant_hr_manager',currentRole=role)=>render(
  <HrInterviewPlanWorkbench tenantId="TENANT-A" principalId="manager-A"
    scopeKey="TENANT-A:manager-A:session" capacity={capacity} approvedRoles={[currentRole]}/>
);

describe('HR19 task-first interview assessment starters',()=>{
  it('loads editable Senior Architect questions, anchored ratings and percent weights without claiming EOS evidence',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount();
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Interview assessment plan required');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.queryByRole('button',{name:'Use Senior Architect starter'})).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Load selected template'})).not.toBeInTheDocument();
    expect(screen.getByText(/Unsaved preparation/)).toBeInTheDocument();
    expect(screen.getByDisplayValue(/Walk through an architecture you designed/)).toBeInTheDocument();
    expect(screen.getByText(/Prepare the rating guide — do not score candidates here/)).toBeInTheDocument();
    expect(screen.getAllByText(/Review and edit rating anchors · 1 below/)).toHaveLength(4);
    fireEvent.click(screen.getAllByText(/Review and edit rating anchors · 1 below/)[0]);
    expect(screen.getByLabelText('Role competence score 1 anchor').value)
      .toContain('architecture trade-offs');
    expect(screen.getAllByText('1/5 · Below expectations').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByDisplayValue(/architecture trade-offs, controls and validated outcomes/)).toHaveLength(3);
    expect(screen.getByLabelText('Approved role source')).toHaveTextContent('Approved requisition linked automatically');
    expect(screen.queryByPlaceholderText('Approved job-analysis record ID')).not.toBeInTheDocument();
    expect(screen.getAllByRole('spinbutton')).toHaveLength(4);
    expect(screen.getAllByRole('spinbutton')[0]).toHaveValue(25);
    expect(service.createHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('lets a finance recruiter select a clinically oriented template only after explicit choice, preserving editability and evidence requirements',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount('tenant_hr_manager',{id:'REQ-F',title:'Financial Analyst',status:'APPROVED'});
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-F'},
    });
    await screen.findByText('Interview assessment plan required');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    const library=screen.getByLabelText('Interview assessment template library');
    expect(library).not.toHaveAttribute('open');
    fireEvent.click(library.querySelector('summary'));
    expect(screen.getByText(/Recommended for Financial Analyst:/)).toBeInTheDocument();
    expect(screen.getByText('Business & financial operations')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox',{name:'Interview template library'}),{
      target:{value:'health-clinical'},
    });
    expect(screen.getByText(/Different job family selected/)).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Load selected template'})).not.toBeInTheDocument();
    expect(screen.getByDisplayValue(/Describe a clinical decision within your scope of practice/)).toBeInTheDocument();
    expect(screen.getByLabelText('Approved role source')).toHaveTextContent('EOS freezes its actual approved revision');
    expect(service.createHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('shows approved role provenance without manufacturing job-analysis approval',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount('tenant_hr_manager',{
      id:'REQ-EVIDENCED',title:'Senior Architect',status:'APPROVED',
      job_analysis_status:'APPROVED',job_analysis_reference:'JOB-ANALYSIS-VERIFIED-2026',
    });
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-EVIDENCED'},
    });
    await screen.findByText('Interview assessment plan required');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.getByRole('combobox',{name:'Approved role for interview standards'})).toHaveValue('REQ-EVIDENCED');
    expect(screen.getByText('Technical references').closest('details')).toHaveTextContent('Requisition: REQ-EVIDENCED');
    expect(screen.getByLabelText('Approved role source')).toHaveTextContent('not separate job-analysis approval');
    expect(screen.queryByPlaceholderText('Approved job-analysis record ID')).not.toBeInTheDocument();
    expect(service.createHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('recommends a recruitment-specific rubric and prevents invalid weight saves',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount('tenant_hr_manager',{id:'REQ-TA',title:'Talent Acquisition Specialist',status:'APPROVED'});
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{target:{value:'REQ-TA'}});
    await screen.findByText('Interview assessment plan required');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.getByDisplayValue(/recruitment assignment you owned from intake to shortlist/)).toBeInTheDocument();
    expect(screen.getByText(/Total weight: 100% \/ 100%/)).toHaveAttribute('data-standard-tone','success');
    const save=screen.getByRole('button',{name:'Save interview plan draft'});
    expect(save).toBeEnabled();
    fireEvent.change(screen.getAllByRole('spinbutton')[0],{target:{value:'20'}});
    expect(save).toBeDisabled();
    expect(screen.getByText(/Adjust weights to total 100%/)).toHaveAttribute('data-standard-tone','attention');
    expect(service.createHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('does not offer maker template controls to HR Director',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount('tenant_hr_director');
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Interview assessment plan required');
    expect(screen.queryByRole('button',{name:'Prepare assessment plan'})).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Use Senior Architect starter'})).not.toBeInTheDocument();
    expect(screen.getByText(/An authorized HR Manager must prepare and submit/)).toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPlanTemplates.test.jsx
 * VERSION: v1.5.0-COMPACT-RECRUITMENT-EDITOR
 * AUTHORITY BOUNDARY: No approval or source evidence inferred.
 * TENANT POSTURE: Synthetic exact-scope inputs.
 * FAIL-CLOSED POSTURE: Templates cannot mutate EOS on selection.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
