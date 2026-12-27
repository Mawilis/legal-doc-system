/**
 * TITLE: WILSY OS project Engineering catalogue editor
 * VERSION: v1.3.0-DIRECT-REPOSITORY-VIEW
 * AUTHORITY: Existing EOS project catalogue, current IAM and immutable revision readback.
 * EPITOME: Create and revise typed Engineering definitions within the selected tenant project.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringCatalogue.jsx
 * COLLABORATION / OWNERSHIP: Tenant Engineering and EOS Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.3.0-DIRECT-REPOSITORY-VIEW exposes a repository-only presentation of the canonical asset source and protects unfinished edits from parent tool changes.
 * HISTORICAL CHANGELOG: v1.2.0-GOVERNED-WORKFLOW-ENTRY mounts explicit exact-target execution and source approval preparation for owner capacity.
 * HISTORICAL CHANGELOG: v1.1.0-GITHUB-PROVIDER-READ adds explicit live repository and CI observation for enrolled records without allowing execution.
 * HISTORICAL CHANGELOG: v1.0.0-ENGINEERING-CATALOGUE-EDITOR adds source-bound catalogue read, create, revision and archive.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: References are descriptive; no secret capture or remote execution.
 * TENANT BOUNDARY: Exact tenant/principal/project on every source response.
 * AUTHORITY BOUNDARY: Definitions never prove provider health, test success or release.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
import EngineeringWorkflowExecution from './EngineeringWorkflowExecution.jsx';

const KINDS={SERVICE:'Service',ENVIRONMENT:'Environment',REPOSITORY:'Repository',PIPELINE:'Pipeline',RUNBOOK:'Runbook'};
const ID=/^ecr-[a-f0-9]{48}$/;
const DIGEST=/^[a-f0-9]{128}$/;
const blank={record_id:null,expected_revision:0,kind:'SERVICE',name:'',description:'',reference:'',related_task_id:null,state:'ACTIVE'};
const field='min-h-9 w-full rounded-md border border-slate-400 bg-white px-2 py-1 text-sm text-slate-900';
const button='min-h-9 rounded-md border border-slate-400 px-3 py-1 text-sm font-semibold';
function assertScope(data,schema,tenant,principal,project){
  if(data?.schema!==schema||data.tenant_id!==tenant||data.principal_id!==principal||data.project_id!==project)
    throw Error('ENGINEERING_CATALOGUE_SCOPE_INVALID');
  return data;
}
function validRecord(row,tenant,project){
  return row?.tenant_id===tenant&&row.project_id===project&&ID.test(row.record_id||'')&&
    Object.hasOwn(KINDS,row.kind)&&['ACTIVE','ARCHIVED'].includes(row.state)&&
    Number.isSafeInteger(row.revision)&&row.revision>=1&&DIGEST.test(row.fingerprint||'')&&
    ['name','description','reference'].every(key=>typeof row[key]==='string')&&
    (row.related_task_id===null||/^ptk-[a-f0-9]{48}$/.test(row.related_task_id||''));
}
function reason(error){
  return error?.response?.status===403?'EOS denied current catalogue authority.':
    error?.response?.status===409?'The revision or command conflicts with source state.':
    'Catalogue source or receipt unavailable.';
}
/** Mount only inside an exact authenticated project and capacity; server rechecks every command. */
export default function EngineeringCatalogue({tenantId,principalId,projectId,owner,allowed,onBlocked,onOpenTask,repositoryOnly=false}){
  const [rows,setRows]=useState(null),[error,setError]=useState(''),[draft,setDraft]=useState(null);
  const [filter,setFilter]=useState(''),[showArchived,setShowArchived]=useState(false);
  const [busy,setBusy]=useState(false),[outcome,setOutcome]=useState(null),[refresh,setRefresh]=useState(0);
  const [provider,setProvider]=useState(null);
  const [executionRecord,setExecutionRecord]=useState(null);
  const [executionBusy,setExecutionBusy]=useState(false);
  const providerRequest=useRef(null);
  const pending=useRef(null),inflight=useRef(false),alive=useRef(true);
  const headers={'X-Tenant-ID':tenantId};
  const root='/projects/'+projectId+(owner?'':'/my-project')+'/engineering-catalogue';
  const identity=JSON.stringify([tenantId,principalId,projectId,owner]);
  const current=useRef(identity);current.current=identity;
  useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
  useEffect(()=>{onBlocked?.(busy||Boolean(pending.current)||executionBusy||Boolean(draft));return()=>onBlocked?.(false);},[busy,outcome,onBlocked,executionBusy,draft]);
  useEffect(()=>{
    const controller=new AbortController();
    setRows(null);setError('');setProvider(null);setExecutionRecord(null);providerRequest.current?.abort();
    api.get(root,{headers,forceNetworkRetry:true,signal:controller.signal}).then(({data})=>{
      if(controller.signal.aborted)return;
      assertScope(data,'WILSY-PROJECT-ENGINEERING-CATALOGUE/V1',tenantId,principalId,projectId);
      if(!Number.isSafeInteger(data.catalogue_revision)||data.catalogue_revision<0||
        !Array.isArray(data.items)||data.items.length>100||
        !data.items.every(row=>validRecord(row,tenantId,projectId))||
        new Set(data.items.map(row=>row.record_id)).size!==data.items.length)throw Error('CATALOGUE_INVALID');
      setRows(data.items);
    }).catch(failure=>{if(!controller.signal.aborted){setRows(null);setError(reason(failure));}});
    return()=>{controller.abort();providerRequest.current?.abort();};
  },[root,tenantId,principalId,projectId,refresh]);
  async function inspectRepository(row){
    providerRequest.current?.abort();
    const controller=new AbortController();providerRequest.current=controller;
    setProvider({id:row.record_id,revision:row.revision,state:'loading'});
    try{
      const {data}=await api.get(root+'/'+row.record_id+'/github',{headers,forceNetworkRetry:true,signal:controller.signal,timeout:35000});
      if(controller.signal.aborted||!alive.current||current.current!==identity)return;
      assertScope(data,'WILSY-ENGINEERING-GITHUB-OBSERVATION/V1',tenantId,principalId,projectId);
      const value=data.observation;
      if(data.record_id!==row.record_id||data.revision!==row.revision||data.fingerprint!==row.fingerprint||data.execution_authorized!==false||data.production_certified!==false||!value||!['branches','pull_requests','workflow_runs'].every(key=>Array.isArray(value[key])&&value[key].length<=10))throw Error('PROVIDER_OBSERVATION_INVALID');
      setProvider({id:row.record_id,revision:row.revision,state:'ready',value});
    }catch(failure){
      if(controller.signal.aborted||!alive.current||current.current!==identity)return;
      const code=failure?.response?.data?.detail;
      setProvider({id:row.record_id,revision:row.revision,state:'failed',message:code==='ENGINEERING_GITHUB_ENROLLMENT_REQUIRED'?'GitHub App enrollment required for this repository revision.':code==='ENGINEERING_GITHUB_REFERENCE_CHANGED'?'Repository reference differs from the enrolled source.':reason(failure)});
    }
  }
  const edit=row=>{
    setOutcome(null);
    setDraft(row?{record_id:row.record_id,expected_revision:row.revision,kind:row.kind,name:row.name,
      description:row.description,reference:row.reference,related_task_id:row.related_task_id,state:row.state}:{...blank,kind:repositoryOnly?'REPOSITORY':blank.kind});
  };
  const update=(key,value)=>setDraft(previous=>({...previous,[key]:value}));
  async function save(event){
    event.preventDefault();
    if(!owner||!allowed||!draft||inflight.current||!draft.name.trim()||rows===null)return;
    const payload={...draft,name:draft.name.trim()};
    const commandIdentity=JSON.stringify([identity,payload]);
    if(pending.current&&pending.current.identity!==commandIdentity)return;
    const command=pending.current||{identity:commandIdentity,key:crypto.randomUUID()};
    pending.current=command;inflight.current=true;setBusy(true);setOutcome(null);
    try{
      const response=await api.post(root,payload,{headers:{...headers,'Idempotency-Key':command.key}});
      if(!alive.current||current.current!==identity)return;
      const receipt=assertScope(response.data,'WILSY-PROJECT-ENGINEERING-RECORD/V1',tenantId,principalId,projectId).record;
      if(!validRecord(receipt,tenantId,projectId)||receipt.revision!==payload.expected_revision+1||
        (payload.record_id&&receipt.record_id!==payload.record_id)||receipt.kind!==payload.kind||
        receipt.name!==payload.name||receipt.description!==payload.description||receipt.reference!==payload.reference||
        receipt.related_task_id!==payload.related_task_id||receipt.state!==payload.state)throw Error('RECEIPT_INVALID');
      const read=await api.get(root+'/'+receipt.record_id+'/revisions/'+receipt.revision,{headers,forceNetworkRetry:true});
      if(!alive.current||current.current!==identity)return;
      const verified=assertScope(read.data,'WILSY-PROJECT-ENGINEERING-RECORD/V1',tenantId,principalId,projectId).record;
      if(!validRecord(verified,tenantId,projectId)||verified.record_id!==receipt.record_id||
        verified.revision!==receipt.revision||verified.fingerprint!==receipt.fingerprint)throw Error('READBACK_INVALID');
      pending.current=null;setDraft(null);
      setOutcome(['success','Catalogue revision '+receipt.revision+' independently verified.']);
      setRefresh(value=>value+1);
    }catch(failure){
      if(alive.current&&current.current===identity)setOutcome(['danger',reason(failure)+' Retry the same command to reconcile its original key.']);
    }finally{
      inflight.current=false;if(alive.current)setBusy(false);
    }
  }
  const blocked=busy||Boolean(pending.current)||executionBusy;
  const filtered=rows?.filter(row=>(repositoryOnly?row.kind==='REPOSITORY':(!filter||row.kind===filter))&&(showArchived||row.state!=='ARCHIVED'));
  return <section aria-label="Engineering service and asset catalogue" className="grid gap-2">
    <h3 className="text-sm font-bold">{repositoryOnly?'Repositories & CI':'Service & asset catalogue'}</h3>
    <p className="text-xs">{repositoryOnly?'Register a repository definition, inspect its independently enrolled GitHub source, or prepare a governed workflow. Registration alone does not connect a provider.':'Tenant-owned definitions. Recording a service, environment, repository, pipeline or runbook does not verify its external connection or health.'}</p>
    <div className="flex flex-wrap items-end gap-2">
      {!repositoryOnly&&<label className="grid gap-1">Asset type<select className={field} value={filter} disabled={blocked||Boolean(draft)} onChange={event=>setFilter(event.target.value)}>
        <option value="">All asset types</option>{Object.entries(KINDS).map(([key,label])=><option key={key} value={key}>{label}</option>)}
      </select></label>}
      <label className="flex items-center gap-1"><input type="checkbox" checked={showArchived} onChange={event=>setShowArchived(event.target.checked)}/> Include archived</label>
      <button type="button" className={button} disabled={blocked||Boolean(draft)} onClick={()=>setRefresh(value=>value+1)}>Refresh catalogue</button>
      {owner&&allowed&&rows!==null&&!draft&&<button type="button" className={button} onClick={()=>edit(null)}>{repositoryOnly?'Add repository':'Add engineering asset'}</button>}
    </div>
    {error&&<p role="alert" data-tenant-eng-state="danger">{error}</p>}
    {outcome&&<p role="status" data-tenant-eng-state={outcome[0]}>{outcome[1]}</p>}
    {draft&&<form className="grid gap-2" onSubmit={save}>
      <label>Asset category<select className={field} value={draft.kind} disabled={blocked||Boolean(draft.record_id)||repositoryOnly} onChange={event=>update('kind',event.target.value)}>
        {Object.entries(KINDS).map(([key,label])=><option key={key} value={key}>{label}</option>)}
      </select></label>
      <label>Asset name<input className={field} required maxLength={180} value={draft.name} disabled={blocked} onChange={event=>update('name',event.target.value)}/></label>
      <label>Definition, ownership and operating procedure<textarea className={field} rows={4} maxLength={4000} value={draft.description} disabled={blocked} onChange={event=>update('description',event.target.value)}/></label>
      <label>Descriptive reference (no credentials)<input className={field} maxLength={500} value={draft.reference} disabled={blocked} onChange={event=>update('reference',event.target.value)}/></label>
      {draft.record_id&&<label>Record state<select className={field} value={draft.state} disabled={blocked} onChange={event=>update('state',event.target.value)}><option value="ACTIVE">Active definition</option><option value="ARCHIVED">Archive definition</option></select></label>}
      <div className="flex gap-2"><button type="submit" className={button} disabled={busy||!allowed||!draft.name.trim()}>{busy?'Verifying revision…':pending.current?'Retry catalogue command':'Save catalogue definition'}</button>
        <button type="button" className={button} disabled={blocked} onClick={()=>setDraft(null)}>Cancel catalogue edit</button></div>
    </form>}
    {rows===null&&!error?<p role="status">Checking catalogue source…</p>:filtered?.length===0?<p>No matching definitions in the verified catalogue.</p>:
      filtered?.map(row=><details key={row.record_id} className="border-b border-slate-200 py-1">
        <summary className="cursor-pointer">{row.name} · {KINDS[row.kind]} · {row.state==='ACTIVE'?'Active definition':'Archived'} · revision {row.revision}</summary>
        <p className="whitespace-pre-wrap break-words">{row.description||'No procedure recorded.'}</p>
        {row.reference&&<p className="break-all">Reference: {row.reference}</p>}
        <div className="flex flex-wrap gap-2">
          {owner&&allowed&&row.state==='ACTIVE'&&<button type="button" className={button} disabled={blocked||Boolean(draft)} onClick={()=>edit(row)}>Revise {row.name}</button>}
          {row.kind==='REPOSITORY'&&row.state==='ACTIVE'&&<button type="button" className={button} disabled={blocked||provider?.state==='loading'} onClick={()=>void inspectRepository(row)}>Inspect repository & CI</button>}
          {owner&&allowed&&row.kind==='REPOSITORY'&&row.state==='ACTIVE'&&<button type="button" className={button} disabled={blocked} onClick={()=>setExecutionRecord(value=>value===row.record_id?null:row.record_id)}>Governed workflow execution</button>}
          {row.related_task_id&&<button type="button" className={button} disabled={blocked} onClick={()=>onOpenTask?.(projectId,row.related_task_id)}>Open related work</button>}
        </div>
        {executionRecord===row.record_id&&owner&&allowed&&<EngineeringWorkflowExecution key={row.record_id+':'+row.revision} {...{tenantId,principalId,projectId}} record={row} onBusy={setExecutionBusy} onOpenTask={onOpenTask}/>}
        {provider?.id===row.record_id&&provider.revision===row.revision&&<div className="grid gap-1 py-2 text-xs">
          {provider.state==='loading'?<p role="status" data-tenant-eng-state="progress">Checking enrolled GitHub source…</p>:provider.state==='failed'?<p role="alert" data-tenant-eng-state="danger">{provider.message}</p>:<>
            <p data-tenant-eng-state="success">Repository source observed: {provider.value.repository}</p>
            <p>Default branch: {provider.value.default_branch} · {provider.value.archived?'Archived':'Not archived'} · observed {provider.value.observed_at}</p>
            <strong>Branches (up to 10)</strong>{provider.value.branches.map(item=><div key={item.name}>{item.name} · {String(item.head_sha).slice(0,12)}</div>)}
            <strong>Open pull requests (up to 10)</strong>{provider.value.pull_requests.length===0?<p>No open requests on this page.</p>:provider.value.pull_requests.map(item=><div key={item.number}>#{item.number} {item.title}{item.draft?' · Draft':''}</div>)}
            <strong>Workflow runs (up to 10)</strong>{provider.value.workflow_runs.length===0?<p>No runs on this page.</p>:provider.value.workflow_runs.map(item=><div key={item.id}>{item.name} · <span data-tenant-eng-state={item.status!=='completed'?'progress':item.conclusion==='success'?'success':['failure','timed_out','action_required'].includes(item.conclusion)?'danger':'attention'}>{item.conclusion||item.status}</span> · {String(item.head_sha).slice(0,12)}</div>)}
            <p>Provider observation only; no deployment or execution authority.</p>
          </>}
        </div>}
      </details>)}
  </section>;
}
/* ARTIFACT: client/src/components/engineering/EngineeringCatalogue.jsx
 * VERSION: v1.3.0-DIRECT-REPOSITORY-VIEW
 * AUTHORITY BOUNDARY: EOS catalogue and current project IAM.
 * TENANT POSTURE: Exact tenant, principal and project.
 * FAIL-CLOSED POSTURE: Save success requires immutable revision readback.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
