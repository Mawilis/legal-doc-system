/**
 * TITLE: WILSY OS CRM Work Reassignment Execution Certificate
 * VERSION: v1.0.0-P0-AUDITED-RECIPIENT-WORKBENCH-CERT
 * AUTHORITY: Browser component evidence only; EOS owns all authorization.
 * EPITOME: Current recipient picker, source-version CAS, audited transfer,
 *          denial and persisted-command recovery without a duplicate POST.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/CrmWorkReassignment.test.jsx
 * COLLABORATION / OWNERSHIP: CrmWorkReassignment and source-owned CRM EOS.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-P0-AUDITED-RECIPIENT-WORKBENCH-CERT tests the actual
 *            user action, not a static UI or simulated source persistence.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic principal identities only.
 * TENANT BOUNDARY: Exact bound response and source history.
 * AUTHORITY BOUNDARY: No client acceptance without EOS readbacks.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import CrmWorkReassignment from '../../components/workspaces/CrmWorkReassignment.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js', () => ({
  default: { get: vi.fn(), post: vi.fn() },
}));

const root = '/crm/owner-workspace';
const work = root + '/work-items/crm-1';
const initial = {
  tenant_id:'tenant-a', work_item_id:'crm-1', owner_principal_id:'manager-1',
  title:'Contact customer', status:'OPEN', updated_at:'2026-12-03T08:00:00+00:00',
};
const after = {
  ...initial, owner_principal_id:'worker-2', updated_at:'2026-12-03T09:00:00+00:00',
};
const event = {
  tenant_id:'tenant-a', work_item_id:'crm-1', operation:'REASSIGN',
  actor_principal_id:'manager-1', recipient_principal_id:'worker-2',
  reason:'Customer team member owns the next step',
  before:initial, after,
};
const roster = {
  schema:'WILSY-CRM-ELIGIBLE-WORK-RECIPIENTS/V1',
  tenant_id:'tenant-a', next_cursor:null,
  items:[{principal_id:'worker-2', admission:'CURRENT'}],
};
const props = {
  record:initial, tenantId:'tenant-a', principalId:'manager-1',
  scopeKey:'tenant-a:manager-1:1', onVerified:vi.fn(),
};
const interact = async () => {
  fireEvent.click(screen.getByRole('button',{name:'Assign to another worker'}));
  const select = await screen.findByRole('combobox',{name:'Assign to verified worker'});
  fireEvent.change(select,{target:{value:'worker-2'}});
  fireEvent.change(screen.getByRole('textbox',{name:'CRM assignment reason'}),{
    target:{value:event.reason},
  });
  fireEvent.click(screen.getByRole('button',{name:'Reassign and verify'}));
};

beforeEach(()=>{
  vi.clearAllMocks();
  vi.stubGlobal('crypto',{randomUUID:()=> 'reassign-secure-command-1'});
  props.onVerified.mockResolvedValue(true);
});
afterEach(()=>vi.unstubAllGlobals());

describe('authenticated CRM worker handoff execution',()=>{
  it('reassigns selected worker and confirms exact source, actor audit and My Work', async()=>{
    let posted=false;
    api.get.mockImplementation(async path=>{
      if(path===root+'/eligible-recipients')return {data:roster};
      if(path===work)return {data:posted?after:initial};
      if(path===work+'/history')return {data:{
        tenant_id:'tenant-a',work_item_id:'crm-1',events:[event],
      }};
      throw Error('UNEXPECTED_ROUTE');
    });
    api.post.mockImplementation(async()=>{posted=true;return {data:after};});
    render(<CrmWorkReassignment {...props}/>);
    await interact();
    await waitFor(()=>expect(props.onVerified).toHaveBeenCalledWith(after));
    expect(api.post).toHaveBeenCalledWith(work+'/reassign',{
      recipient_principal_id:'worker-2',
      expected_updated_at:initial.updated_at,
      reason:event.reason,
    },{headers:{
      'X-Tenant-ID':'tenant-a',
      'Idempotency-Key':'reassign-secure-command-1',
    }});
    expect(await screen.findByText(/Task reassigned and verified in EOS/)).toBeTruthy();
  });

  it('refuses to confirm a source transfer without immutable actor audit', async()=>{
    let posted=false;
    api.get.mockImplementation(async path=>{
      if(path===root+'/eligible-recipients')return {data:roster};
      if(path===work)return {data:posted?after:initial};
      if(path===work+'/history')return {data:{
        tenant_id:'tenant-a',work_item_id:'crm-1',events:[],
      }};
      throw Error('UNEXPECTED_ROUTE');
    });
    api.post.mockImplementation(async()=>{posted=true;return {data:after};});
    render(<CrmWorkReassignment {...props}/>);
    await interact();
    expect((await screen.findAllByText(/CRM_REASSIGN_AUDIT_READBACK_UNVERIFIED/)).length)
      .toBeGreaterThan(0);
    expect(props.onVerified).not.toHaveBeenCalled();
    expect(screen.getByRole('textbox',{name:'CRM assignment reason'}).value)
      .toBe(event.reason);
  });

  it('disables work assignment when independent manager source denies access', async()=>{
    api.get.mockRejectedValue({response:{status:403,data:{detail:'FORBIDDEN'}}});
    render(<CrmWorkReassignment {...props}/>);
    fireEvent.click(screen.getByRole('button',{name:'Assign to another worker'}));
    expect(await screen.findByText(/current capacity cannot reassign CRM work/)).toBeTruthy();
    expect(screen.queryByRole('combobox',{name:'Assign to verified worker'})).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });

  it('recovers an acknowledged transfer after audit outage without a second write', async()=>{
    let posted=false, historyReads=0;
    api.get.mockImplementation(async path=>{
      if(path===root+'/eligible-recipients')return {data:roster};
      if(path===work)return {data:posted?after:initial};
      if(path===work+'/history'){
        historyReads+=1;
        if(historyReads===1)throw Object.assign(Error('source outage'),{
          response:{status:503,data:{detail:'OWNER_WORK_HISTORY_UNAVAILABLE'}},
        });
        return {data:{tenant_id:'tenant-a',work_item_id:'crm-1',events:[event]}};
      }
      throw Error('UNEXPECTED_ROUTE');
    });
    api.post.mockImplementation(async()=>{posted=true;return {data:after};});
    render(<CrmWorkReassignment {...props}/>);
    await interact();
    expect((await screen.findAllByText(/Reassignment is not yet independently verified/)).length)
      .toBeGreaterThan(0);
    fireEvent.click(screen.getByRole('button',{name:'Reassign and verify'}));
    await waitFor(()=>expect(props.onVerified).toHaveBeenCalledWith(after));
    expect(api.post).toHaveBeenCalledTimes(1);
    expect(await screen.findByText(/Task reassigned and verified in EOS/)).toBeTruthy();
  });
});

// ARTIFACT: client/src/__tests__/components/CrmWorkReassignment.test.jsx
// VERSION: v1.0.0-P0-AUDITED-RECIPIENT-WORKBENCH-CERT
// AUTHORITY BOUNDARY: Mock transport certifies UI state, never live EOS authority.
// TENANT POSTURE: Exact tenant and worker references only.
// FAIL-CLOSED POSTURE: Missing roster, actor audit or readback denies success.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
