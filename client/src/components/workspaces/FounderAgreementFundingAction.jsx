/**
 * TITLE: WILSY HR23 Finance Agreement Funding Action
 * VERSION: v1.0.0-HR23-FUNDING-HOLD-RELEASE-UI
 * AUTHORITY: Source-admitted HR18 Finance Controller only.
 * EPITOME: Operate exact FEI-derived budget/FTE hold and audited cancellation
 * release with authoritative EOS readback and no client-inferred completion.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderAgreementFundingAction.jsx
 * COLLABORATION / OWNERSHIP: My Work, Founder Finance review and EOS reservation.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-HR23-FUNDING-HOLD-RELEASE-UI verifies exact FAG and revision
 * before a CAS mutation, confirms persisted reservation state, and refreshes
 * the task queue; cancellation evidence remains an independently checked gate.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No salary or compensation cost disclosed.
 * TENANT BOUNDARY: Exact current principal, tenant and task-source revision.
 * AUTHORITY BOUNDARY: No contract, identity acceptance or employee admission.
 * FINANCIAL AUTHORITY BOUNDARY: Budget/FTE hold only; no payment/settlement.
 */
import React, {useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

const KEY=/^FOUNDER_AGREEMENT_FUNDING:(FAG-[A-F0-9]{32}):(RESERVE|RELEASE)$/;
const CODE=/^[A-Z][A-Z0-9_]{2,100}$/;
const BASE='/hr/founder/agreement-reservations/dossiers/';

export default function FounderAgreementFundingAction({
  task,tenantId,principalId,scopeKey,onVerified,
}){
  const match=typeof task?.work_item_id==='string'?KEY.exec(task.work_item_id):null;
  const action=match?.[2];
  const valid=Boolean(match&&task?.source==='HR'
    &&task?.kind==='HR_FOUNDER_AGREEMENT_FUNDING_'+action
    &&Number.isSafeInteger(task.revision)&&task.revision>=1
    &&task.owner_principal_id===principalId
    &&typeof tenantId==='string'&&tenantId.length>0);
  const [state,setState]=useState({phase:'IDLE',source:null,message:''});
  const [reason,setReason]=useState('');
  const [ack,setAck]=useState(false);
  const current=useRef('');
  const scope=String(scopeKey||'')+':'+String(task?.source_key||'')
    +':'+String(task?.revision||'');
  useEffect(()=>{
    current.current=scope;
    setState({phase:'IDLE',source:null,message:''});
    setReason('');setAck(false);
  },[scope]);
  if(!valid)return <p role="alert" className="rounded-md border border-red-300 bg-red-50 p-3 text-sm text-red-900">
    Finance task identity or authority could not be verified. No command is available.
  </p>;
  const dossierId=match[1];
  const url=BASE+encodeURIComponent(dossierId);
  const verify=async()=>{
    const requested=scope;
    setState({phase:'CHECKING',source:null,message:''});
    try{
      const headers={'X-Tenant-ID':tenantId};
      const outcome=await api.get(url,{headers,forceNetworkRetry:true});
      if(current.current!==requested)return;
      const body=outcome?.data,record=body?.record;
      if(body?.schema!=='WILSY-HR23-FINANCE-RESERVATION/V1'
        ||body.tenant_id!==tenantId
        ||record?.agreement_executed!==false||record?.employee_admitted!==false
        ||record?.budget_reserved!==(record?.state==='RESERVED')){
        throw Error('HR23_RESERVATION_READBACK_INVALID');
      }
      if(action==='RESERVE'){
        if(record.state!=='NOT_RESERVED'||record.fte_reserved!==false){
          throw Error('HR23_RESERVATION_ALREADY_EXISTS');
        }
        const approved=await api.get('/hr/founder/employment-agreements/drafts/'
          +encodeURIComponent(dossierId)+'/finance-readiness',{headers,forceNetworkRetry:true});
        if(current.current!==requested)return;
        const evidence=approved?.data;
        if(evidence?.schema!=='WILSY-FOUNDER-AGREEMENT-FINANCE-READINESS/V1'
          ||evidence.tenant_id!==tenantId||evidence.dossier_id!==dossierId
          ||evidence.dossier_revision!==task.revision
          ||evidence.approved_allocation_verified!==true
          ||!Number.isSafeInteger(evidence.allocation_revision)
          ||evidence.allocation_revision<2
          ||evidence.allocation_reserved_for_employment!==false
          ||evidence.agreement_executed!==false
          ||evidence.employee_admitted!==false){
          throw Error('HR23_FINANCE_ALLOCATION_NOT_VERIFIED');
        }
        setState({phase:'VERIFIED',source:{
          allocationRevision:evidence.allocation_revision,
          dossierRevision:evidence.dossier_revision,
        },message:''});
      }else{
        if(record.state!=='RESERVED'
          ||record.revision!==task.revision
          ||record.fte_reserved!==true
          ||!Number.isSafeInteger(record.current_allocation_revision)
          ||record.current_allocation_revision<2){
          throw Error('HR23_RELEASE_RESERVATION_NOT_CURRENT');
        }
        if(!Number.isSafeInteger(record.cancelled_instruction_revision)
          ||record.cancelled_instruction_revision<2){
          setState({phase:'BLOCKED',source:null,message:
            'The Founder instruction is not an audited cancellation. Release remains disabled to protect the allocation.'});
          return;
        }
        setState({phase:'VERIFIED',source:{
          allocationRevision:record.current_allocation_revision,
          instructionRevision:record.cancelled_instruction_revision,
        },message:''});
      }
    }catch(error){
      if(current.current!==requested)return;
      const message=error?.response?.data?.detail;
      setState({phase:'FAILED',source:null,
        message:(typeof message==='string'&&CODE.test(message)
          ?message:'EOS Finance source could not be reconciled')+
          '. No budget or employee action is claimed.'});
    }
  };
  const perform=async(event)=>{
    event.preventDefault();
    if(state.phase!=='VERIFIED'||!state.source||!ack||reason.trim().length<30)return;
    const requested=scope;
    const expectedState=action==='RESERVE'?'RESERVED':'RELEASED';
    setState(old=>({...old,phase:'SUBMITTING',message:''}));
    try{
      const payload=action==='RESERVE'
        ?{expected_dossier_revision:task.revision,
          expected_allocation_revision:state.source.allocationRevision,
          reason:reason.trim()}
        :{expected_reservation_revision:task.revision,
          expected_allocation_revision:state.source.allocationRevision,
          expected_cancelled_instruction_revision:state.source.instructionRevision,
          reason:reason.trim()};
      const headers={'X-Tenant-ID':tenantId};
      const result=await api.post(action==='RESERVE'?url:url+'/release',payload,{headers});
      if(current.current!==requested)return;
      const receipt=result?.data;
      if(receipt?.schema!=='WILSY-HR23-FINANCE-RESERVATION/V1'
        ||receipt.tenant_id!==tenantId
        ||receipt.record?.dossier_id!==dossierId
        ||receipt.record?.state!==expectedState
        ||receipt.record?.agreement_executed!==false
        ||receipt.record?.employee_admitted!==false){
        throw Error('HR23_RESERVATION_RECEIPT_UNVERIFIED');
      }
      const read=await api.get(url,{headers,forceNetworkRetry:true});
      if(current.current!==requested)return;
      const confirmed=read?.data?.record;
      if(read?.data?.schema!=='WILSY-HR23-FINANCE-RESERVATION/V1'
        ||read.data.tenant_id!==tenantId
        ||confirmed?.reservation_id!==receipt.record.reservation_id
        ||confirmed?.revision!==receipt.record.revision
        ||confirmed?.state!==expectedState
        ||confirmed?.budget_reserved!==(expectedState==='RESERVED')
        ||confirmed?.fte_reserved!==(expectedState==='RESERVED')
        ||confirmed?.agreement_executed!==false
        ||confirmed?.employee_admitted!==false){
        throw Error('HR23_RESERVATION_PERSISTENCE_UNVERIFIED');
      }
      const done=typeof onVerified==='function'&&await onVerified();
      setState({phase:done?'DONE':'UNRECONCILED',source:null,
        message:done
          ?(action==='RESERVE'
            ?'EOS allocation and one FTE are reserved. Contract signing and employment remain outstanding.'
            :'EOS confirms the cancelled allocation and FTE were released. No employment was admitted.')
          :'EOS reservation readback succeeded but My Work did not reconcile. Refresh before continuing.'});
    }catch(error){
      if(current.current!==requested)return;
      const detail=error?.response?.data?.detail;
      const safe=typeof detail==='string'&&CODE.test(detail)
        ?detail:'EOS reservation mutation or readback unavailable';
      setState({phase:'FAILED',source:null,message:
        safe+'. Inspect source state before retrying; no success is claimed.'});
    }
  };
  return <section aria-label="Employment agreement funding action"
    className="rounded-lg border border-sky-300 bg-sky-50 p-4 text-slate-950">
    <h3 className="text-base font-bold">
      {action==='RESERVE'?'Reserve agreement budget and headcount':'Release cancelled agreement funds'}
    </h3>
    <p className="mt-1 text-sm leading-6 text-slate-800">
      {action==='RESERVE'
        ?'Hold exactly one approved FTE and the policy-calculated annual employer cost against the current EOS Finance allocation.'
        :'Refund only the exact reserved FTE and employer cost after EOS verifies cancellation and the complete Founder audit chain.'}
      {' '}Neither operation signs a contract, processes payroll or admits an employee.
    </p>
    <p className="mt-2 text-xs text-slate-700">Agreement {dossierId} · Source revision {task.revision}</p>
    {state.phase!=='DONE'&&state.phase!=='UNRECONCILED'&&
      <button type="button" disabled={state.phase==='CHECKING'||state.phase==='SUBMITTING'}
        onClick={()=>void verify()}
        className="mt-3 min-h-11 rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white disabled:bg-slate-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
        {state.phase==='CHECKING'?'Checking EOS authority…':'Verify Finance authority'}
      </button>}
    {state.phase==='VERIFIED'&&<form className="mt-4 grid gap-3" onSubmit={perform}>
      <p role="status" className="text-sm font-semibold text-green-800">EOS source and revision verified. Review the irreversible financial effect before submitting.</p>
      <label className="grid gap-1 text-sm font-semibold">
        Finance decision reason
        <textarea required minLength={30} maxLength={2000} value={reason}
          onChange={e=>setReason(e.target.value)} rows={3}
          placeholder="Explain the exact allocation hold or cancellation refund"
          className="rounded-md border border-slate-500 bg-white p-3 text-slate-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-800"/>
      </label>
      <label className="flex items-start gap-2 text-sm">
        <input type="checkbox" checked={ack} onChange={e=>setAck(e.target.checked)}
          className="mt-1 size-4 accent-blue-900"/>
        I authorize this Finance budget/FTE {action==='RESERVE'?'reservation':'release'} only. I do not authorize a signature, employee admission or payment.
      </label>
      <button type="submit" disabled={!ack||reason.trim().length<30}
        className="min-h-11 rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400">
        {action==='RESERVE'?'Commit approved funding':'Release cancelled funding'}
      </button>
    </form>}
    {state.message&&<p role={state.phase==='DONE'?'status':'alert'}
      className={'mt-3 text-sm font-semibold '+(state.phase==='DONE'?'text-green-800':'text-red-900')}>{state.message}</p>}
  </section>;
}

// ARTIFACT: client/src/components/workspaces/FounderAgreementFundingAction.jsx
// VERSION: v1.0.0-HR23-FUNDING-HOLD-RELEASE-UI
// AUTHORITY BOUNDARY: Independent Finance Controller with EOS readback.
 // TENANT POSTURE: Exact FAG, principal, task revision and current tenant.
 // FAIL-CLOSED POSTURE: No unverified mutation, refund or employment claim.
 // FINANCIAL EXECUTION AUTHORITY: Budget/FTE encumbrance, no payment/settlement.
 // END OF WILSY OS SOVEREIGN ARTIFACT
