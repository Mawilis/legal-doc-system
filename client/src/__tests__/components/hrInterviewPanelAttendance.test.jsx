/**
 * TITLE: WILSY HR19 authenticated panel attendance React certification
 * VERSION: v1.1.0-HR19-SELF-REPLY-SENTENCE-CASE
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Verify source-backed own-panel confirmation, revision CAS and denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewPanelAttendance.test.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewPanelAttendance and hrService adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.1.0-HR19-SELF-REPLY-SENTENCE-CASE tests sentence-case persisted participation states while preserving verified own attendance,
 *            current-revision readback, unrelated principal and denied state.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic source IDs; no applicant PII.
 * TENANT BOUNDARY: Exact client scope preserved in every transport request.
 * AUTHORITY BOUNDARY: Client never confirms attendance for another reviewer.
 * FINANCIAL AUTHORITY BOUNDARY: No financial control.
 */
import React from 'react';
import {beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import HrInterviewPanelAttendance from '../../components/hr/HrInterviewPanelAttendance.jsx';
import * as service from '../../services/hrService.js';

vi.mock('../../services/hrService.js',()=>({
  getHiringInterviewPanelAttendance:vi.fn(),
  acknowledgeHiringInterviewPanelAttendance:vi.fn(),
}));
const tenant='tenant-A',candidate='CND-A',principal='hr-manager-A';
const interview={
  interview_id:'IVS-'+'A'.repeat(32),revision:3,status:'SCHEDULED',
  booking:{panel_principal_ids:[principal]},
};
const panelSource=items=>({items,interview_revision:3});
const attendance={
  tenant_id:tenant,candidate_id:candidate,interview_id:interview.interview_id,
  interview_revision:3,principal_id:principal,status:'CONFIRMED',
  revision:1,updated_at:'2026-12-01T13:01:00+00:00',
};
const mount=changes=>render(<HrInterviewPanelAttendance
  tenantId={tenant} candidateId={candidate} principalId={principal}
  scopeKey="tenant:manager:session" interview={interview} {...changes}/>);

describe('HR19 source-backed panel self response',()=>{
  beforeEach(()=>{
    vi.clearAllMocks();
    service.getHiringInterviewPanelAttendance.mockResolvedValue(panelSource([]));
  });

  it('confirms only own participation and verifies exact durable readback',async()=>{
    service.getHiringInterviewPanelAttendance.mockResolvedValueOnce(panelSource([]))
      .mockResolvedValueOnce(panelSource([attendance]));
    service.acknowledgeHiringInterviewPanelAttendance.mockResolvedValue(attendance);
    mount();
    await screen.findByRole('button',{name:'Confirm participation'});
    fireEvent.click(screen.getByRole('button',{name:'Confirm participation'}));
    await waitFor(()=>expect(service.acknowledgeHiringInterviewPanelAttendance).toHaveBeenCalledWith(
      candidate,interview.interview_id,{
        expected_interview_revision:3,expected_attendance_revision:null,
        status:'CONFIRMED',reason_code:'INTERVIEW_AVAILABILITY_CONFIRMED',
      },tenant,expect.any(String),
    ));
    await screen.findByText('My panel attendance response persisted in EOS.');
    expect(screen.getByText('Confirmed')).toBeInTheDocument();
  });

  it('blocks interactive controls when caller is not an assigned interviewer',()=>{
    const view=mount({principalId:'foreign-principal'});
    expect(view.container).toBeEmptyDOMElement();
    expect(service.getHiringInterviewPanelAttendance).not.toHaveBeenCalled();
  });

  it('does not pretend denied source is a successful confirmation',async()=>{
    service.getHiringInterviewPanelAttendance.mockRejectedValue({response:{status:403}});
    mount();
    await screen.findByText('Denied');
    expect(screen.queryByRole('button',{name:'Confirm participation'})).not.toBeInTheDocument();
    expect(service.acknowledgeHiringInterviewPanelAttendance).not.toHaveBeenCalled();
  });

  it('does not admit attendance readback from stale interview revision',async()=>{
    service.getHiringInterviewPanelAttendance.mockResolvedValue(panelSource([]));
    mount({interview:{...interview,revision:4}});
    await screen.findByText('Source unavailable');
    expect(screen.queryByRole('button',{name:'Confirm participation'})).not.toBeInTheDocument();
  });
});

/* ARTIFACT: client/src/__tests__/components/hrInterviewPanelAttendance.test.jsx
 * VERSION: v1.1.0-HR19-SELF-REPLY-SENTENCE-CASE
 * AUTHORITY BOUNDARY: Synthetic UI contract; EOS IAM remains authoritative.
 * TENANT POSTURE: Exact-tenant current interviewer and session scopes.
 * FAIL-CLOSED POSTURE: Denied, stale or unrelated principal disables commands.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
