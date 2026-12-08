/**
 * TITLE: WILSY OS HR23 Independent Founder Agreement Finance Review
 * VERSION: v1.0.0-HR23-FINANCE-DOSSIER-WORKFLOW
 * AUTHORITY: EOS Finance Controller IAM and source-owned Finance command.
 * EPITOME: Verify the exact approved allocation then review a gross salary and
 * policy-calculated cost without treating it as a reservation or contract.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderAgreementFinanceReview.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace, EOS HR23 employment-agreements.
 * CERTIFICATION / UPDATE DATE: 2026-12-02
 * CHANGELOG: v1.0.0-HR23-FINANCE-DOSSIER-WORKFLOW introduces task-bound
 * Finance verification, explicit monthly salary proposal and persisted readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate PII, no client approval assertion.
 * TENANT BOUNDARY: Exact current tenant/principal, task revision, source readback.
 * AUTHORITY BOUNDARY: EOS remains exclusive authority, no employment command.
 * FINANCIAL AUTHORITY BOUNDARY: No budget reserve, execution or settlement.
 */
import React, {useEffect, useRef, useState} from 'react';
import api from '../../services/api.js';

const TASK_PATTERN=/^FOUNDER_AGREEMENT_FINANCE:(FAG-[A-F0-9]{32}):REVIEW$/;
const DENIAL_PATTERN=/^[A-Z][A-Z0-9_]{2,96}$/;

export default function FounderAgreementFinanceReview({task,tenantId,principalId,scopeKey,onVerified}){
  const match=typeof task?.work_item_id==='string'?TASK_PATTERN.exec(task.work_item_id):null;
  const admitted=Boolean(match&&task.kind==='HR_FOUNDER_AGREEMENT_FINANCE_REVIEW'
    &&task.source==='HR'&&Number.isSafeInteger(task.revision)&&task.revision>=1
    &&task.owner_principal_id===principalId&&typeof tenantId==='string'&&tenantId.trim());
  const [state,setState]=useState({phase:'IDLE',allocation:null,message:''});
  const [monthly,setMonthly]=useState('');
  const [reason,setReason]=useState('');
  const [acknowledged,setAcknowledged]=useState(false);
  const current=useRef('');
  const snapshot=String(scopeKey||'')+':'+String(task?.source_key||'')+':'+String(task?.revision||'');
  useEffect(()=>{
    current.current=snapshot;
    setState({phase:'IDLE',allocation:null,message:''});
    setMonthly('');setReason('');setAcknowledged(false);
  },[snapshot]);
  if(!admitted)return <p role="alert" className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-900">The Finance task identity is not verified. No command is available.</p>;

  const dossierId=match[1];
  const verify=async()=>{
    const expected=snapshot;
    setState({phase:'CHECKING',allocation:null,message:''});
    try{
      const response=await api.get('/hr/founder/employment-agreements/drafts/'
        +encodeURIComponent(dossierId)+'/finance-readiness',{headers:{'X-Tenant-ID':tenantId}});
      if(current.current!==expected)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-AGREEMENT-FINANCE-READINESS/V1'
        ||data.tenant_id!==tenantId||data.dossier_id!==dossierId
        ||data.dossier_revision!==task.revision
        ||!Number.isSafeInteger(data.allocation_revision)||data.allocation_revision<2
        ||data.approved_allocation_verified!==true
        ||data.salary_affordability_verified!==false
        ||data.allocation_reserved_for_employment!==false
        ||data.agreement_executed!==false||data.employee_admitted!==false){
        throw Error('FINANCE_AGREEMENT_EVIDENCE_INVALID');
      }
      setState({phase:'VERIFIED',allocation:data,message:''});
    }catch(error){
      if(current.current!==expected)return;
      const value=error?.response?.data?.detail||'';
      const safe=typeof value==='string'&&DENIAL_PATTERN.test(value)
        ?value:'Finance authority or source readback unavailable';
      setState({phase:'FAILED',allocation:null,message:safe+'. No compensation decision was recorded.'});
    }
  };
  const submit=async(event)=>{
    event.preventDefault();
    if(state.phase!=='VERIFIED'||!acknowledged||reason.trim().length<30)return;
    if(!/^(?:0|[1-9]\d{0,10})(?:\.\d{1,2})?$/.test(monthly)||Number(monthly)<=0)return;
    const amount=monthly.split('.'),minor=Number(amount[0])*100+Number((amount[1]||'').padEnd(2,'0'));
    if(!Number.isSafeInteger(minor)||minor<1||minor>10**14)return;
    const expected=snapshot;
    setState(current=>({...current,phase:'SUBMITTING',message:''}));
    try{
      const response=await api.post('/hr/founder/employment-agreements/drafts/'
        +encodeURIComponent(dossierId)+'/finance-review',{
          expected_revision:task.revision,
          expected_allocation_revision:state.allocation.allocation_revision,
          gross_compensation_minor:minor,reason:reason.trim(),
        },{headers:{'X-Tenant-ID':tenantId}});
      if(current.current!==expected)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-AGREEMENT-FINANCE-REVIEW/V1'
        ||data.tenant_id!==tenantId||data.dossier_id!==dossierId
        ||data.dossier_revision!==task.revision+1
        ||data.finance_review_recorded!==true
        ||data.budget_reserved!==false||data.agreement_executed!==false
        ||data.employee_admitted!==false){
        throw Error('FINANCE_AGREEMENT_DECISION_UNVERIFIED');
      }
      const reconciled=typeof onVerified==='function'&&await onVerified();
      setState({phase:reconciled?'DONE':'PERSISTED_UNRECONCILED',allocation:null,
        message:reconciled?'EOS Finance review persisted and the work queue reconciled. Budget remains unreserved.':
          'EOS returned a finance review receipt, but My Work readback could not reconcile the task. Refresh before continuing.'});
    }catch(error){
      if(current.current!==expected)return;
      const value=error?.response?.data?.detail||'';
      const safe=typeof value==='string'&&DENIAL_PATTERN.test(value)
        ?value:'Finance review could not be verified';
      setState({phase:'FAILED',allocation:null,message:safe+'. No completion is claimed; verify source before retrying.'});
    }
  };
  return <section aria-label="Founder agreement Finance review" className="rounded-lg border border-sky-300 bg-sky-50 p-4 text-slate-900">
    <h3 className="text-base font-bold text-slate-950">Review agreement compensation</h3>
    <p className="mt-1 text-sm leading-6 text-slate-800">Verify the approved EOS Finance allocation before reviewing the monthly salary. Review does not reserve funds, sign a contract or admit an employee.</p>
    <p className="mt-2 text-xs text-slate-700">Source: {dossierId} · Revision {task.revision}</p>
    {state.phase!=='DONE'&&state.phase!=='PERSISTED_UNRECONCILED'&&<button type="button" onClick={()=>void verify()}
      disabled={state.phase==='CHECKING'||state.phase==='SUBMITTING'}
      className="mt-3 min-h-11 rounded-md bg-blue-900 px-4 py-2 text-sm font-bold text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
      {state.phase==='CHECKING'?'Verifying Finance…':'Verify approved allocation'}
    </button>}
    {state.phase==='VERIFIED'&&<form onSubmit={submit} className="mt-4 grid gap-3">
      <p role="status" className="text-sm font-semibold text-green-800">Approved allocation verified at revision {state.allocation.allocation_revision}. Exact salary remains subject to policy and cost validation.</p>
      <label className="grid gap-1 text-sm font-semibold text-slate-900">Gross monthly salary (ZAR)
        <input type="text" inputMode="decimal" autoComplete="off" required value={monthly}
          onChange={e=>setMonthly(e.target.value)} placeholder="e.g. 45000.00"
          className="min-h-11 rounded-md border border-slate-500 bg-white px-3 py-2 text-slate-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800"/>
      </label>
      <label className="grid gap-1 text-sm font-semibold text-slate-900">Independent Finance decision reason
        <textarea required minLength={30} maxLength={2000} rows={3} value={reason}
          onChange={e=>setReason(e.target.value)} placeholder="Record the financial basis of this proposed compensation."
          className="rounded-md border border-slate-500 bg-white p-3 text-slate-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800"/>
      </label>
      <label className="flex items-start gap-2 text-sm text-slate-900">
        <input type="checkbox" checked={acknowledged} onChange={e=>setAcknowledged(e.target.checked)}
          className="mt-1 size-4 accent-blue-900"/>
        I understand this is a Finance review only. Budget/FTE reservation, legal approval, signing and admission are separate.
      </label>
      <button type="submit" disabled={!acknowledged||reason.trim().length<30||!monthly.trim()}
        className="min-h-11 rounded-md bg-blue-900 px-4 py-2 text-sm font-bold text-white disabled:cursor-not-allowed disabled:bg-slate-400">
        Record independent Finance review
      </button>
    </form>}
    {state.message&&<p role={state.phase==='DONE'?'status':'alert'}
      className={'mt-3 text-sm font-semibold '+(state.phase==='DONE'?'text-green-800':'text-red-900')}>{state.message}</p>}
  </section>;
}

// ARTIFACT: client/src/components/workspaces/FounderAgreementFinanceReview.jsx
// VERSION: v1.0.0-HR23-FINANCE-DOSSIER-WORKFLOW
// AUTHORITY BOUNDARY: UI only; all review decisions are source-owned EOS.
// TENANT POSTURE: Exact task, principal, tenant and revision validated on readback.
// FAIL-CLOSED POSTURE: No unverified or unreconciled review can be marked complete.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
