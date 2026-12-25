/**
 * TITLE: WILSY OS governed workflow execution desk
 * VERSION: v1.1.0-HOSTED-SCENARIO-TARGET
 * AUTHORITY: EOS Projects independent approval and separately enrolled provider.
 * EPITOME: Select an enrolled target, prepare exact review, dispatch once and reconcile.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringWorkflowExecution.jsx
 * COLLABORATION / OWNERSHIP: Tenant Engineering and EOS Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.1.0-HOSTED-SCENARIO-TARGET shows the exact enrolled scenario before approval and dispatch.
 * HISTORICAL CHANGELOG: v1.0.0-EXACT-APPROVAL-EXECUTION-UI connects durable workflow claims and provider observations.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No provider keys, commands or arbitrary execution targets.
 * TENANT BOUNDARY: Exact tenant, project, principal and repository revision.
 * AUTHORITY BOUNDARY: Workflow result is not live service health or production approval.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
const hex=/^[a-f0-9]{128}$/;
const taskId=/^ptk-[a-f0-9]{48}$/;
const approvalId=/^par-[a-f0-9]{48}$/;
const commandId=/^ewc-[a-f0-9]{64}$/;
const button='min-h-9 rounded-md border border-slate-400 px-3 py-1 text-sm font-semibold';
const field='min-h-9 w-full rounded-md border border-slate-400 bg-white px-2 py-1 text-sm text-slate-900';
const operationLabels={CI:'CI verification',DEPLOY:'Deployment workflow',ROLLBACK:'Rollback workflow',SCENARIO:'Hosted scenario'};
const commandStates={DISPATCH_CLAIMED:'Dispatch claimed; outcome not yet known',DISPATCH_UNCERTAIN:'Dispatch uncertain; do not repeat',RUN_IDENTIFIED:'Provider run identified'};
function errorText(error){
  const detail=error?.response?.data?.detail;
  if(detail==='ENGINEERING_GITHUB_ENROLLMENT_REQUIRED'||detail==='ENGINEERING_EXECUTION_APP_ENROLLMENT_REQUIRED')return 'GitHub App enrollment required.';
  if(detail==='ENGINEERING_EXECUTION_EXACT_INDEPENDENT_APPROVAL_REQUIRED')return 'Exact independent evidence-backed approval required.';
  if(error?.response?.status===403)return 'EOS denied current execution authority.';
  return 'Source or provider response could not be verified.';
}
/** All execution mutations are admitted independently by EOS; the browser never grants authority. */
export default function EngineeringWorkflowExecution({tenantId,principalId,projectId,record,onBusy,onOpenTask}){
  const [targets,setTargets]=useState(null),[tasks,setTasks]=useState(null),[history,setHistory]=useState(null);
  const [target,setTarget]=useState(''),[task,setTask]=useState(''),[approval,setApproval]=useState('');
  const [prepared,setPrepared]=useState(null),[reviews,setReviews]=useState(null),[error,setError]=useState('');
  const [busy,setBusy]=useState(false),[observed,setObserved]=useState(null),[refresh,setRefresh]=useState(0);
  const lock=useRef(false),alive=useRef(true);
  const headers={'X-Tenant-ID':tenantId};
  const project='/projects/'+projectId;
  const root=project+'/engineering-catalogue/'+record.record_id;
  const ledger=project+'/engineering-execution';
  function scope(data,schema){
    if(data?.schema!==schema||data.tenant_id!==tenantId||data.principal_id!==principalId||data.project_id!==projectId)throw Error('SOURCE_SCOPE_INVALID');
    return data;
  }
  function validCommand(row){
    return row?.tenant_id===tenantId&&row.project_id===projectId&&commandId.test(row.command_id||'')&&
      row.target?.record_id===record.record_id&&Object.hasOwn(commandStates,row.state)&&hex.test(row.fingerprint||'')&&row.production_certified===false;
  }
  useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
  useEffect(()=>{onBusy?.(busy);return()=>onBusy?.(false);},[busy,onBusy]);
  useEffect(()=>{
    const controller=new AbortController();
    const config={headers,forceNetworkRetry:true,signal:controller.signal};
    setTargets(null);setTasks(null);setHistory(null);setError('');
    api.get(root+'/execution-targets',config).then(({data})=>{
      if(controller.signal.aborted)return;
      scope(data,'WILSY-ENGINEERING-EXECUTION-TARGETS/V1');
      if(data.record_id!==record.record_id||data.revision!==record.revision||!Array.isArray(data.items)||!data.items.every(row=>row.tenant_id===tenantId&&row.project_id===projectId&&row.record_id===record.record_id&&row.revision===record.revision&&Object.hasOwn(operationLabels,row.operation)&&hex.test(row.target_fingerprint||'')))throw Error('TARGET_INVALID');
      setTargets(data.items);
    }).catch(failure=>{if(!controller.signal.aborted)setError(errorText(failure));});
    api.get(project+'/tasks?limit=50&offset=0',config).then(({data})=>{
      if(controller.signal.aborted)return;
      scope(data,'WILSY-PROJECT-TASK-LIST/V1');
      if(!Array.isArray(data.items)||!data.items.every(row=>row.tenant_id===tenantId&&row.project_id===projectId&&taskId.test(row.task_id||'')&&typeof row.title==='string'))throw Error('TASK_INVALID');
      setTasks(data.items.filter(row=>row.status!=='CANCELLED'));
    }).catch(failure=>{if(!controller.signal.aborted)setError(errorText(failure));});
    api.get(ledger+'?record_id='+record.record_id,config).then(({data})=>{
      if(controller.signal.aborted)return;
      scope(data,'WILSY-ENGINEERING-EXECUTION-LIST/V1');
      if(data.record_id!==record.record_id||!Array.isArray(data.items)||!data.items.every(validCommand))throw Error('HISTORY_INVALID');
      setHistory(data.items);
    }).catch(failure=>{if(!controller.signal.aborted)setError(errorText(failure));});
    return()=>controller.abort();
  },[root,project,ledger,record.revision,refresh]);
  useEffect(()=>{
    const controller=new AbortController();
    setPrepared(null);setReviews(null);setApproval('');
    if(!target||!task)return;
    const config={headers,forceNetworkRetry:true,signal:controller.signal};
    Promise.all([api.get(root+'/execution-approval?task_id='+task+'&target_fingerprint='+target,config),
      api.get(project+'/tasks/'+task+'/approvals?limit=50&offset=0',config)]).then(([a,b])=>{
      if(controller.signal.aborted)return;
      const plan=scope(a.data,'WILSY-ENGINEERING-EXECUTION-APPROVAL/V1');
      const review=scope(b.data,'WILSY-PROJECT-APPROVAL-LIST/V1');
      if(plan.record_id!==record.record_id||plan.revision!==record.revision||plan.task_id!==task||plan.target_fingerprint!==target||
        !/^ENGINEERING_EXECUTION [a-f0-9]{128}$/.test(plan.rationale||'')||review.task_id!==task||!Array.isArray(review.items))throw Error('REVIEW_INVALID');
      setPrepared(plan);
      setReviews(review.items.filter(row=>row.tenant_id===tenantId&&row.project_id===projectId&&row.task_id===task&&approvalId.test(row.approval_id||'')&&row.status==='APPROVED'&&row.rationale===plan.rationale&&row.reviewer_principal_id!==principalId&&Array.isArray(row.evidence_attachment_ids)&&row.evidence_attachment_ids.length>0));
    }).catch(failure=>{if(!controller.signal.aborted)setError(errorText(failure));});
    return()=>controller.abort();
  },[target,task,root,project,record.revision,refresh]);
  async function dispatch(){
    if(lock.current||!prepared||!reviews?.some(row=>row.approval_id===approval)||history===null)return;
    lock.current=true;setBusy(true);setError('');setObserved(null);
    try{
      const {data}=await api.post(root+'/execution',{target_fingerprint:target,task_id:task,approval_id:approval},{headers,timeout:45000});
      if(!alive.current)return;
      scope(data,'WILSY-ENGINEERING-EXECUTION-RESULT/V1');
      if(!validCommand(data.command)||data.command.approval_id!==approval||data.command.task_id!==task||data.command.target.target_fingerprint!==target)throw Error('COMMAND_INVALID');
      setObserved({command:data.command,observation:null});setRefresh(value=>value+1);
    }catch(failure){
      if(alive.current){setError(errorText(failure)+' Refresh durable command history before considering another execution.');setRefresh(value=>value+1);}
    }finally{lock.current=false;if(alive.current)setBusy(false);}
  }
  async function inspect(id){
    if(lock.current)return;
    lock.current=true;setBusy(true);setError('');setObserved(null);
    try{
      const {data}=await api.get(ledger+'/'+id,{headers,forceNetworkRetry:true,timeout:30000});
      if(!alive.current)return;
      scope(data,'WILSY-ENGINEERING-EXECUTION-RESULT/V1');
      if(!validCommand(data.command)||data.command.command_id!==id||
        (data.observation&&(data.observation.run_id!==data.command.run_id||data.observation.head_sha!==data.command.target.head_sha||data.observation.production_certified!==false)))throw Error('OBSERVATION_INVALID');
      setObserved(data);
    }catch(failure){if(alive.current)setError(errorText(failure));}
    finally{lock.current=false;if(alive.current)setBusy(false);}
  }
  const chosen=targets?.find(row=>row.target_fingerprint===target);
  const used=history?.some(row=>row.approval_id===approval);
  return <section aria-label="Governed workflow execution" className="grid gap-2 border-t border-slate-200 py-2">
    <h4 className="text-sm font-bold">Governed workflow execution</h4>
    <p className="text-xs">Only independently enrolled exact targets are available. Deployment and rollback workflows retain provider environment protection; a successful run does not verify live recovery.</p>
    {error&&<p role="alert" data-tenant-eng-state="danger">{error}</p>}
    {targets?.length===0?<p data-tenant-eng-state="attention">No execution targets enrolled for this repository revision.</p>:targets===null?<p role="status">Execution targets not yet verified.</p>:<>
      <label>Enrolled workflow target<select className={field} disabled={busy} value={target} onChange={event=>{setPrepared(null);setReviews(null);setApproval('');setTarget(event.target.value);}}>
        <option value="">Select an exact target</option>{targets.map(row=><option key={row.target_fingerprint} value={row.target_fingerprint}>{operationLabels[row.operation]}{row.scenario?' · '+row.scenario:''} · {row.workflow_path} · {row.head_sha.slice(0,12)}</option>)}</select></label>
      {chosen&&<p className="break-all text-xs">Exact commit {chosen.head_sha}{chosen.scenario?' · Scenario '+chosen.scenario:''}{chosen.environment?' · Environment '+chosen.environment:''}{chosen.artifact_digest?' · Artifact '+chosen.artifact_digest:''}</p>}
      <label>Project task (first 50)<select className={field} disabled={busy||tasks===null} value={task} onChange={event=>{setPrepared(null);setReviews(null);setApproval('');setTask(event.target.value);}}>
        <option value="">Select work requiring independent review</option>{tasks?.map(row=><option key={row.task_id} value={row.task_id}>{row.title}</option>)}</select></label>
      {prepared&&<><label>Exact approval rationale<textarea readOnly rows={3} className={field} value={prepared.rationale}/></label>
        <p className="text-xs">Use this exact rationale in the linked Projects task approval request, with independent reviewer and cleared evidence.</p>
        <button type="button" className={button} disabled={busy} onClick={()=>onOpenTask?.(projectId,task)}>Open task and independent review</button>
        <label>Approved exact review<select className={field} disabled={busy||reviews===null} value={approval} onChange={event=>setApproval(event.target.value)}>
          <option value="">Select an independently approved review</option>{reviews?.map(row=><option key={row.approval_id} value={row.approval_id}>{row.approval_id.slice(0,16)} · approved</option>)}</select></label>
        {reviews?.length===0&&<p data-tenant-eng-state="attention">Exact approved review with evidence not yet returned.</p>}
        <button type="button" className={button} disabled={busy||!approval||history===null||used} onClick={()=>void dispatch()}>{used?'Approval already consumed':busy?'Checking source…':'Dispatch approved workflow'}</button>
      </>}
    </>}
    <div className="flex flex-wrap gap-2 items-center"><strong>Recent durable commands</strong><button type="button" className={button} disabled={busy} onClick={()=>setRefresh(value=>value+1)}>Refresh execution sources</button></div>
    {history===null?<p>Command history not verified.</p>:history.length===0?<p>No commands on this verified page.</p>:history.map(row=><div className="flex flex-wrap items-center gap-2" key={row.command_id}>
      <span>{operationLabels[row.target.operation]||'Workflow'} · <span data-tenant-eng-state={row.state==='RUN_IDENTIFIED'?'progress':'attention'}>{commandStates[row.state]}</span></span>
      <button type="button" className={button} disabled={busy} onClick={()=>void inspect(row.command_id)}>Inspect command</button></div>)}
    {observed&&<div className="grid gap-1 break-all text-xs">
      <p>Command {observed.command.command_id} · <span data-tenant-eng-state={observed.command.state==='RUN_IDENTIFIED'?'progress':'attention'}>{commandStates[observed.command.state]}</span></p>
      {observed.observation&&<p>Run {observed.observation.run_id} · <span data-tenant-eng-state={observed.observation.status!=='completed'?'progress':observed.observation.conclusion==='success'?'success':'danger'}>{observed.observation.conclusion||observed.observation.status}</span> · exact commit {observed.observation.head_sha}</p>}
      <p>Production certification is not asserted.</p></div>}
  </section>;
}
/* ARTIFACT: client/src/components/engineering/EngineeringWorkflowExecution.jsx
 * VERSION: v1.1.0-HOSTED-SCENARIO-TARGET
 * AUTHORITY BOUNDARY: EOS independent approval and exact enrollment.
 * TENANT POSTURE: Exact authenticated project and repository.
 * FAIL-CLOSED POSTURE: No execution without exact current reviewed target.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
