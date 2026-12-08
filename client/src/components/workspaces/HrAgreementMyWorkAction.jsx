/**
 * TITLE: WILSY OS My Work Employment Agreement Source Execution
 * VERSION: v1.0.0-P0-HR-AGREEMENT-INPLACE-EXECUTION
 * AUTHORITY: Tenant EOS offer-create, candidate-read and headcount-read IAM.
 * EPITOME: Execute a current maker-owned HR agreement preparation from My Work,
 * validate the source case, persist the command and verify both receipt and work removal.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/HrAgreementMyWorkAction.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace, EOS tenant_employment_agreement_router,
 * shared My Work projection and tenant offer registry.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-P0-HR-AGREEMENT-INPLACE-EXECUTION introduces exact-scope
 * source read, revision-bound POST, idempotent receipt replay and task removal proof.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant profile, salary, PDF or identity bytes.
 * TENANT BOUNDARY: Tenant comes from current authenticated session and EOS rechecks it.
 * AUTHORITY BOUNDARY: Preparation only; not signing, approval, employee admission or IAM.
 * FINANCIAL AUTHORITY BOUNDARY: Independent Finance source only, no money execution.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

const ITEM=/^AGREEMENT_PREPARE:([A-Za-z0-9][A-Za-z0-9._:-]{3,179})$/;

function sourceCase(payload,tenantId,offerId,revision){
  const row=payload?.case;
  if(payload?.schema!=='WILSY-HR23-TENANT-AGREEMENT-CASE/V1'
    ||row?.tenant_id!==tenantId||row.offer_id!==offerId
    ||row.offer_revision!==revision||row.candidate_stage!=='SELECTED'
    ||row.offer_status!=='APPROVED'
    ||row.checks?.approved_requisition!=='VERIFIED'
    ||row.checks?.candidate_offer_binding!=='VERIFIED'
    ||row.checks?.committed_budget_and_fte!=='VERIFIED'
    ||!Number.isSafeInteger(row.candidate_revision)||row.candidate_revision<1
    ||!Number.isSafeInteger(row.requisition_revision)||row.requisition_revision<1
    ||row.agreement_executed!==false||row.employee_admitted!==false
    ||row.iam_granted!==false)throw new Error('HR23_AGREEMENT_MY_WORK_SOURCE_INVALID');
  return row;
}

function preparationReceipt(payload,tenantId,caseRow){
  const row=payload?.record;
  if(payload?.schema!=='WILSY-HR23-TENANT-AGREEMENT-PREPARATION/V1'
    ||payload.tenant_id!==tenantId
    ||row?.offer_id!==caseRow.offer_id
    ||row.offer_revision!==caseRow.offer_revision
    ||row.candidate_id!==caseRow.candidate_id
    ||row.candidate_revision!==caseRow.candidate_revision
    ||row.requisition_id!==caseRow.requisition_id
    ||row.requisition_revision!==caseRow.requisition_revision
    ||!/^EAP-[A-F0-9]{32}$/.test(row.preparation_id||'')
    ||row.status!=='PREPARATION_AWAITING_INDEPENDENT_APPROVALS'
    ||row.document_generated!==false||row.agreement_executed!==false
    ||row.employee_admitted!==false||row.iam_granted!==false)
    throw new Error('HR23_AGREEMENT_MY_WORK_RECEIPT_INVALID');
  return row;
}

export default function HrAgreementMyWorkAction({item,tenantId,principalId,onCompleted}){
  const offerId=ITEM.exec(item?.work_item_id||'')?.[1];
  const safe=Boolean(offerId&&tenantId&&principalId
    &&item?.owner_principal_id===principalId
    &&Number.isSafeInteger(item?.revision)&&item.revision>=1
    &&item.kind==='HR_TENANT_AGREEMENT_PREPARE');
  const scope=JSON.stringify([tenantId,principalId,item?.work_item_id,item?.revision]);
  const active=useRef(scope);active.current=scope;
  const sequence=useRef(0),keyRef=useRef(null);
  const [state,setState]=useState({status:'IDLE',caseRow:null,message:''});
  const [busy,setBusy]=useState(false);

  const refresh=useCallback(async()=>{
    if(!safe)return;
    const generation=++sequence.current,requested=scope;
    setState({status:'LOADING',caseRow:null,message:''});
    try{
      const url='/hr/employment-agreements/offers/'+encodeURIComponent(offerId);
      const response=await api.get(url,{headers:{'X-Tenant-ID':tenantId}});
      const checked=sourceCase(response?.data,tenantId,offerId,item.revision);
      if(generation!==sequence.current||active.current!==requested)return;
      setState({status:'READY',caseRow:checked,message:''});
    }catch(error){
      if(generation!==sequence.current||active.current!==requested)return;
      setState({status:'BLOCKED',caseRow:null,message:error?.response?.status===403
        ?'Current capacity is not authorized for this agreement work.'
        :'This task no longer has a verified eligible agreement source. Refresh My Work to reconcile it.'});
    }
  },[safe,scope,tenantId,offerId,item?.revision]);

  useEffect(()=>{
    keyRef.current=null;
    if(safe)void refresh();
    return()=>{sequence.current+=1;};
  },[refresh,safe]);

  const execute=async()=>{
    const row=state.caseRow,requested=scope;
    if(!safe||busy||state.status!=='READY'||!row)return;
    const key=keyRef.current||(keyRef.current='hr23-mywork-'+crypto.randomUUID());
    setBusy(true);
    setState(value=>({...value,status:'SAVING',message:''}));
    try{
      const url='/hr/employment-agreements/offers/'+encodeURIComponent(offerId)+'/preparations';
      const command=await api.post(url,{
        expected_offer_revision:row.offer_revision,
        expected_candidate_revision:row.candidate_revision,
        expected_requisition_revision:row.requisition_revision,
      },{headers:{'X-Tenant-ID':tenantId,'Idempotency-Key':key}});
      const admitted=preparationReceipt(command?.data,tenantId,row);
      const read=await api.get(url,{headers:{'X-Tenant-ID':tenantId}});
      const confirmed=preparationReceipt(read?.data,tenantId,row);
      if(admitted.preparation_id!==confirmed.preparation_id)
        throw new Error('HR23_AGREEMENT_MY_WORK_REPLAY_DIFFERENCE');
      if(active.current!==requested)return;
      const removed=await onCompleted?.(item.source_key);
      if(active.current!==requested)return;
      if(removed!==true)
        throw new Error('HR23_AGREEMENT_MY_WORK_TASK_NOT_RECONCILED');
      setState({status:'COMPLETE',caseRow:null,
        message:'Preparation recorded in EOS and removed from current My Work. Independent Legal, identity and signing remain outstanding.'});
    }catch(error){
      if(active.current!==requested)return;
      setState({status:'BLOCKED',caseRow:null,message:error?.response?.status===403
        ?'Your agreement preparation permission was denied.'
        :'Completion could not be fully reconciled. No signing or employee admission has been claimed. Refresh the source before retrying.'});
    }finally{if(active.current===requested)setBusy(false);}
  };

  if(!safe)return null;
  return <section aria-label="Execute employment agreement preparation" className="grid gap-3 rounded-lg border border-blue-200 bg-white p-3">
    <h3 className="text-sm font-bold text-slate-900">Prepare employment agreement</h3>
    {state.status==='LOADING'&&<p role="status" className="text-xs text-slate-700">Verifying source authority, candidate and Finance reservation…</p>}
    {state.status==='READY'&&<>
      <p className="text-sm font-semibold text-blue-900">{state.caseRow.position_title}</p>
      <p className="text-xs leading-5 text-slate-700">The offer, selected candidate, approved requisition and active budget/FTE reservation are verified for this preparation step.</p>
      <button type="button" className="min-h-11 w-fit rounded-lg border border-indigo-700 bg-indigo-50 px-4 py-2 text-sm font-bold text-indigo-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
        disabled={busy} onClick={()=>void execute()}>
        Start governed agreement preparation
      </button>
    </>}
    {state.status==='SAVING'&&<p role="status" className="text-xs text-slate-700">Recording and reconciling agreement work…</p>}
    {state.status==='BLOCKED'&&<p role="alert" className="text-xs font-semibold text-red-800">{state.message}</p>}
    {state.status==='COMPLETE'&&<p role="status" className="text-xs font-semibold text-green-800">{state.message}</p>}
    {(state.status==='BLOCKED'||state.status==='IDLE')&&<button type="button" className="min-h-11 w-fit rounded-md border border-blue-700 bg-white px-3 text-sm font-semibold text-blue-900"
      disabled={busy} onClick={()=>void refresh()}>Reverify agreement source</button>}
    <p className="text-xs leading-5 text-slate-700">This action creates preparation evidence only. It does not generate a signed contract or admit an employee.</p>
  </section>;
}

/*
 * ARTIFACT: client/src/components/workspaces/HrAgreementMyWorkAction.jsx
 * VERSION: v1.0.0-P0-HR-AGREEMENT-INPLACE-EXECUTION
 * AUTHORITY BOUNDARY: Exact authenticated source command with independent readback.
 * TENANT POSTURE: Per-session tenant and principal rechecked by EOS.
 * FAIL-CLOSED POSTURE: Unverified source or missing receipt cannot claim completed.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
