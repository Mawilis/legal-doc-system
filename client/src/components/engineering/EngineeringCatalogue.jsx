/**
 * TITLE: WILSY OS project Engineering catalogue editor
 * VERSION: v1.0.0-ENGINEERING-CATALOGUE-EDITOR
 * AUTHORITY: Existing EOS project catalogue, current IAM and immutable revision readback.
 * EPITOME: Create and revise typed Engineering definitions within the selected tenant project.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringCatalogue.jsx
 * COLLABORATION / OWNERSHIP: Tenant Engineering and EOS Projects.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.0.0-ENGINEERING-CATALOGUE-EDITOR adds source-bound catalogue read, create, revision and archive.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: References are descriptive; no secret capture or remote execution.
 * TENANT BOUNDARY: Exact tenant/principal/project on every source response.
 * AUTHORITY BOUNDARY: Definitions never prove provider health, test success or release.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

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
export default function EngineeringCatalogue({tenantId,principalId,projectId,owner,allowed,onBlocked,onOpenTask}){
  const [rows,setRows]=useState(null),[error,setError]=useState(''),[draft,setDraft]=useState(null);
  const [filter,setFilter]=useState(''),[showArchived,setShowArchived]=useState(false);
  const [busy,setBusy]=useState(false),[outcome,setOutcome]=useState(null),[refresh,setRefresh]=useState(0);
  const pending=useRef(null),inflight=useRef(false),alive=useRef(true);
  const headers={'X-Tenant-ID':tenantId};
  const root='/projects/'+projectId+(owner?'':'/my-project')+'/engineering-catalogue';
  const identity=JSON.stringify([tenantId,principalId,projectId,owner]);
  const current=useRef(identity);current.current=identity;
  useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
  useEffect(()=>{onBlocked?.(busy||Boolean(pending.current));return()=>onBlocked?.(false);},[busy,outcome,onBlocked]);
  useEffect(()=>{
    const controller=new AbortController();
    setRows(null);setError('');
    api.get(root,{headers,forceNetworkRetry:true,signal:controller.signal}).then(({data})=>{
      if(controller.signal.aborted)return;
      assertScope(data,'WILSY-PROJECT-ENGINEERING-CATALOGUE/V1',tenantId,principalId,projectId);
      if(!Number.isSafeInteger(data.catalogue_revision)||data.catalogue_revision<0||
        !Array.isArray(data.items)||data.items.length>100||
        !data.items.every(row=>validRecord(row,tenantId,projectId))||
        new Set(data.items.map(row=>row.record_id)).size!==data.items.length)throw Error('CATALOGUE_INVALID');
      setRows(data.items);
    }).catch(failure=>{if(!controller.signal.aborted){setRows(null);setError(reason(failure));}});
    return()=>controller.abort();
  },[root,tenantId,principalId,projectId,refresh]);
  const edit=row=>{
    setOutcome(null);
    setDraft(row?{record_id:row.record_id,expected_revision:row.revision,kind:row.kind,name:row.name,
      description:row.description,reference:row.reference,related_task_id:row.related_task_id,state:row.state}:{...blank});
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
  const blocked=busy||Boolean(pending.current);
  const filtered=rows?.filter(row=>(!filter||row.kind===filter)&&(showArchived||row.state!=='ARCHIVED'));
  return <section aria-label="Engineering service and asset catalogue" className="grid gap-2">
    <h3 className="text-sm font-bold">Service & asset catalogue</h3>
    <p className="text-xs">Tenant-owned definitions. Recording a service, environment, repository, pipeline or runbook does not verify its external connection or health.</p>
    <div className="flex flex-wrap items-end gap-2">
      <label className="grid gap-1">Asset type<select className={field} value={filter} onChange={event=>setFilter(event.target.value)}>
        <option value="">All asset types</option>{Object.entries(KINDS).map(([key,label])=><option key={key} value={key}>{label}</option>)}
      </select></label>
      <label className="flex items-center gap-1"><input type="checkbox" checked={showArchived} onChange={event=>setShowArchived(event.target.checked)}/> Include archived</label>
      <button type="button" className={button} disabled={blocked} onClick={()=>setRefresh(value=>value+1)}>Refresh catalogue</button>
      {owner&&allowed&&rows!==null&&!draft&&<button type="button" className={button} onClick={()=>edit(null)}>Add engineering asset</button>}
    </div>
    {error&&<p role="alert" data-tenant-eng-state="danger">{error}</p>}
    {outcome&&<p role="status" data-tenant-eng-state={outcome[0]}>{outcome[1]}</p>}
    {draft&&<form className="grid gap-2" onSubmit={save}>
      <label>Asset category<select className={field} value={draft.kind} disabled={blocked||Boolean(draft.record_id)} onChange={event=>update('kind',event.target.value)}>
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
          {row.related_task_id&&<button type="button" className={button} disabled={blocked} onClick={()=>onOpenTask?.(projectId,row.related_task_id)}>Open related work</button>}
        </div>
      </details>)}
  </section>;
}
/* ARTIFACT: client/src/components/engineering/EngineeringCatalogue.jsx
 * VERSION: v1.0.0-ENGINEERING-CATALOGUE-EDITOR
 * AUTHORITY BOUNDARY: EOS catalogue and current project IAM.
 * TENANT POSTURE: Exact tenant, principal and project.
 * FAIL-CLOSED POSTURE: Save success requires immutable revision readback.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
