/**
 * TITLE: WILSY OS Engineering department settings regression certificate
 * VERSION: v1.0.0-DEPARTMENT-SETTINGS-CERT
 * AUTHORITY: Synthetic React regression evidence only.
 * EPITOME: Verify named multi-department configuration, exact readback and read-only uncertainty recovery.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/EngineeringDepartmentSettings.test.jsx
 * COLLABORATION / OWNERSHIP: EngineeringDepartmentSettings and Projects API contracts.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-DEPARTMENT-SETTINGS-CERT covers success, pending, denied, foreign scope, duplicate names, mixed state and unconfirmed command reconciliation without replay.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic fixtures; no real data or secrets.
 * TENANT BOUNDARY: Exact caller tenant/principal and foreign response rejection.
 * AUTHORITY BOUNDARY: Mock API evidence grants no actual authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {afterEach,beforeEach,describe,expect,it,vi} from 'vitest';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import Settings from '../../components/engineering/EngineeringDepartmentSettings.jsx';
import api from '../../services/api.js';
vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));
const tenant='department-tenant',principal='department-owner';
const first='dept-'+'a'.repeat(32),second='dept-'+'b'.repeat(32),hash='c'.repeat(128);
const response=(changes={})=>({schema:'WILSY-ENGINEERING-DEPARTMENT-CONFIGURATION/V1',tenant_id:tenant,principal_id:principal,
  items:[{department_id:first,name:'Systems',revision:1,status:'ACTIVE',designation:null},
    {department_id:second,name:'Systems',revision:2,status:'ACTIVE',designation:{enabled:true,department_revision:2,evidence_ref:hash}}],receipt:null,...changes});
const mount=()=>render(<div data-hq-engineering-desk="true"><Settings tenantId={tenant} principalId={principal}/></div>);
beforeEach(()=>{api.get.mockReset();api.post.mockReset();api.get.mockResolvedValue({data:response()});});
afterEach(cleanup);
describe('Engineering department settings',()=>{
  it('distinguishes duplicate names and keeps pending designation separate from a verified department',async()=>{
    mount();await screen.findByRole('combobox',{name:'Department to designate'});
    expect(screen.getByRole('option',{name:'Systems · aaaaaaaa'})).toBeTruthy();
    expect(screen.getByRole('option',{name:'Systems · bbbbbbbb'})).toBeTruthy();
    fireEvent.change(screen.getByRole('combobox'),{target:{value:first}});
    expect(screen.getByText('Engineering designation required').dataset.engineeringSemantic).toBe('attention');
    fireEvent.change(screen.getByRole('combobox'),{target:{value:second}});
    expect(screen.getByText('Designated for Engineering').dataset.engineeringSemantic).toBe('success');
    expect(screen.getByRole('button',{name:'Remove Engineering designation'})).toBeTruthy();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('requires exact immutable receipt and current designation before success',async()=>{
    mount();await screen.findByRole('combobox');
    fireEvent.change(screen.getByRole('combobox'),{target:{value:first}});
    api.post.mockImplementation(async(path,body,config)=>{
      expect(path).toBe('/projects/departments/'+first+'/operating-workspaces/engineering');
      expect(body).toEqual({expected_revision:1,enabled:true});
      const key=config.headers['Idempotency-Key'];
      api.get.mockResolvedValue({data:response({items:[{department_id:first,name:'Systems',revision:2,status:'ACTIVE',
        designation:{enabled:true,department_revision:2,evidence_ref:hash}}],
        receipt:{department_id:first,department_revision:2,enabled:true,command_id:key,evidence_ref:hash}})});
      return {data:{}};
    });
    fireEvent.click(screen.getByRole('button',{name:'Designate for Engineering'}));
    const success=await screen.findByText('Engineering designation saved and independently verified.');
    expect(success.dataset.engineeringSemantic).toBe('success');
    expect(api.post).toHaveBeenCalledTimes(1);
    expect(api.get.mock.lastCall[1].headers['Idempotency-Key']).toBe(api.post.mock.calls[0][2].headers['Idempotency-Key']);
  });
  it('reconciles a lost response by GET and never replays a possibly committed command',async()=>{
    api.post.mockRejectedValue(Error('transport disconnected'));
    mount();await screen.findByRole('combobox');
    fireEvent.change(screen.getByRole('combobox'),{target:{value:first}});
    fireEvent.click(screen.getByRole('button',{name:'Designate for Engineering'}));
    expect((await screen.findByText(/Command outcome unverified. Use Reconcile/)).dataset.engineeringSemantic).toBe('danger');
    fireEvent.click(screen.getByRole('button',{name:'Reconcile designation'}));
    expect((await screen.findByText('Command outcome unverified. Reconcile before another change.')).dataset.engineeringSemantic).toBe('attention');
    expect(api.post).toHaveBeenCalledTimes(1);
    expect(api.get.mock.calls.length).toBe(2);
    expect(screen.getByRole('button',{name:'Designate for Engineering'})).toBeDisabled();
  });
  it.each([{response:{status:403}},{response:{status:503}}])('keeps denied/unavailable source red without an empty configuration claim',async error=>{
    api.get.mockRejectedValue(error);mount();
    await waitFor(()=>expect(screen.getByRole('status').dataset.engineeringSemantic).toBe('danger'));
    expect(screen.queryByRole('combobox')).toBeNull();expect(api.post).not.toHaveBeenCalled();
  });
  it('rejects a foreign tenant before rendering department names',async()=>{
    api.get.mockResolvedValue({data:response({tenant_id:'foreign'})});mount();
    await screen.findByText(/Department source unavailable or evidence invalid/);
    expect(screen.queryByRole('option',{name:/Systems/})).toBeNull();expect(api.post).not.toHaveBeenCalled();
  });
});
/* ARTIFACT: EngineeringDepartmentSettings.test.jsx
 * VERSION: v1.0.0-DEPARTMENT-SETTINGS-CERT
 * AUTHORITY BOUNDARY: Synthetic test assertions only.
 * TENANT POSTURE: Foreign responses fail closed.
 * FAIL-CLOSED POSTURE: Success requires receipt/current parity; uncertainty never triggers replay.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
