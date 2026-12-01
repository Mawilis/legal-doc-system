/**
 * TITLE: WILSY HR19 frozen-approved-rubric interview booking React acceptance
 * VERSION: v1.3.0-HR21-ACTIONABLE-PANEL-COLLISION-ACCEPTANCE
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify only approved role standard can create a candidate interview.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and HR transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.3.0-HR21-ACTIONABLE-PANEL-COLLISION-ACCEPTANCE certifies collision denial copy, red failure semantics and no invented provider/candidate confirmation.\n * HISTORICAL CHANGELOG: v1.2.0-HR20-ACTION-FIRST-STANDARDS-ACCEPTANCE certifies an absent approved plan shows actionable approval first and no unsaveable booking form.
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
import {describe,it,beforeEach,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewOperationsWorkspace,{describeInterviewSchedulingFailure} from '../../components/hr/HrInterviewOperationsWorkspace.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewSessions:vi.fn(),
  getHiringInterviewPlans:vi.fn(),
  createHiringInterviewSession:vi.fn(),
  getHiringInterviewSession:vi.fn(),
  transitionHiringInterviewSession:vi.fn(),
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
const sourceRecord={tenant_id:tenant,candidate_id:'CND-A',
  interview_id:id,revision:1,status:'DRAFT'};
const mount=()=>render(<HrInterviewOperationsWorkspace tenantId={tenant}
  principalId="manager-A" scopeKey="TENANT-A:manager-A" candidate={candidate}/>);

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
    service.createHiringInterviewSession.mockResolvedValue(sourceRecord);
    service.getHiringInterviewSession.mockResolvedValue(sourceRecord);
  });

  it('sends the exact approved plan ID and immutable digest in a real booking command',async()=>{
    mount();
    await screen.findByText(/No interview is booked yet/);
    expect(screen.getByRole('button',{name:'Close scheduler'})).toBeInTheDocument();
    expect(screen.getByLabelText(/^Approved interview assessment plan/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/^Approved interview assessment plan/),{
      target:{value:plan.plan_id},
    });
    fireEvent.change(screen.getByLabelText(/^Start ·/),{
      target:{value:'2027-01-10T09:00'},
    });
    fireEvent.change(screen.getByLabelText(/^End ·/),{
      target:{value:'2027-01-10T10:00'},
    });
    fireEvent.change(screen.getByLabelText(/Location or meeting reference/),{
      target:{value:'approved-location-ref'},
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
    await screen.findByText(/Interview draft created and verified in EOS/);
  });

  it('offers approval as the first action without an unsaveable scheduler',async()=>{
    service.getHiringInterviewPlans.mockResolvedValue([]);
    const onOpenStandards=vi.fn();
    render(<HrInterviewOperationsWorkspace tenantId={tenant}
      principalId="manager-A" scopeKey="TENANT-A:manager-A"
      candidate={candidate} onOpenStandards={onOpenStandards}/>);
    await screen.findByText('Complete the approved interview standard first');
    expect(screen.getByRole('region',{name:'Interview booking prerequisite'})).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Save interview draft'})).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/^Approved interview assessment plan/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Prepare interview standards'}));
    expect(onOpenStandards).toHaveBeenCalledTimes(1);
    expect(service.createHiringInterviewSession).not.toHaveBeenCalled();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx
 * VERSION: v1.3.0-HR21-ACTIONABLE-PANEL-COLLISION-ACCEPTANCE
 * AUTHORITY BOUNDARY: Only current approved role plan booking input.
 * TENANT POSTURE: No cross-tenant source data or invented candidate.
 * FAIL-CLOSED POSTURE: No accepted plan means no scheduled or saved interview.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
