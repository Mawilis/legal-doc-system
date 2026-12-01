/**
 * TITLE: WILSY HR19 structured assessment template operations certification
 * VERSION: v1.0.0-HR19-TEMPLATE-PRODUCTIVITY-MOUNTED
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify non-authoritative starter templates reduce manual drafting
 *   without inventing approved job-analysis evidence or making EOS mutations.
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
const mount=(capacity='tenant_hr_manager')=>render(
  <HrInterviewPlanWorkbench tenantId="TENANT-A" principalId="manager-A"
    scopeKey="TENANT-A:manager-A:session" capacity={capacity} approvedRoles={[role]}/>
);

describe('HR19 task-first interview assessment starters',()=>{
  it('loads editable Senior Architect questions, anchored ratings and percent weights without claiming EOS evidence',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount();
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Role assessment plans · 0');
    fireEvent.click(screen.getByRole('button',{name:'Prepare assessment plan'}));
    expect(screen.getByRole('button',{name:'Use Senior Architect starter'})).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Use Senior Architect starter'}));
    expect(screen.getByText(/loaded as an editable suggestion/)).toBeInTheDocument();
    expect(screen.getByDisplayValue(/Walk through an architecture you designed/)).toBeInTheDocument();
    expect(screen.getByDisplayValue(/Cannot connect design choices to constraints/)).toBeInTheDocument();
    const evidence=screen.getByPlaceholderText('Job-analysis document or policy reference');
    expect(evidence).toHaveValue('');
    expect(evidence).toBeRequired();
    expect(screen.getAllByRole('spinbutton')).toHaveLength(4);
    expect(screen.getAllByRole('spinbutton')[0]).toHaveValue(25);
    expect(service.createHiringInterviewPlan).not.toHaveBeenCalled();
  });

  it('does not offer maker template controls to HR Director',async()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPlans.mockResolvedValue([]);
    mount('tenant_hr_director');
    fireEvent.change(screen.getByRole('combobox',{name:'Approved role for interview standards'}),{
      target:{value:'REQ-A'},
    });
    await screen.findByText('Role assessment plans · 0');
    expect(screen.queryByRole('button',{name:'Prepare assessment plan'})).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Use Senior Architect starter'})).not.toBeInTheDocument();
    expect(screen.getByText(/an independently authorized HR Manager must create and submit/)).toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPlanTemplates.test.jsx
 * VERSION: v1.0.0-HR19-TEMPLATE-PRODUCTIVITY-MOUNTED
 * AUTHORITY BOUNDARY: No approval or source evidence inferred.
 * TENANT POSTURE: Synthetic exact-scope inputs.
 * FAIL-CLOSED POSTURE: Templates cannot mutate EOS on selection.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
