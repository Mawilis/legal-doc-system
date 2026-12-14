/**
 * TITLE: WILSY OS tenant Engineering project source acceptance
 * VERSION: v1.2.0-OBSERVABLE-REFRESH-CERT
 * AUTHORITY: Client regression tests only.
 * EPITOME: Prove exact scope, source-backed work creation, retry and denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/TenantEngineeringWork.test.jsx
 * COLLABORATION / OWNERSHIP: Engineering and canonical Projects UI integration.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.2.0-OBSERVABLE-REFRESH-CERT checks project source filtering, direct repository entry and protection of unfinished task edits.
 * CHANGELOG: v1.2.0-OBSERVABLE-REFRESH-CERT verifies immediate pending feedback, duplicate request exclusion, independent success and replacement of stale success on failure.
 * HISTORICAL CHANGELOG: v1.0.0-TENANT-ENGINEERING-SOURCE-CERT verifies owner intake, foreign-source denial and participant read-only access.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Mocked synthetic actors and transport only.
 * TENANT BOUNDARY: No real tenant data.
 * AUTHORITY BOUNDARY: Tests grant no EOS capability.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import TenantEngineeringWork from '../../components/engineering/TenantEngineeringWork.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));
const tenant='TENANT-ENGINEERING',principal='ENGINEER-1';
const projectId='prj-'+'a'.repeat(48),taskId='ptk-'+'b'.repeat(48);
const scope={tenant_id:tenant,principal_id:principal};
const project={tenant_id:tenant,project_id:projectId,name:'Manufacturing systems',revision:1};
const task={tenant_id:tenant,project_id:projectId,task_id:taskId,title:'Incident remediation: Repair fixture',revision:1,status:'TODO',fingerprint:'c'.repeat(128)};
const envelope=(schema,rest)=>({data:{schema,...scope,...rest}});
let saved=false;
function mockOwner(){
  api.get.mockImplementation(path=>{
    if(path.startsWith('/projects?'))return Promise.resolve(envelope('WILSY-PROJECT-LIST/V1',{items:[project],has_more:false}));
    if(path.endsWith('/task-action-capabilities'))return Promise.resolve(envelope('WILSY-PROJECT-TASK-ACTION-CAPABILITIES/V1',{project_id:projectId,can_edit:true}));
    if(path.includes('/tasks?'))return Promise.resolve(envelope('WILSY-PROJECT-TASK-LIST/V1',{project_id:projectId,items:saved?[task]:[],has_more:false}));
    return Promise.reject(Error('unexpected route'));
  });
}
async function open(){
  await screen.findByRole('option',{name:'Manufacturing systems'});
  fireEvent.change(screen.getByRole('combobox',{name:'Engineering project'}),{target:{value:projectId}});
}
async function fill(){
  await open();
  fireEvent.click(await screen.findByRole('button',{name:'Create engineering task'}));
  fireEvent.change(screen.getByLabelText('Category'),{target:{value:'Incident remediation'}});
  fireEvent.change(screen.getByLabelText('Title'),{target:{value:'Repair fixture'}});
  fireEvent.change(screen.getByLabelText('Work description and acceptance criteria'),{target:{value:'Investigate the test fixture and verify recovery.'}});
}
describe('tenant Engineering source work',()=>{
  beforeEach(()=>{vi.resetAllMocks();saved=false;});
  it('announces source refresh immediately, prevents duplicate reads and verifies success',async()=>{
    mockOwner();render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner/>);
    await screen.findByRole('option',{name:'Manufacturing systems'});
    let release;api.get.mockImplementation(()=>new Promise(resolve=>{release=resolve;}));
    const button=screen.getByRole('button',{name:'Refresh engineering source'});
    fireEvent.click(button);fireEvent.click(button);
    expect(screen.getByRole('button',{name:'Refreshing engineering source…'}).disabled).toBe(true);
    expect(screen.getByText('Checking current engineering source…')).toBeTruthy();
    expect(api.get.mock.calls.filter(([path])=>path.startsWith('/projects?'))).toHaveLength(2);
    release(envelope('WILSY-PROJECT-LIST/V1',{items:[project],has_more:false}));
    expect(await screen.findByText('Engineering source refreshed and verified.')).toBeTruthy();
  });
  it('clears earlier refresh success when the next source refresh fails',async()=>{
    mockOwner();render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner/>);
    await screen.findByRole('option',{name:'Manufacturing systems'});
    fireEvent.click(screen.getByRole('button',{name:'Refresh engineering source'}));
    await screen.findByText('Engineering source refreshed and verified.');
    api.get.mockRejectedValue({response:{status:503}});
    fireEvent.click(screen.getByRole('button',{name:'Refresh engineering source'}));
    await screen.findByText('Engineering source refresh failed. Retry when the source is available.');
    expect(screen.queryByText('Engineering source refreshed and verified.')).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('keeps unfinished task edits intact and opens the canonical repository view after cancel',async()=>{
    mockOwner();
    const original=api.get.getMockImplementation();
    api.get.mockImplementation(path=>path.endsWith('/engineering-catalogue')?
      Promise.resolve(envelope('WILSY-PROJECT-ENGINEERING-CATALOGUE/V1',{project_id:projectId,catalogue_revision:0,items:[]})):original(path));
    render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner/>);
    await fill();
    expect(screen.getByRole('button',{name:'Repositories & CI'})).toBeDisabled();
    expect(screen.getByRole('combobox',{name:'Engineering project'})).toBeDisabled();
    fireEvent.click(screen.getByRole('button',{name:'Cancel',exact:true}));
    fireEvent.click(screen.getByRole('button',{name:'Repositories & CI'}));
    expect(await screen.findByRole('heading',{name:'Repositories & CI'})).toBeTruthy();
    expect(await screen.findByRole('button',{name:'Add repository'})).toBeTruthy();
    expect(api.get.mock.calls.some(([path])=>path==='/projects/'+projectId+'/engineering-catalogue')).toBe(true);
    expect(api.post).not.toHaveBeenCalled();
  });
  it('creates a project-native engineering task and requires independent readback',async()=>{
    mockOwner();
    api.post.mockImplementation(()=>{saved=true;return Promise.resolve(envelope('WILSY-PROJECT-TASK-RESULT/V1',{project_id:projectId,task}));});
    const openTask=vi.fn();
    render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner onOpenTask={openTask}/>);
    await fill();fireEvent.click(screen.getByRole('button',{name:'Save to EOS'}));
    expect(await screen.findByText(/Task recorded and independently verified/)).toBeTruthy();
    expect(api.post).toHaveBeenCalledWith('/projects/'+projectId+'/tasks',
      {kind:'TASK',title:task.title,description:'Investigate the test fixture and verify recovery.'},
      expect.objectContaining({headers:{'X-Tenant-ID':tenant,'Idempotency-Key':expect.any(String)}}));
    fireEvent.click(await screen.findByRole('button',{name:'Open task'}));
    expect(openTask).toHaveBeenCalledWith(projectId,taskId);
  });
  it('retains the command key when a committed response cannot be read back',async()=>{
    mockOwner();
    api.post.mockResolvedValue(envelope('WILSY-PROJECT-TASK-RESULT/V1',{project_id:projectId,task}));
    render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner/>);
    await fill();fireEvent.click(screen.getByRole('button',{name:'Save to EOS'}));
    expect(await screen.findByText(/Retry the same submission/)).toBeTruthy();
    const key=api.post.mock.calls[0][2].headers['Idempotency-Key'];
    saved=true;
    fireEvent.click(screen.getByRole('button',{name:'Retry same submission'}));
    expect(await screen.findByText(/Task recorded and independently verified/)).toBeTruthy();
    expect(api.post.mock.calls[1][2].headers['Idempotency-Key']).toBe(key);
  });
  it('rejects another tenant project before loading its records',async()=>{
    api.get.mockResolvedValue(envelope('WILSY-PROJECT-LIST/V1',{items:[{...project,tenant_id:'FOREIGN'}],has_more:false}));
    render(<TenantEngineeringWork tenantId={tenant} principalId={principal} owner/>);
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.queryByText('Manufacturing systems')).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('loads only the assigned project for a participant and grants no owner write action',async()=>{
    api.get.mockImplementation(path=>{
      if(path.startsWith('/projects/my-projects?'))return Promise.resolve(envelope('WILSY-PROJECT-MY-PROJECTS/V1',{items:[{project,participation:{tenant_id:tenant,project_id:projectId,principal_id:principal,role:'CONTRIBUTOR'}}],has_more:false}));
      if(path.includes('/my-project/tasks?'))return Promise.resolve(envelope('WILSY-PROJECT-TASK-LIST/V1',{project_id:projectId,items:[task],has_more:false}));
      return Promise.reject(Error('unexpected route'));
    });
    render(<TenantEngineeringWork tenantId={tenant} principalId={principal}/>);
    await open();
    expect(await screen.findByText(task.title)).toBeTruthy();
    expect(screen.queryByRole('button',{name:'Create engineering task'})).toBeNull();
    expect(api.get.mock.calls.every(([path])=>path.includes('/my-project'))).toBe(true);
    expect(api.post).not.toHaveBeenCalled();
  });
});
/* ARTIFACT: client/src/__tests__/components/TenantEngineeringWork.test.jsx
 * VERSION: v1.2.0-OBSERVABLE-REFRESH-CERT
 * AUTHORITY BOUNDARY: Mock API only.
 * TENANT POSTURE: Synthetic exact tenant and principal.
 * FAIL-CLOSED POSTURE: Foreign records and unverified receipts do not pass.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
