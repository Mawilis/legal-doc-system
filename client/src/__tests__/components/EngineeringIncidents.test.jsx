/**
 * TITLE: WILSY OS Engineering incident UI certificate
 * VERSION: v1.0.0-INCIDENT-UI-CERT
 * AUTHORITY: Mocked client transport only.
 * EPITOME: Verify report source readback, denied transition and tenant scope.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/EngineeringIncidents.test.jsx
 * COLLABORATION / OWNERSHIP: Tenant Engineering and Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-INCIDENT-UI-CERT verifies exact source incident report and denial recovery.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic records only.
 * TENANT BOUNDARY: Exact synthetic tenant, principal and project.
 * AUTHORITY BOUNDARY: Mocked source; no provider or real permission.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,within} from '@testing-library/react';
import EngineeringIncidents from '../../components/engineering/EngineeringIncidents.jsx';
import api from '../../services/api.js';
vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));
const tenantId='TENANT-A',principalId='OWNER-A',projectId='prj-'+'a'.repeat(48);
const root='/projects/'+projectId+'/engineering-incidents';
const scope={tenant_id:tenantId,principal_id:principalId,project_id:projectId};
const row={...scope,incident_id:'ein-'+'b'.repeat(48),revision:1,title:'Line stopped',description:'Operator observation',
  severity:'MEDIUM',reason:'Reported by operator',state:'REPORTED',task_id:null,fingerprint:'c'.repeat(128)};
const list=items=>({data:{...scope,schema:'WILSY-PROJECT-ENGINEERING-INCIDENT-LIST/V1',items,limit:50,offset:0,has_more:false}});
const result={data:{...scope,schema:'WILSY-PROJECT-ENGINEERING-INCIDENT-RESULT/V1',record:row}};
describe('Engineering incident source',()=>{
  beforeEach(()=>vi.resetAllMocks());
  it('requires immutable readback before confirming a reported incident',async()=>{
    let saved=false;
    api.get.mockImplementation(path=>Promise.resolve(path.includes('/revisions/')?result:list(saved?[row]:[])));
    api.post.mockImplementation(()=>{saved=true;return Promise.resolve(result);});
    render(<EngineeringIncidents {...{tenantId,principalId,projectId}} owner allowed/>);
    fireEvent.click(await screen.findByRole('button',{name:'Report incident'}));
    fireEvent.change(screen.getByLabelText('Incident title'),{target:{value:row.title}});
    fireEvent.change(screen.getByLabelText('Reported observation'),{target:{value:row.description}});
    fireEvent.change(screen.getByLabelText('Action reason'),{target:{value:row.reason}});
    fireEvent.click(screen.getByRole('button',{name:'Record incident action'}));
    expect(await screen.findByText('Reported · revision independently verified.')).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith(root+'/'+row.incident_id+'/revisions/1',expect.objectContaining({forceNetworkRetry:true}));
  });
  it('does not expose foreign incidents or owner commands',async()=>{
    api.get.mockResolvedValue(list([{...row,tenant_id:'FOREIGN'}]));
    render(<EngineeringIncidents {...{tenantId,principalId,projectId}} owner allowed/>);
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.queryByText('Line stopped')).toBeNull();
    expect(screen.queryByRole('button',{name:'Report incident'})).toBeNull();
  });
  it('allows correction after a definite source rejection',async()=>{
    api.get.mockResolvedValue(list([row]));
    api.post.mockRejectedValue({response:{status:409,data:{detail:'ENGINEERING_INCIDENT_TRANSITION_DENIED'}}});
    render(<EngineeringIncidents {...{tenantId,principalId,projectId}} owner allowed/>);
    fireEvent.click(await screen.findByText(/Line stopped/));
    fireEvent.click(screen.getByRole('button',{name:'Record triage'}));
    fireEvent.change(screen.getByLabelText('Action reason'),{target:{value:'Investigated the outage'}});
    fireEvent.click(screen.getByRole('button',{name:'Record incident action'}));
    expect(await screen.findByText(/Correct the rejected action/)).toBeTruthy();
    expect(screen.getByRole('button',{name:'Cancel incident edit'})).not.toBeDisabled();
  });
});
/* ARTIFACT: client/src/__tests__/components/EngineeringIncidents.test.jsx
 * VERSION: v1.0.0-INCIDENT-UI-CERT
 * AUTHORITY BOUNDARY: Mock source only.
 * TENANT POSTURE: Synthetic exact tenant/project.
 * FAIL-CLOSED POSTURE: Foreign and unverified incidents do not pass.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
