/**
 * TITLE: WILSY OS Engineering catalogue UI certificate
 * VERSION: v1.0.0-ENGINEERING-CATALOGUE-UI-CERT
 * AUTHORITY: Mocked client transport only.
 * EPITOME: Verify immutable source readback, exact scope and denied mutation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/EngineeringCatalogue.test.jsx
 * COLLABORATION / OWNERSHIP: EOS Engineering catalogue and Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-ENGINEERING-CATALOGUE-UI-CERT verifies catalogue definition save and replay.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic records only.
 * TENANT BOUNDARY: Exact tenant/project/principal fixture.
 * AUTHORITY BOUNDARY: No live provider or EOS permission.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import EngineeringCatalogue from '../../components/engineering/EngineeringCatalogue.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));
const tenantId='TENANT-A',principalId='OWNER-A',projectId='prj-'+'a'.repeat(48);
const root='/projects/'+projectId+'/engineering-catalogue';
const scope={tenant_id:tenantId,principal_id:principalId,project_id:projectId};
const record={...scope,record_id:'ecr-'+'b'.repeat(48),kind:'SERVICE',name:'Production line',
  description:'Operating procedure',reference:'Plant A',related_task_id:null,state:'ACTIVE',revision:1,
  fingerprint:'c'.repeat(128)};
const result={data:{...scope,schema:'WILSY-PROJECT-ENGINEERING-RECORD/V1',record}};
const catalogue=items=>({data:{...scope,schema:'WILSY-PROJECT-ENGINEERING-CATALOGUE/V1',catalogue_revision:items.length,items}});
let saved=false,readable=true;
function mockReads(){
  api.get.mockImplementation(path=>{
    if(path===root)return Promise.resolve(catalogue(saved?[record]:[]));
    if(path===root+'/'+record.record_id+'/revisions/1')return readable?Promise.resolve(result):Promise.reject(Error('offline'));
    return Promise.reject(Error('unexpected route'));
  });
}
async function fill(){
  fireEvent.click(await screen.findByRole('button',{name:'Add engineering asset'}));
  fireEvent.change(screen.getByLabelText('Asset name'),{target:{value:record.name}});
  fireEvent.change(screen.getByLabelText('Definition, ownership and operating procedure'),{target:{value:record.description}});
  fireEvent.change(screen.getByLabelText('Descriptive reference (no credentials)'),{target:{value:record.reference}});
}
describe('Engineering catalogue',()=>{
  beforeEach(()=>{vi.resetAllMocks();saved=false;readable=true;});
  it('records and independently reads the exact immutable revision',async()=>{
    mockReads();api.post.mockImplementation(()=>{saved=true;return Promise.resolve(result);});
    render(<EngineeringCatalogue {...{tenantId,principalId,projectId}} owner allowed/>);
    await fill();fireEvent.click(screen.getByRole('button',{name:'Save catalogue definition'}));
    expect(await screen.findByText('Catalogue revision 1 independently verified.')).toBeTruthy();
    expect(api.get).toHaveBeenCalledWith(root+'/'+record.record_id+'/revisions/1',expect.objectContaining({forceNetworkRetry:true}));
    expect(await screen.findByText(/Production line · Service · Active definition/)).toBeTruthy();
  });
  it('reuses the original key after uncertain immutable readback',async()=>{
    mockReads();readable=false;api.post.mockResolvedValue(result);
    render(<EngineeringCatalogue {...{tenantId,principalId,projectId}} owner allowed/>);
    await fill();fireEvent.click(screen.getByRole('button',{name:'Save catalogue definition'}));
    expect(await screen.findByText(/Retry the same command/)).toBeTruthy();
    const key=api.post.mock.calls[0][2].headers['Idempotency-Key'];
    readable=true;saved=true;
    fireEvent.click(screen.getByRole('button',{name:'Retry catalogue command'}));
    expect(await screen.findByText('Catalogue revision 1 independently verified.')).toBeTruthy();
    expect(api.post.mock.calls[1][2].headers['Idempotency-Key']).toBe(key);
  });
  it('does not display a foreign tenant record',async()=>{
    api.get.mockResolvedValue(catalogue([{...record,tenant_id:'OTHER'}]));
    render(<EngineeringCatalogue {...{tenantId,principalId,projectId}} owner allowed/>);
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.queryByText(/Production line/)).toBeNull();
    expect(screen.queryByRole('button',{name:'Add engineering asset'})).toBeNull();
  });
  it('does not expose write controls to a participant',async()=>{
    api.get.mockResolvedValue(catalogue([record]));
    render(<EngineeringCatalogue {...{tenantId,principalId,projectId}} owner={false} allowed={false}/>);
    expect(await screen.findByText(/Production line · Service/)).toBeTruthy();
    expect(api.get.mock.calls[0][0]).toBe('/projects/'+projectId+'/my-project/engineering-catalogue');
    expect(screen.queryByRole('button',{name:'Add engineering asset'})).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });
});
/* ARTIFACT: client/src/__tests__/components/EngineeringCatalogue.test.jsx
 * VERSION: v1.0.0-ENGINEERING-CATALOGUE-UI-CERT
 * AUTHORITY BOUNDARY: Mock source only.
 * TENANT POSTURE: Synthetic tenant/project/principal.
 * FAIL-CLOSED POSTURE: Foreign or unreadable source never passes.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
