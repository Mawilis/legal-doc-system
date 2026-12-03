/**
 * TITLE: WILSY OS P0 In-Place Agreement React Execution Certification
 * VERSION: v1.0.0-P0-AGREEMENT-RENDERED-EXECUTION-CERT
 * AUTHORITY: Synthetic React execution; EOS is separately certified server-side.
 * EPITOME: Prove real source checks, guarded click, response receipt and work readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr23AgreementMyWorkAction.render.test.jsx
 * COLLABORATION / OWNERSHIP: HrAgreementMyWorkAction, MyWorkWorkspace and EOS.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-P0-AGREEMENT-RENDERED-EXECUTION-CERT simulates successful,
 * denied, and unreconciled work without fabricating a real employee.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic references only.
 * TENANT BOUNDARY: Assert exact tenant and source references.
 * AUTHORITY BOUNDARY: The test cannot authorize a command or sign an agreement.
 * FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
 */
import React from 'react';
import {afterEach,beforeEach,describe,expect,it,vi} from 'vitest';
import {render,screen,fireEvent,waitFor,cleanup} from '@testing-library/react';
import api from '../../services/api.js';
import HrAgreementMyWorkAction from '../../components/workspaces/HrAgreementMyWorkAction.jsx';

vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));

const TENANT='TENANT-ALPHA';
const OFFER='OFF-123456';
const item={
  work_item_id:'AGREEMENT_PREPARE:'+OFFER,
  source_key:'HR:AGREEMENT_PREPARE:'+OFFER,
  owner_principal_id:'hr-maker',
  kind:'HR_TENANT_AGREEMENT_PREPARE',
  revision:4,
};
const caseRow={
  tenant_id:TENANT,offer_id:OFFER,offer_revision:4,
  candidate_id:'CAN-1234',candidate_revision:2,candidate_stage:'SELECTED',
  requisition_id:'REQ-1234',requisition_revision:3,
  offer_status:'APPROVED',position_title:'Accountant',
  checks:{
    approved_requisition:'VERIFIED',candidate_offer_binding:'VERIFIED',
    committed_budget_and_fte:'VERIFIED',
  },
  agreement_executed:false,employee_admitted:false,iam_granted:false,
};
const response={data:{
  schema:'WILSY-HR23-TENANT-AGREEMENT-CASE/V1',
  case:caseRow,
}};
const receipt={data:{
  schema:'WILSY-HR23-TENANT-AGREEMENT-PREPARATION/V1',
  tenant_id:TENANT,record:{
    preparation_id:'EAP-'+'A'.repeat(32),
    offer_id:OFFER,offer_revision:4,candidate_id:'CAN-1234',
    candidate_revision:2,requisition_id:'REQ-1234',requisition_revision:3,
    status:'PREPARATION_AWAITING_INDEPENDENT_APPROVALS',
    document_generated:false,agreement_executed:false,
    employee_admitted:false,iam_granted:false,
  },
}};
const view=onCompleted=>render(<HrAgreementMyWorkAction
  item={item} tenantId={TENANT} principalId="hr-maker"
  onCompleted={onCompleted}/>);

beforeEach(()=>{
  vi.stubGlobal('crypto',{randomUUID:()=>'00000000-0000-4000-8000-000000000001'});
  vi.clearAllMocks();
});
afterEach(()=>{cleanup();vi.unstubAllGlobals();});

describe('rendered My Work agreement execution',()=>{
  it('executes eligible work and verifies persisted source and queue removal',async()=>{
    api.get.mockResolvedValueOnce(response).mockResolvedValueOnce(receipt);
    api.post.mockResolvedValueOnce(receipt);
    const onCompleted=vi.fn().mockResolvedValue(true);
    view(onCompleted);
    expect(await screen.findByText('Accountant')).toBeTruthy();
    fireEvent.click(screen.getByRole('button',{name:'Start governed agreement preparation'}));
    await waitFor(()=>expect(onCompleted).toHaveBeenCalledWith(item.source_key));
    expect(api.post).toHaveBeenCalledWith(
      '/hr/employment-agreements/offers/'+OFFER+'/preparations',
      {expected_offer_revision:4,expected_candidate_revision:2,
       expected_requisition_revision:3},
      {headers:{'X-Tenant-ID':TENANT,
        'Idempotency-Key':'hr23-mywork-00000000-0000-4000-8000-000000000001'}},
    );
    expect(await screen.findByText(/Preparation recorded in EOS and removed/)).toBeTruthy();
    expect(screen.queryByText(/Employee admitted/)).toBeNull();
  });
  it('denies source-unverified tasks before any POST',async()=>{
    api.get.mockResolvedValueOnce({data:{...response.data,
      case:{...caseRow,checks:{...caseRow.checks,
        committed_budget_and_fte:'BLOCKED'}}}});
    view(vi.fn());
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(api.post).not.toHaveBeenCalled();
    expect(screen.queryByRole('button',{name:'Start governed agreement preparation'})).toBeNull();
  });
  it('will not claim completion if My Work still reports the same task',async()=>{
    api.get.mockResolvedValueOnce(response).mockResolvedValueOnce(receipt);
    api.post.mockResolvedValueOnce(receipt);
    view(vi.fn().mockResolvedValue(false));
    fireEvent.click(await screen.findByRole('button',{name:'Start governed agreement preparation'}));
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.queryByText(/Preparation recorded in EOS and removed/)).toBeNull();
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hr23AgreementMyWorkAction.render.test.jsx
 * VERSION: v1.0.0-P0-AGREEMENT-RENDERED-EXECUTION-CERT
 * AUTHORITY BOUNDARY: Rendered synthetic controls, no real EOS approval.
 * TENANT POSTURE: Exact test tenant and principal.
 * FAIL-CLOSED POSTURE: No work completed without EOS receipt and queue removal.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
