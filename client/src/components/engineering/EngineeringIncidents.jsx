/**
 * TITLE: WILSY OS Engineering incident response workspace
 * VERSION: v1.2.0-INCIDENT-EDIT-BOUNDARY
 * AUTHORITY: Current EOS Project IAM and independent source review.
 * EPITOME: Report, triage, link remediation and review incident resolution.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringIncidents.jsx
 * COLLABORATION / OWNERSHIP: Tenant Engineering and canonical Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.2.0-INCIDENT-EDIT-BOUNDARY protects in-progress incident drafts from parent project-tool navigation.
 * HISTORICAL CHANGELOG: v1.1.0-INCIDENT-REJECTION-RECOVERY distinguishes explicit source denial from uncertain mutation and enables correcting rejected commands.
 * HISTORICAL CHANGELOG: v1.0.0-INCIDENT-RESPONSE-UI exposes governed incident commands with immutable readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No provider secrets, logs or raw credentials.
 * TENANT BOUNDARY: Exact project, principal and tenant on every response.
 * AUTHORITY BOUNDARY: Source review is not provider recovery verification.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
const ID=/^ein-[a-f0-9]{48}$/;
const TASK=/^ptk-[a-f0-9]{48}$/;
const APPROVAL=/^par-[a-f0-9]{48}$/;
const DIGEST=/^[a-f0-9]{128}$/;
const STATES={REPORTED:['Reported','attention'],TRIAGED:['Triaged','attention'],REMEDIATING:['Remediating','progress'],AWAITING_REVIEW:['Awaiting independent review','attention'],RESOLVED:['Reviewed resolution','success']};
const NEXT={REPORTED:'TRIAGED',TRIAGED:'REMEDIATING',REMEDIATING:'AWAITING_REVIEW',AWAITING_REVIEW:'RESOLVED'};
const ACTION={TRIAGED:'Record triage',REMEDIATING:'Link remediation task',AWAITING_REVIEW:'Request resolution review',RESOLVED:'Record reviewed resolution'};
const blank={incident_id:null,expected_revision:0,state:'REPORTED',title:'',description:'',severity:'MEDIUM',reason:'',task_id:null,approval_id:null};
const field='min-h-9 w-full rounded-md border border-slate-400 bg-white px-2 py-1 text-sm text-slate-900';
const btn='min-h-9 rounded-md border border-slate-400 px-3 py-1 text-sm font-semibold';
function scoped(data,schema,tenant,principal,project){
  if(data?.schema!==schema||data.tenant_id!==tenant||data.principal_id!==principal||data.project_id!==project)throw Error('INCIDENT_SCOPE_INVALID');
  return data;
}
function valid(row,tenant,project){
  return row?.tenant_id===tenant&&row.project_id===project&&ID.test(row.incident_id||'')&&
    Number.isSafeInteger(row.revision)&&row.revision>=1&&DIGEST.test(row.fingerprint||'')&&
    Object.hasOwn(STATES,row.state)&&['LOW','MEDIUM','HIGH','CRITICAL'].includes(row.severity)&&
    ['title','description','reason'].every(key=>typeof row[key]==='string')&&
    (row.task_id===null||TASK.test(row.task_id||''));
}
function problem(error){
  const detail=error?.response?.data?.detail;
  if(detail==='ENGINEERING_INCIDENT_REMEDIATION_INCOMPLETE')return 'Complete the linked remediation task in Projects before requesting review.';
  if(detail==='ENGINEERING_INCIDENT_INDEPENDENT_REVIEW_REQUIRED')return 'An independent approved review with evidence is required after remediation.';
  if(detail==='ENGINEERING_INCIDENT_ACTIVE_TASK_REQUIRED')return 'Select an active remediation task.';
  if(error?.response?.status===403)return 'EOS denied current incident authority.';
  if(error?.response?.status===409)return 'Incident state or source evidence conflicts with this command.';
  return 'Incident source or receipt could not be verified.';
}
/** Tenant Engineering incident source; provider recovery is explicitly independent. */
export default function EngineeringIncidents({tenantId,principalId,projectId,owner,allowed,onBlocked,onOpenTask}){
  const [rows,setRows]=useState(null),[error,setError]=useState(''),[page,setPage]=useState(0),[more,setMore]=useState(false);
  const [refresh,setRefresh]=useState(0),[draft,setDraft]=useState(null),[options,setOptions]=useState(null);
  const [optionError,setOptionError]=useState(''),[optionPage,setOptionPage]=useState(0),[optionMore,setOptionMore]=useState(false);
  const [busy,setBusy]=useState(false),[outcome,setOutcome]=useState(null);
  const pending=useRef(null),inflight=useRef(false),alive=useRef(true);
  const headers={'X-Tenant-ID':tenantId};
  const root='/projects/'+projectId+(owner?'':'/my-project')+'/engineering-incidents';
  const scope=JSON.stringify([tenantId,principalId,projectId,owner]);
  const current=useRef(scope);current.current=scope;
  const selected=rows?.find(row=>row.incident_id===draft?.incident_id);
  useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
  useEffect(()=>{onBlocked?.(busy||Boolean(pending.current)||Boolean(draft));return()=>onBlocked?.(false);},[busy,outcome,onBlocked,draft]);
  useEffect(()=>{
    const controller=new AbortController();setRows(null);setError('');
    api.get(root+'?limit=50&offset='+page,{headers,forceNetworkRetry:true,signal:controller.signal}).then(({data})=>{
      if(controller.signal.aborted)return;
      scoped(data,'WILSY-PROJECT-ENGINEERING-INCIDENT-LIST/V1',tenantId,principalId,projectId);
      if(!Array.isArray(data.items)||data.items.length>50||!data.items.every(row=>valid(row,tenantId,projectId))||
        data.limit!==50||data.offset!==page||new Set(data.items.map(row=>row.incident_id)).size!==data.items.length)throw Error('INCIDENT_LIST_INVALID');
      setRows(data.items);setMore(data.has_more===true);
    }).catch(failure=>{if(!controller.signal.aborted){setRows(null);setError(problem(failure));}});
    return()=>controller.abort();
  },[root,tenantId,principalId,projectId,page,refresh]);
  useEffect(()=>{
    setOptions(null);setOptionError('');setOptionMore(false);
    if(!owner||!draft||!['REMEDIATING','RESOLVED'].includes(draft.state))return;
    const controller=new AbortController();
    const taskMode=draft.state==='REMEDIATING';
    if(!taskMode&&!TASK.test(selected?.task_id||'')){setOptionError('Linked remediation task unavailable.');return;}
    const path='/projects/'+projectId+(taskMode?'/tasks':'/tasks/'+selected.task_id+'/approvals')+'?limit=50&offset='+optionPage;
    api.get(path,{headers,forceNetworkRetry:true,signal:controller.signal}).then(({data})=>{
      if(controller.signal.aborted)return;
      scoped(data,taskMode?'WILSY-PROJECT-TASK-LIST/V1':'WILSY-PROJECT-APPROVAL-LIST/V1',tenantId,principalId,projectId);
      if(!Array.isArray(data.items)||!data.items.every(row=>row.tenant_id===tenantId&&row.project_id===projectId&&
        (taskMode?TASK.test(row.task_id||'')&&typeof row.title==='string':APPROVAL.test(row.approval_id||'')&&row.task_id===selected.task_id)))throw Error('INCIDENT_OPTIONS_INVALID');
      setOptions(data.items.filter(row=>taskMode?['TODO','IN_PROGRESS','BLOCKED'].includes(row.status):row.status==='APPROVED'&&Array.isArray(row.evidence_attachment_ids)&&row.evidence_attachment_ids.length>0));
      setOptionMore(data.has_more===true);
    }).catch(failure=>{if(!controller.signal.aborted)setOptionError(problem(failure));});
    return()=>controller.abort();
  },[tenantId,principalId,projectId,owner,draft?.state,selected?.task_id,optionPage]);
  function edit(row){
    setOutcome(null);setOptionPage(0);
    setDraft(row?{...blank,incident_id:row.incident_id,expected_revision:row.revision,state:NEXT[row.state],title:null,description:null,severity:null}:{...blank});
  }
  const update=(key,value)=>setDraft(previous=>({...previous,[key]:value}));
  async function save(event){
    event.preventDefault();
    if(!owner||!allowed||!draft||inflight.current||draft.reason.trim().length<10)return;
    const payload={...draft,reason:draft.reason.trim()};
    if(payload.state==='REPORTED'&&(!payload.title.trim()||!payload.description.trim()))return;
    if(payload.state==='REMEDIATING'&&!options?.some(row=>row.task_id===payload.task_id))return;
    if(payload.state==='RESOLVED'&&!options?.some(row=>row.approval_id===payload.approval_id))return;
    const commandIdentity=JSON.stringify([scope,payload]);
    if(pending.current&&pending.current.identity!==commandIdentity)return;
    const command=pending.current||{identity:commandIdentity,key:crypto.randomUUID()};
    pending.current=command;inflight.current=true;setBusy(true);setOutcome(null);
    let acknowledged=false;
    try{
      const {data}=await api.post(root,payload,{headers:{...headers,'Idempotency-Key':command.key}});
      acknowledged=true;
      if(!alive.current||current.current!==scope)return;
      const receipt=scoped(data,'WILSY-PROJECT-ENGINEERING-INCIDENT-RESULT/V1',tenantId,principalId,projectId).record;
      if(!valid(receipt,tenantId,projectId)||receipt.state!==payload.state||
        receipt.revision!==payload.expected_revision+1||(payload.incident_id&&receipt.incident_id!==payload.incident_id))throw Error('INCIDENT_RECEIPT_INVALID');
      const read=await api.get(root+'/'+receipt.incident_id+'/revisions/'+receipt.revision,{headers,forceNetworkRetry:true});
      if(!alive.current||current.current!==scope)return;
      const verified=scoped(read.data,'WILSY-PROJECT-ENGINEERING-INCIDENT-RESULT/V1',tenantId,principalId,projectId).record;
      if(!valid(verified,tenantId,projectId)||verified.incident_id!==receipt.incident_id||verified.revision!==receipt.revision||verified.fingerprint!==receipt.fingerprint)throw Error('INCIDENT_READBACK_INVALID');
      pending.current=null;setDraft(null);setOutcome(['success',STATES[receipt.state][0]+' · revision independently verified.']);
      setRefresh(value=>value+1);
    }catch(failure){
      if(alive.current&&current.current===scope){
        const status=failure?.response?.status;
        const detail=failure?.response?.data?.detail;
        const denied=!acknowledged&&[403,404,409,422].includes(status)&&
          typeof detail==='string'&&detail.startsWith('ENGINEERING_INCIDENT_')&&
          !['ENGINEERING_INCIDENT_CONCURRENT_COMMAND','ENGINEERING_INCIDENT_CONCURRENT_REVISION','ENGINEERING_INCIDENT_REPLAY_CONFLICT'].includes(detail);
        if(denied)pending.current=null;
        setOutcome(['danger',problem(failure)+(denied?' Correct the rejected action or return to the source task.':' Retry the same command to reconcile its key.')]);
      }
    }finally{inflight.current=false;if(alive.current)setBusy(false);}
  }
  const blocked=busy||Boolean(pending.current);
  return <section aria-label="Engineering incident response" className="grid gap-2">
    <div className="flex flex-wrap items-center justify-between gap-2"><h3 className="text-sm font-bold">Incidents</h3>
      <div className="flex flex-wrap gap-2"><button type="button" className={btn} disabled={blocked||Boolean(draft)} onClick={()=>setRefresh(value=>value+1)}>Refresh incidents</button>
        {owner&&allowed&&rows!==null&&!draft&&<button type="button" className={btn} onClick={()=>edit(null)}>Report incident</button>}</div>
    </div>
    <p className="text-xs">Report and triage observations, assign remediation in Projects, and record independent evidence-backed resolution. This does not attest live service recovery.</p>
    {error&&<p role="alert" data-tenant-eng-state="danger">{error}</p>}
    {outcome&&<p role="status" data-tenant-eng-state={outcome[0]}>{outcome[1]}</p>}
    {draft&&<form className="grid gap-2" onSubmit={save}>
      <strong>{draft.state==='REPORTED'?'Incident report':ACTION[draft.state]}</strong>
      {draft.state==='REPORTED'&&<>
        <label>Incident title<input className={field} required maxLength={180} disabled={blocked} value={draft.title} onChange={event=>update('title',event.target.value)}/></label>
        <label>Reported observation<textarea className={field} required rows={3} maxLength={4000} disabled={blocked} value={draft.description} onChange={event=>update('description',event.target.value)}/></label>
        <label>Reported severity<select className={field} value={draft.severity} disabled={blocked} onChange={event=>update('severity',event.target.value)}>{['LOW','MEDIUM','HIGH','CRITICAL'].map(value=><option key={value} value={value}>{value.toLowerCase()}</option>)}</select></label>
      </>}
      {['REMEDIATING','RESOLVED'].includes(draft.state)&&<>
        <label>{draft.state==='REMEDIATING'?'Remediation task':'Evidence-backed approved review'}<select className={field} disabled={blocked||options===null}
          value={(draft.state==='REMEDIATING'?draft.task_id:draft.approval_id)||''}
          onChange={event=>update(draft.state==='REMEDIATING'?'task_id':'approval_id',event.target.value||null)}>
          <option value="">Select an authorized source record</option>{options?.map(row=>draft.state==='REMEDIATING'?<option key={row.task_id} value={row.task_id}>{row.title}</option>:<option key={row.approval_id} value={row.approval_id}>{row.rationale||'Approved review'}</option>)}
        </select></label>
        {optionError&&<p role="alert" data-tenant-eng-state="danger">{optionError}</p>}
        {options?.length===0&&<p data-tenant-eng-state="attention">No qualifying records on this page. Create or complete the required work and independent review in Projects.</p>}
        <div className="flex gap-2">{optionPage>0&&<button type="button" className={btn} disabled={blocked} onClick={()=>{update(draft.state==='REMEDIATING'?'task_id':'approval_id',null);setOptionPage(value=>value-50);}}>Previous source records</button>}
          {optionMore&&<button type="button" className={btn} disabled={blocked} onClick={()=>{update(draft.state==='REMEDIATING'?'task_id':'approval_id',null);setOptionPage(value=>value+50);}}>More source records</button>}</div>
      </>}
      <label>Action reason<textarea className={field} rows={3} required minLength={10} maxLength={1000} disabled={blocked} value={draft.reason} onChange={event=>update('reason',event.target.value)}/></label>
      <div className="flex gap-2"><button type="submit" className={btn} disabled={busy||!allowed||draft.reason.trim().length<10||
        (draft.state==='REMEDIATING'&&!draft.task_id)||(draft.state==='RESOLVED'&&!draft.approval_id)}>{busy?'Verifying…':pending.current?'Retry incident command':'Record incident action'}</button>
        <button type="button" className={btn} disabled={blocked} onClick={()=>setDraft(null)}>Cancel incident edit</button></div>
    </form>}
    {rows===null&&!error?<p role="status">Checking incident source…</p>:rows?.length===0?<p>No incident records on this verified page.</p>:
      rows?.map(row=><details key={row.incident_id} className="border-b border-slate-200 py-1"><summary>{row.title} · <span data-tenant-eng-state={STATES[row.state][1]}>{STATES[row.state][0]}</span> · {row.severity.toLowerCase()} · revision {row.revision}</summary>
        <p className="whitespace-pre-wrap break-words">{row.description}</p><p>Latest recorded reason: {row.reason}</p>
        <div className="flex flex-wrap gap-2">{owner&&allowed&&NEXT[row.state]&&<button type="button" className={btn} disabled={blocked||Boolean(draft)} onClick={()=>edit(row)}>{ACTION[NEXT[row.state]]}</button>}
          {row.task_id&&<button type="button" className={btn} disabled={blocked} onClick={()=>onOpenTask?.(projectId,row.task_id)}>Open remediation and review</button>}</div>
      </details>)}
    <div className="flex gap-2">{page>0&&<button type="button" className={btn} disabled={blocked||Boolean(draft)} onClick={()=>setPage(value=>value-50)}>Previous incidents</button>}
      {more&&<button type="button" className={btn} disabled={blocked||Boolean(draft)} onClick={()=>setPage(value=>value+50)}>More incidents</button>}</div>
  </section>;
}
/* ARTIFACT: client/src/components/engineering/EngineeringIncidents.jsx
 * VERSION: v1.2.0-INCIDENT-EDIT-BOUNDARY
 * AUTHORITY BOUNDARY: Existing EOS project source independently authorizes.
 * TENANT POSTURE: Exact tenant, project, principal and current record.
 * FAIL-CLOSED POSTURE: No verified transition without immutable revision readback.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
