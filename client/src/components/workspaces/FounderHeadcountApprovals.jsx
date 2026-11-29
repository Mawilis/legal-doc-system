/**
 * TITLE: WILSY OS — Canonical Founder Headcount Decisions
 * VERSION: v1.0.1-EXACT-EOS-FOUNDER-ERROR-GUIDANCE
 * AUTHORITY: Python EOS headcount-requisition read and decision IAM exclusively.
 * EPITOME: Source-verified exact-tenant Founder Owner queue for compensating decisions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderHeadcountApprovals.jsx
 * COLLABORATION / OWNERSHIP: Owner global authenticated chrome, HrDashboard independent decision component and EOS registry.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.1 distinguishes canonical Founder designation failure, separately assigned Owner IAM denial and stale EOS route, while withholding unverified records.
 * CHANGELOG: v1.0.0 supplies a fail-closed exact-WILSY Owner view of existing headcount requisitions with server-owned maker flags, EOS status, audited compensating acknowledgement and refreshed source readback. No IAM is issued here.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; AGENTS.md.
 * SECURITY / PRIVACY POSTURE: No credential storage; no requester identity, candidate PII, employee admission or synthetic records.
 * TENANT BOUNDARY: Exact canonical WILSY employer and selected EOS Owner session only.
 * AUTHORITY BOUNDARY: Backend independently requires assigned headcount decision permission and validates every compensating decision.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution, payroll or hiring authorization.
 */
import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {useAuth} from '../../contexts/authContext.jsx';
import {useTenants} from '../../contexts/tenantContext.jsx';
import api from '../../services/api.js';
import {HeadcountIndependentDecision} from '../hr/FounderHeadcountStart.jsx';
import {workStatusClasses} from '../../theme/workStatus.js';

const TENANT='WILSYTENANT-4CD2FZ4O';
const PAGE_SIZE=25;
const verified = (value,offset) => value?.schema==='WILSY-HEADCOUNT-OVERVIEW/V1'
  && value?.source==='EOS_HEADCOUNT_REQUISITIONS'
  && value?.tenant_id===TENANT
  && value.limit===PAGE_SIZE && value.offset===offset
  && Number.isSafeInteger(value.total) && value.total>=0
  && typeof value.hasMore==='boolean'
  && Array.isArray(value.items) && value.items.length<=PAGE_SIZE
  && value.items.every(item=>item && /^REQ-[A-F0-9]{24}$/.test(item.requisition_id)
    && typeof item.position_title==='string'
    && typeof item.department_id==='string'
    && Number.isSafeInteger(item.revision) && item.revision>=1
    && Number.isSafeInteger(item.headcount) && item.headcount>=1
    && typeof item.current_principal_is_maker==='boolean'
    && ['DRAFT','SUBMITTED','APPROVED','REJECTED'].includes(item.status));

export default function FounderHeadcountApprovals(){
  const auth=useAuth()||{};
  const {activeTenant}=useTenants();
  const navigate=useNavigate();
  const user=auth.user||{};
  const activeTenantId=activeTenant?.tenantId||activeTenant?.tenant_id||activeTenant?.id;
  const allowed=user.role==='tenant_owner' && user.tenantId===TENANT
    && auth.tenantId===TENANT && activeTenantId===TENANT
    && typeof user.id==='string' && !!user.id;
  const scope=[user.id,user.role,user.tenantId,auth.sessionGeneration,activeTenantId].join('|');
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const [state,setState]=useState({status:'PENDING',items:[],total:0,hasMore:false,error:''});
  const [offset,setOffset]=useState(0);
  const load=useCallback(async()=>{
    const requestedScope=scope;
    if(!allowed){setState({status:'DENIED',items:[],total:0,hasMore:false,error:'OWNER_SESSION_REQUIRED'});return;}
    setState(previous=>({...previous,status:'PENDING',error:''}));
    try{
      const result=await api.get('/hr/headcount-requisitions/overview',{
        params:{limit:PAGE_SIZE,offset},headers:{'X-Tenant-ID':TENANT}
      });
      if(scopeRef.current!==requestedScope)return;
      if(!verified(result?.data,offset))throw new Error('HEADCOUNT_OVERVIEW_CONTRACT_INVALID');
      setState({status:'VERIFIED',items:result.data.items,total:result.data.total,hasMore:result.data.hasMore,error:''});
    }catch(error){
      if(scopeRef.current!==requestedScope)return;
      const detail=error?.response?.data?.detail;
      const reason=typeof detail==='string' ? detail
        :typeof detail?.error_code==='string' ? detail.error_code
        :typeof error?.response?.data?.error_code==='string' ? error.response.data.error_code
        :null;
      const code=error?.response?.status===403
        ? reason==='HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          ? 'HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          : 'HEADCOUNT_OWNER_READ_PERMISSION_DENIED'
        :error?.response?.status===401?'OWNER_SESSION_INVALID'
        :error?.response?.status===404?'HEADCOUNT_OWNER_ROUTE_UNAVAILABLE'
        :error?.message==='HEADCOUNT_OVERVIEW_CONTRACT_INVALID'?'HEADCOUNT_OVERVIEW_CONTRACT_INVALID'
        :'HEADCOUNT_SOURCE_UNAVAILABLE';
      setState({status:'ERROR',items:[],total:0,hasMore:false,error:code});
    }
  },[allowed,scope,offset]);
  useEffect(()=>{load();},[load]);
  const submitted=useMemo(()=>state.items.filter(item=>item.status==='SUBMITTED'),[state.items]);
  if(!allowed)return <main className="p-6 text-slate-900" role="alert">Canonical WILSY Owner session required. No requisition data was disclosed.</main>;
  return <main className="min-h-[65vh] bg-slate-50 p-4 text-slate-900 sm:p-7">
    <div className="mx-auto max-w-6xl space-y-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs font-bold uppercase tracking-wide text-slate-600">People · WILSY employer</p>
          <h1 className="mt-1 text-2xl font-extrabold text-slate-950">Founder headcount decisions</h1>
          <p className="mt-1 max-w-3xl text-sm leading-6 text-slate-700">Review source-verified submitted requisitions. A same-principal Founder decision is an explicitly acknowledged compensating control—not an independent approval.</p>
        </div>
        <button type="button" onClick={()=>navigate('/headquarters')} className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-bold text-blue-900">Back to Headquarters</button>
      </header>
      <section className="rounded-xl border border-slate-300 bg-white p-4 sm:p-5" aria-label="Authorized headcount review">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold text-slate-900">Requisitions awaiting a decision</h2>
          <button type="button" disabled={state.status==='PENDING'} onClick={load}
            className="rounded-lg border border-blue-300 bg-white px-4 py-2 text-sm font-bold text-blue-900 disabled:opacity-60">Refresh authorized source</button>
        </div>
        {state.status==='PENDING'&&<p role="status" className="mt-4 text-sm text-slate-700">Checking current EOS headcount authority…</p>}
        {state.status==='ERROR'&&<p role="alert" className="mt-4 rounded-lg border border-red-300 bg-red-50 p-4 text-sm font-semibold text-red-950">{state.error==='HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED'
          ?'EOS did not verify the unique active Founder designation for this principal and employer. The Owner session alone does not establish Founder status. No records were disclosed.'
          :state.error==='HEADCOUNT_OWNER_READ_PERMISSION_DENIED'
            ?'EOS denied headcount read for your selected Owner session. The running EOS may be outdated, or the current Owner role assignment may lack headcount read authority. Revalidate the EOS process and current IAM assignment; this page cannot issue permissions.'
          :state.error==='HEADCOUNT_OWNER_ROUTE_UNAVAILABLE'
            ?'The running Python EOS has no canonical headcount overview endpoint. Restart the updated backend from the exact HR14 branch; refreshing the browser cannot update server routes.'
          :state.error==='OWNER_SESSION_INVALID'?'Owner session expired. Sign in again to revalidate EOS authority.'
          :'EOS did not verify the headcount register. No requisitions have been represented as empty. Diagnostic: '+state.error}</p>}
        {state.status==='VERIFIED'&&<div className="mt-4 space-y-3">
          <p className="text-sm text-slate-700">{submitted.length} submitted request(s) on this verified page · {state.total} total records across this employer</p>
          {submitted.length===0&&<p className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">No submitted requisitions on this page. Other pages may contain additional requests.</p>}
          {submitted.map(item=><article key={item.requisition_id} className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2"><h3 className="text-base font-bold text-slate-950">{item.position_title}</h3><span className={workStatusClasses(item.status)}>SUBMITTED</span></div>
                <p className="mt-1 break-all text-xs text-slate-600">{item.requisition_id}</p>
                <p className="mt-2 text-sm text-slate-700">{item.department_id} · {item.work_location} · {item.headcount} seat(s)</p>
                <p className="mt-1 text-xs font-semibold text-slate-700">{item.current_principal_is_maker?'Founder compensating acknowledgement required':'Independent reviewer eligibility still verified by EOS'}</p>
              </div>
              <HeadcountIndependentDecision tenantId={TENANT} admitted={true} founderOwnerMode={true}
                requisition={{id:item.requisition_id,title:item.position_title,department:item.department_id,location:item.work_location,
                  headcount:item.headcount,revision:item.revision,status:item.status,current_principal_is_maker:item.current_principal_is_maker}}
                onDecided={load}/>
            </div>
          </article>)}
          <div className="flex items-center justify-between gap-3 pt-2">
            <button type="button" disabled={offset===0} onClick={()=>setOffset(v=>Math.max(0,v-PAGE_SIZE))}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-bold text-blue-900 disabled:opacity-50">Previous</button>
            <span className="text-xs font-semibold text-slate-700">Records {offset+1}–{Math.min(offset+PAGE_SIZE,state.total)} of {state.total}</span>
            <button type="button" disabled={!state.hasMore} onClick={()=>setOffset(v=>v+PAGE_SIZE)}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-bold text-blue-900 disabled:opacity-50">Next</button>
          </div>
        </div>}
      </section>
    </div>
  </main>;
}

// ARTIFACT: client/src/components/workspaces/FounderHeadcountApprovals.jsx
// VERSION: v1.0.1-EXACT-EOS-FOUNDER-ERROR-GUIDANCE
// AUTHORITY BOUNDARY: EOS-assigned Owner headcount read and decision IAM; no grant.
// TENANT POSTURE: Canonical WILSY only, session scoped.
// FAIL-CLOSED POSTURE: Unverified reads and command outcomes are never treated as successes.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
