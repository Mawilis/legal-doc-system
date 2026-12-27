/**
 * TITLE: WILSY OS tenant engineering work intake and knowledge
 * VERSION: v1.5.0-OBSERVABLE-SOURCE-REFRESH
 * AUTHORITY: EOS Projects current IAM, product entitlement and project participation.
 * EPITOME: Tenant-owned engineering task intake and runbook notes with exact source readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/TenantEngineeringWork.jsx
 * COLLABORATION / OWNERSHIP: Engineering Headquarters and canonical Projects task and note services.
 * CERTIFICATION / UPDATE DATE: 2026-12-14
 * CHANGELOG: v1.5.0-OBSERVABLE-SOURCE-REFRESH adds a direct repository and CI view, bounded project search and project-tool navigation protection during unfinished edits.
 * CHANGELOG: v1.5.0-OBSERVABLE-SOURCE-REFRESH locks duplicate refresh requests immediately and announces independent source success or failure without stale success.
 * HISTORICAL CHANGELOG: v1.3.0-DISTINGUISHED-PROJECT-PICKER distinguishes duplicate source project names by stable source identity and labels the repository execution route directly.
 * HISTORICAL CHANGELOG: v1.2.0-INCIDENT-RESPONSE-ENTRY mounts the incident lifecycle on an explicit selected-project tab.
 * HISTORICAL CHANGELOG: v1.1.0-ENGINEERING-CATALOGUE-ENTRY mounts the typed catalogue on an explicit selected-project tab.
 * HISTORICAL CHANGELOG: v1.0.0-PROJECT-SOURCE-ENGINEERING connects owner and participant project work, incident remediation intake and runbook notes without duplicate task storage.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No provider credentials, external commands or automatic release claims.
 * TENANT BOUNDARY: Exact authenticated tenant/principal/project envelopes; no fallback tenant.
 * AUTHORITY BOUNDARY: Source independently authorizes every read and write; task intake does not resolve an incident.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React, { useEffect, useRef, useState } from 'react';
import api from '../../services/api.js';
import EngineeringCatalogue from './EngineeringCatalogue.jsx';
import EngineeringIncidents from './EngineeringIncidents.jsx';

const PROJECT = /^prj-[a-f0-9]{48}$/;
const TASK = /^ptk-[a-f0-9]{48}$/;
const NOTE = /^pnt-[a-f0-9]{48}$/;
const FINGERPRINT = /^[a-f0-9]{128}$/;
const TASK_TYPES = ['Development', 'Defect', 'Incident remediation', 'Verification', 'Release preparation', 'Service maintenance'];
const NOTE_TYPES = ['Runbook', 'Service reference', 'Repository reference', 'Decision record'];
const STATUS = {
  TODO: ['To do','attention'], IN_PROGRESS: ['In progress','progress'],
  BLOCKED: ['Blocked','danger'], DONE: ['Done','success'], CANCELLED: ['Cancelled','neutral'],
};
const btn = 'min-h-9 rounded-md border border-slate-400 px-3 py-1 text-sm font-semibold';
const field = 'min-h-9 w-full rounded-md border border-slate-400 bg-white px-2 py-1 text-sm text-slate-900';
const semantic = {attention:'#854d0e',progress:'#173f75',danger:'#991b1b',success:'#166534',neutral:'#334155'};
function envelope(value,schema,tenant,principal,project) {
  if(value?.schema!==schema || value.tenant_id!==tenant || value.principal_id!==principal ||
    (project && value.project_id!==project)) throw Error('ENGINEERING_SOURCE_SCOPE_INVALID');
  return value;
}
function record(value,idKey,pattern,tenant,project) {
  return value && value.tenant_id===tenant && (!project||value.project_id===project) &&
    pattern.test(value[idKey]||'') && Number.isSafeInteger(value.revision) && value.revision>=1;
}
function message(error) {
  return error?.response?.status===403?'EOS denied current project authority.':
    error?.response?.status===401?'Authenticate again before continuing.':
    'Source unavailable or readback unverified. No completion is inferred.';
}
/** Render source-owned engineering work for the current capacity. Parent keys the component by authenticated scope. */
export default function TenantEngineeringWork({tenantId,principalId,owner=false,onOpenTask,onOpenProject}) {
  const [projects,setProjects]=useState(null),[selected,setSelected]=useState('');
  const [projectSearch,setProjectSearch]=useState('');
  const [projectMore,setProjectMore]=useState(false),[offset,setOffset]=useState(0);
  const [sourceError,setSourceError]=useState(''),[detailError,setDetailError]=useState('');
  const [view,setView]=useState('tasks'),[rows,setRows]=useState(null),[more,setMore]=useState(false);
  const [page,setPage]=useState(0),[allowed,setAllowed]=useState(false),[refresh,setRefresh]=useState(0);
  const [editor,setEditor]=useState(false),[kind,setKind]=useState('Development');
  const [title,setTitle]=useState(''),[body,setBody]=useState('');
  const [busy,setBusy]=useState(false),[outcome,setOutcome]=useState(null);
  const [catalogueBlocked,setCatalogueBlocked]=useState(false);
  const [refreshState,setRefreshState]=useState('IDLE');
  const refreshing=useRef(false);
  const pending=useRef(null),live=useRef(true),inflight=useRef(false);
  const scope=JSON.stringify([tenantId,principalId,owner,selected,view]);
  const scopeRef=useRef(scope);scopeRef.current=scope;
  const headers={'X-Tenant-ID':tenantId};
  const getConfig=signal=>({headers,forceNetworkRetry:true,...(signal?{signal}:{})});
  const selectedProject=projects?.find(item=>item.project_id===selected);
  const base='/projects/'+selected+(owner?'':'/my-project');
  useEffect(()=>{live.current=true;return()=>{live.current=false;};},[]);
  useEffect(()=>{refreshing.current=false;setRefreshState('IDLE');},[tenantId,principalId,owner]);
  useEffect(()=>{
    const controller=new AbortController();
    setProjects(null);setSourceError('');setAllowed(false);setRows(null);
    if(!tenantId||!principalId){setSourceError('Authenticated tenant and principal required.');return;}
    const path=owner?'/projects':'/projects/my-projects';
    api.get(path+'?limit=50&offset='+offset,getConfig(controller.signal)).then(({data})=>{
      if(controller.signal.aborted)return;
      envelope(data,owner?'WILSY-PROJECT-LIST/V1':'WILSY-PROJECT-MY-PROJECTS/V1',tenantId,principalId);
      if(!Array.isArray(data.items))throw Error('PROJECT_LIST_INVALID');
      const items=data.items.map(row=>owner?row:row.project);
      if(!items.every(item=>record(item,'project_id',PROJECT,tenantId)&&typeof item.name==='string')||
        new Set(items.map(item=>item.project_id)).size!==items.length)throw Error('PROJECT_LIST_INVALID');
      if(!owner&&!data.items.every(row=>row.participation?.tenant_id===tenantId&&
        row.participation.project_id===row.project.project_id&&row.participation.principal_id===principalId&&
        ['VIEWER','CONTRIBUTOR'].includes(row.participation.role)))throw Error('PARTICIPATION_INVALID');
      setProjects(items);setProjectMore(data.has_more===true);
      if(refreshing.current){refreshing.current=false;setRefreshState('VERIFIED');}
      setSelected(value=>items.some(item=>item.project_id===value)?value:'');
    }).catch(error=>{if(!controller.signal.aborted){setProjects(null);setSelected('');setSourceError(message(error));if(refreshing.current){refreshing.current=false;setRefreshState('FAILED');}}});
    return()=>controller.abort();
  },[tenantId,principalId,owner,offset,refresh]);
  useEffect(()=>{
    setRows(null);setAllowed(false);setDetailError('');
    if(!selectedProject)return;
    const controller=new AbortController();
    const path=base+'/'+view+'?limit=50&offset='+page;
    if(['tasks','notes'].includes(view))api.get(path,getConfig(controller.signal)).then(({data})=>{
      if(controller.signal.aborted)return;
      envelope(data,view==='tasks'?'WILSY-PROJECT-TASK-LIST/V1':'WILSY-PROJECT-NOTE-LIST/V1',tenantId,principalId,selected);
      if(!Array.isArray(data.items)||!data.items.every(row=>view==='tasks'?
        record(row,'task_id',TASK,tenantId,selected)&&typeof row.title==='string'&&Object.hasOwn(STATUS,row.status):
        record(row,'note_id',NOTE,tenantId,selected)&&typeof row.body==='string'))throw Error('DETAIL_INVALID');
      setRows(data.items);setMore(data.has_more===true);
    }).catch(error=>{if(!controller.signal.aborted){setRows(null);setDetailError(message(error));}});
    if(owner)api.get('/projects/'+selected+'/task-action-capabilities',getConfig(controller.signal)).then(({data})=>{
      if(controller.signal.aborted)return;
      envelope(data,'WILSY-PROJECT-TASK-ACTION-CAPABILITIES/V1',tenantId,principalId,selected);
      setAllowed(data.can_edit===true);
    }).catch(()=>{if(!controller.signal.aborted)setAllowed(false);});
    return()=>controller.abort();
  },[tenantId,principalId,owner,selected,selectedProject,view,page,refresh]);
  const resetEditor=()=>{setEditor(false);setTitle('');setBody('');setOutcome(null);pending.current=null;};
  const selectProject=value=>{resetEditor();setSelected(value);setPage(0);};
  const selectView=value=>{resetEditor();setView(value);setPage(0);setKind(value==='tasks'?TASK_TYPES[0]:NOTE_TYPES[0]);};
  async function submit(event) {
    event.preventDefault();
    if(inflight.current||!allowed||!owner||!selectedProject||!title.trim()||!body.trim())return;
    const taskMode=view==='tasks';
    if(!(taskMode?TASK_TYPES:NOTE_TYPES).includes(kind))return;
    const payload=taskMode?{kind:'TASK',title:kind+': '+title.trim(),description:body.trim()}:
      {body:kind+': '+title.trim()+'\n\n'+body.trim(),colour:'slate'};
    const identity=JSON.stringify([scope,payload]);
    if(pending.current&&pending.current.identity!==identity){setOutcome(['danger','Reconcile the previous submission before changing its content.']);return;}
    const command=pending.current||{identity,key:crypto.randomUUID()};
    pending.current=command;inflight.current=true;setBusy(true);setOutcome(null);
    try{
      const path=base+'/'+view;
      const {data}=await api.post(path,payload,{headers:{...headers,'Idempotency-Key':command.key}});
      if(!live.current||scopeRef.current!==scope)return;
      envelope(data,taskMode?'WILSY-PROJECT-TASK-RESULT/V1':'WILSY-PROJECT-NOTE-RESULT/V1',tenantId,principalId,selected);
      const receipt=taskMode?data.task:data.note,idKey=taskMode?'task_id':'note_id';
      if(!record(receipt,idKey,taskMode?TASK:NOTE,tenantId,selected)||!FINGERPRINT.test(receipt.fingerprint||''))throw Error('RECEIPT_INVALID');
      let verified=false;
      for(let index=0;index<10;index++){
        const read=await api.get(path+'?limit=50&offset='+(index*50),getConfig());
        if(!live.current||scopeRef.current!==scope)return;
        const value=envelope(read.data,taskMode?'WILSY-PROJECT-TASK-LIST/V1':'WILSY-PROJECT-NOTE-LIST/V1',tenantId,principalId,selected);
        if(!Array.isArray(value.items))throw Error('READBACK_INVALID');
        if(value.items.some(item=>record(item,idKey,taskMode?TASK:NOTE,tenantId,selected)&&
          item[idKey]===receipt[idKey]&&item.revision===receipt.revision&&item.fingerprint===receipt.fingerprint)){
          verified=true;break;
        }
        if(value.has_more!==true)break;
      }
      if(!verified)throw Error('READBACK_PENDING');
      pending.current=null;setEditor(false);setTitle('');setBody('');
      setOutcome(['success',taskMode?'Task recorded and independently verified. Assign and execute it in Projects.':'Knowledge note recorded and independently verified.']);
      setPage(0);setRefresh(value=>value+1);
    }catch(error){
      if(live.current&&scopeRef.current===scope)setOutcome(['danger',message(error)+' Retry the same submission to reconcile its original key.']);
    }finally{inflight.current=false;if(live.current)setBusy(false);}
  }
  const blocked=busy||Boolean(pending.current)||catalogueBlocked||refreshState==='PENDING';
  const refreshSource=()=>{if(refreshing.current||navigationBlocked)return;refreshing.current=true;setRefreshState('PENDING');setSourceError('');setRefresh(value=>value+1);};
  const navigationBlocked=blocked||editor;
  const shownProjects=projects?.filter(item=>item.project_id===selected||item.name.toLowerCase().includes(projectSearch.trim().toLowerCase()));
  return <section aria-label="Tenant engineering delivery and knowledge" className="grid gap-2 rounded-lg border border-slate-300 bg-white p-3 text-sm">
    <style>{`[data-hq-engineering-desk] [data-tenant-eng-state="success"]{color:#166534!important;-webkit-text-fill-color:#166534!important}[data-hq-engineering-desk] [data-tenant-eng-state="progress"]{color:#173f75!important;-webkit-text-fill-color:#173f75!important}[data-hq-engineering-desk] [data-tenant-eng-state="danger"]{color:#991b1b!important;-webkit-text-fill-color:#991b1b!important}[data-hq-engineering-desk] [data-tenant-eng-state="attention"]{color:#854d0e!important;-webkit-text-fill-color:#854d0e!important}`}</style>
    <h2 className="text-sm font-bold">Engineering delivery & knowledge</h2>
    <p className="text-xs">Select an authorized project to work on tasks, services, repositories, CI workflows, incidents and runbooks.</p>
    {sourceError?<p role="alert" data-tenant-eng-state="danger">{sourceError}</p>:projects===null?<p role="status">Checking authorised projects…</p>:
      <div className="flex flex-wrap items-end gap-2">
        <label className="grid min-w-0 gap-1" style={{flex:'1 1 210px'}}>Filter projects on this page<input type="search" className={field} value={projectSearch} disabled={navigationBlocked} onChange={event=>setProjectSearch(event.target.value)} placeholder="Search project name"/></label>
        <label className="grid min-w-0 gap-1" style={{flex:'2 1 280px'}}>Engineering project<select className={field} value={selected} disabled={navigationBlocked} onChange={event=>selectProject(event.target.value)}>
          <option value="">Select a project</option>{shownProjects.map(item=><option key={item.project_id} value={item.project_id}>{item.name}{projects.filter(other=>other.name===item.name).length>1?' · '+item.project_id.slice(-10):''}</option>)}
        </select></label>
        {shownProjects.length===0&&<p role="status" className="text-xs">No matching projects on this verified page.</p>}
      </div>}
    <div className="flex flex-wrap gap-2">
      <button type="button" className={btn} disabled={navigationBlocked} onClick={refreshSource}>{refreshState==='PENDING'?'Refreshing engineering source…':'Refresh engineering source'}</button>
      {offset>0&&<button type="button" className={btn} disabled={navigationBlocked} onClick={()=>{selectProject('');setProjectSearch('');setOffset(value=>Math.max(0,value-50));}}>Previous projects</button>}
      {projectMore&&<button type="button" className={btn} disabled={navigationBlocked} onClick={()=>{selectProject('');setProjectSearch('');setOffset(value=>value+50);}}>More projects</button>}
      {selectedProject&&<button type="button" className={btn} disabled={navigationBlocked} onClick={()=>onOpenProject?.(selected)}>Open engineering project</button>}
    </div>
    {refreshState!=='IDLE'&&<p role="status" aria-live="polite" data-tenant-eng-state={refreshState==='VERIFIED'?'success':refreshState==='FAILED'?'danger':'progress'}>{refreshState==='PENDING'?'Checking current engineering source…':refreshState==='VERIFIED'?'Engineering source refreshed and verified.':'Engineering source refresh failed. Retry when the source is available.'}</p>}
    {selectedProject&&<>
      <div className="flex flex-wrap gap-2">
        <button type="button" className={btn} disabled={navigationBlocked} aria-pressed={view==='tasks'} onClick={()=>selectView('tasks')}>Engineering tasks</button>
        <button type="button" className={btn} disabled={navigationBlocked} aria-pressed={view==='notes'} onClick={()=>selectView('notes')}>Runbooks & references</button>
        <button type="button" className={btn} disabled={navigationBlocked} aria-pressed={view==='repositories'} onClick={()=>selectView('repositories')}>Repositories & CI</button>
        <button type="button" className={btn} disabled={navigationBlocked} aria-pressed={view==='catalogue'} onClick={()=>selectView('catalogue')}>Service & asset catalogue</button>
        <button type="button" className={btn} disabled={navigationBlocked} aria-pressed={view==='incidents'} onClick={()=>selectView('incidents')}>Incidents</button>
        {['tasks','notes'].includes(view)&&allowed&&rows!==null&&!editor&&<button type="button" className={btn} onClick={()=>{setKind(view==='tasks'?TASK_TYPES[0]:NOTE_TYPES[0]);setOutcome(null);setEditor(true);}}>{view==='tasks'?'Create engineering task':'Add knowledge note'}</button>}
      </div>
      {navigationBlocked&&<p className="text-xs" data-tenant-eng-state="attention">Finish or cancel the current edit, or reconcile its submission, before changing project tools.</p>}
      {['catalogue','repositories'].includes(view)?<EngineeringCatalogue key={selected+':'+view} repositoryOnly={view==='repositories'} tenantId={tenantId} principalId={principalId} projectId={selected} owner={owner} allowed={allowed} onBlocked={setCatalogueBlocked} onOpenTask={onOpenTask}/>:view==='incidents'?<EngineeringIncidents key={selected} tenantId={tenantId} principalId={principalId} projectId={selected} owner={owner} allowed={allowed} onBlocked={setCatalogueBlocked} onOpenTask={onOpenTask}/>:<>
      {editor&&<form onSubmit={submit} className="grid gap-2">
        <label>Category<select className={field} value={kind} disabled={blocked} onChange={event=>setKind(event.target.value)}>{(view==='tasks'?TASK_TYPES:NOTE_TYPES).map(value=><option key={value}>{value}</option>)}</select></label>
        <label>Title<input className={field} required maxLength={140} value={title} disabled={blocked} onChange={event=>setTitle(event.target.value)}/></label>
        <label>{view==='tasks'?'Work description and acceptance criteria':'Procedure or reference (no credentials)'}<textarea className={field} required maxLength={view==='tasks'?5000:9500} rows={4} value={body} disabled={blocked} onChange={event=>setBody(event.target.value)}/></label>
        <p className="text-xs">{view==='tasks'?'Incident remediation is a governed work task, not proof of service outage or resolution.':'Knowledge is a project-owned note, not a verified provider connection.'}</p>
        <div className="flex gap-2"><button className={btn} disabled={busy||!allowed||!title.trim()||!body.trim()} type="submit">{busy?'Verifying…':pending.current?'Retry same submission':'Save to EOS'}</button><button className={btn} type="button" disabled={blocked} onClick={resetEditor}>Cancel</button></div>
      </form>}
      {outcome&&<p role="status" data-tenant-eng-state={outcome[0]}>{outcome[1]}</p>}
      {detailError?<p role="alert" data-tenant-eng-state="danger">{detailError}</p>:rows===null?<p role="status">Checking source records…</p>:rows.length===0?<p>No records on this verified page.</p>:
        <div className="grid gap-1">{rows.map(row=>view==='tasks'?
          <div key={row.task_id} className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 py-1">
            <span>{row.title}</span><span data-tenant-eng-state={STATUS[row.status][1]} style={{color:semantic[STATUS[row.status][1]]}}>{STATUS[row.status][0]}</span>
            <button type="button" className={btn} disabled={navigationBlocked} onClick={()=>onOpenTask?.(selected,row.task_id)}>Open task</button>
          </div>:<details key={row.note_id} className="border-b border-slate-200 py-1"><summary>{row.body.split('\n')[0]}</summary><p className="whitespace-pre-wrap break-words">{row.body}</p></details>)}</div>}
      <div className="flex gap-2">{page>0&&<button className={btn} disabled={navigationBlocked} onClick={()=>setPage(value=>Math.max(0,value-50))}>Previous records</button>}{more&&<button className={btn} disabled={navigationBlocked} onClick={()=>setPage(value=>value+50)}>More records</button>}</div>
      {!allowed&&rows!==null&&<p className="text-xs">Creation requires current Projects update authority. Use the source project to perform your independently authorized work.</p>}
      </>}
    </>}
  </section>;
}
/* ARTIFACT: client/src/components/engineering/TenantEngineeringWork.jsx
 * VERSION: v1.5.0-OBSERVABLE-SOURCE-REFRESH
 * AUTHORITY BOUNDARY: Existing EOS Projects owns all mutations.
 * TENANT POSTURE: Exact selected tenant and current principal.
 * FAIL-CLOSED POSTURE: No records or actions on unverifiable source.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
