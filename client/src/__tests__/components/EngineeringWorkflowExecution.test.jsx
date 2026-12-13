/**
 * TITLE: WILSY OS governed workflow execution UI certificate
 * VERSION: v1.0.0-EXECUTION-UI-CERT
 * AUTHORITY: Synthetic mocked transport tests only.
 * EPITOME: Verify exact approval selection, durable execution and foreign-source denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/EngineeringWorkflowExecution.test.jsx
 * COLLABORATION / OWNERSHIP: EOS Engineering and canonical Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-EXECUTION-UI-CERT verifies the exact independent review gate and durable command readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Mock synthetic records; no provider keys or network.
 * TENANT BOUNDARY: Exact synthetic tenant/project/principal.
 * AUTHORITY BOUNDARY: No real workflow, provider permission or deployment.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import {beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import EngineeringWorkflowExecution from '../../components/engineering/EngineeringWorkflowExecution.jsx';
import api from '../../services/api.js';

vi.mock('../../services/api.js',()=>({default:{get:vi.fn(),post:vi.fn()}}));
const tenantId='TENANT-A',principalId='OWNER-A',projectId='prj-'+'a'.repeat(48);
const record={record_id:'ecr-'+'b'.repeat(48),revision:1};
const scope={tenant_id:tenantId,principal_id:principalId,project_id:projectId};
const project='/projects/'+projectId;
const root=project+'/engineering-catalogue/'+record.record_id;
const ledger=project+'/engineering-execution';
const target={...scope,...record,target_fingerprint:'c'.repeat(128),operation:'SCENARIO',
  scenario:'pos-operations',workflow_path:'.github/workflows/scenario.yml',head_sha:'d'.repeat(40),environment:null,artifact_digest:null};
const task={...scope,task_id:'ptk-'+'e'.repeat(48),title:'POS acceptance',status:'IN_PROGRESS'};
const rationale='ENGINEERING_EXECUTION '+'f'.repeat(128);
const review={...scope,task_id:task.task_id,approval_id:'par-'+'a'.repeat(48),status:'APPROVED',
  rationale,reviewer_principal_id:'REVIEWER-A',evidence_attachment_ids:['pat-'+'b'.repeat(48)]};
const command={...scope,command_id:'ewc-'+'c'.repeat(64),target,approval_id:review.approval_id,
  task_id:task.task_id,fingerprint:'d'.repeat(128),state:'RUN_IDENTIFIED',run_id:12,production_certified:false};
const reply=(schema,rest)=>({data:{...scope,schema,...rest}});
let saved=false;
function mockReads(reviewRows=[review],targetRows=[target]){
  api.get.mockImplementation(path=>{
    if(path===root+'/execution-targets')return Promise.resolve(reply('WILSY-ENGINEERING-EXECUTION-TARGETS/V1',{...record,items:targetRows}));
    if(path===project+'/tasks?limit=50&offset=0')return Promise.resolve(reply('WILSY-PROJECT-TASK-LIST/V1',{items:[task]}));
    if(path.startsWith(root+'/execution-approval?'))return Promise.resolve(reply('WILSY-ENGINEERING-EXECUTION-APPROVAL/V1',
      {...record,task_id:task.task_id,target_fingerprint:target.target_fingerprint,rationale}));
    if(path.includes('/approvals?'))return Promise.resolve(reply('WILSY-PROJECT-APPROVAL-LIST/V1',{task_id:task.task_id,items:reviewRows}));
    if(path.startsWith(ledger+'?'))return Promise.resolve(reply('WILSY-ENGINEERING-EXECUTION-LIST/V1',{record_id:record.record_id,items:saved?[command]:[]}));
    if(path===ledger+'/'+command.command_id)return Promise.resolve(reply('WILSY-ENGINEERING-EXECUTION-RESULT/V1',
      {command,observation:{run_id:12,head_sha:target.head_sha,status:'completed',conclusion:'success',production_certified:false}}));
    return Promise.reject(Error('unexpected path'));
  });
}
async function prepare(){
  await screen.findByRole('option',{name:/Hosted scenario · pos-operations/});
  await screen.findByRole('option',{name:task.title});
  fireEvent.change(screen.getByLabelText('Enrolled workflow target'),{target:{value:target.target_fingerprint}});
  fireEvent.change(screen.getByLabelText('Project task (first 50)'),{target:{value:task.task_id}});
  await screen.findByLabelText('Exact approval rationale');
}
describe('governed workflow execution',()=>{
  beforeEach(()=>{vi.resetAllMocks();saved=false;});
  it('dispatches only an exact independently approved target and reads durable provider evidence',async()=>{
    mockReads();
    api.post.mockImplementation(()=>{saved=true;return Promise.resolve(reply('WILSY-ENGINEERING-EXECUTION-RESULT/V1',{command}));});
    render(<EngineeringWorkflowExecution {...{tenantId,principalId,projectId,record}}/>);
    await prepare();
    expect(screen.getByRole('button',{name:'Dispatch approved workflow'})).toBeDisabled();
    fireEvent.change(screen.getByLabelText('Approved exact review'),{target:{value:review.approval_id}});
    const dispatch=screen.getByRole('button',{name:'Dispatch approved workflow'});
    await waitFor(()=>expect(dispatch).toBeEnabled());
    fireEvent.click(dispatch);
    await waitFor(()=>expect(api.post).toHaveBeenCalledWith(root+'/execution',{target_fingerprint:target.target_fingerprint,
      task_id:task.task_id,approval_id:review.approval_id},expect.objectContaining({timeout:45000})));
    fireEvent.click(await screen.findByRole('button',{name:'Inspect command'}));
    expect(await screen.findByText('success')).toBeTruthy();
    expect(screen.getByText('Production certification is not asserted.')).toBeTruthy();
    expect(api.post).toHaveBeenCalledTimes(1);
  });
  it('rejects unrelated or self-approved review without dispatch',async()=>{
    mockReads([{...review,rationale:'unrelated'},{...review,reviewer_principal_id:principalId}]);
    render(<EngineeringWorkflowExecution {...{tenantId,principalId,projectId,record}}/>);
    await prepare();
    expect(await screen.findByText('Exact approved review with evidence not yet returned.')).toBeTruthy();
    expect(screen.getByRole('button',{name:'Dispatch approved workflow'})).toBeDisabled();
    expect(api.post).not.toHaveBeenCalled();
  });
  it('rejects a foreign enrolled target',async()=>{
    mockReads([review],[{...target,tenant_id:'FOREIGN'}]);
    render(<EngineeringWorkflowExecution {...{tenantId,principalId,projectId,record}}/>);
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.queryByRole('option',{name:/Hosted scenario/})).toBeNull();
    expect(api.post).not.toHaveBeenCalled();
  });
});
/* ARTIFACT: client/src/__tests__/components/EngineeringWorkflowExecution.test.jsx
 * VERSION: v1.0.0-EXECUTION-UI-CERT
 * AUTHORITY BOUNDARY: Mocked transport only.
 * TENANT POSTURE: Exact synthetic tenant/project.
 * FAIL-CLOSED POSTURE: Unapproved, self-approved or foreign targets cannot dispatch.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
