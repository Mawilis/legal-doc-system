/**
 * TITLE: WILSY OS Tenant Employment Agreement Operating Desk
 * VERSION: v1.4.0-P0-EXACT-MY-WORK-HANDOFF
 * AUTHORITY: Existing authenticated People offer/candidate/headcount source IAM.
 * EPITOME: Task-first agreement preparation attached to exact tenant offer row.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrTenantAgreementCase.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard, shared AgreementExecutionStages,
 * EOS tenant_employment_agreement_router and HR23 client certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.4.0-P0-EXACT-MY-WORK-HANDOFF opens the exact offer's
 * agreement workspace following a source-owned My Work handoff and immediately
 * refreshes independently authorized EOS sources.
 * HISTORICAL CHANGELOG: v1.3.0-HR23-AUTHORITATIVE-FINANCE-UX differentiates source-verified
 * active Finance commitment from missing/revoked allocation and governs
 * preparation with idempotent EOS source reconciliation.
 * HISTORICAL CHANGELOG: v1.2.0-HR23-TENANT-PREPARATION-UX adds authorized preparation
 * submission with persistent EOS readback, revision binding, source-driven
 * next actions and honest blocked signing and admission.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: No decrypted candidate profile, salary or PDF.
 * TENANT BOUNDARY: Exact tenant and offer/candidate/requisition/readback checks.
 * AUTHORITY BOUNDARY: UI never grants capacity, employer signature or admission.
 * FINANCIAL AUTHORITY BOUNDARY: No finance execution or reservation mutations.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
import AgreementExecutionStages from '../workspaces/AgreementExecutionStages.jsx';

const ID=/^[A-Za-z0-9][A-Za-z0-9._:-]{3,179}$/;
const NEXT_ACTION={
  SUBMIT_OFFER_FOR_INDEPENDENT_APPROVAL:'Submit this draft offer through the governed Offers action.',
  INDEPENDENTLY_DECIDE_OFFER:'An authorized independent checker must decide this submitted offer.',
  COMMIT_TENANT_APPROVED_FINANCE_RESERVATION:'Finance approval, allocation or an active budget/FTE reservation needs independent source verification.',
  VERIFY_TENANT_AGREEMENT_POLICY_AND_SIGNING_SOURCES:'Finance commitment verified. Independent Legal, employee identity and signing sources are next.',
  RESOLVE_TERMINAL_OFFER_BEFORE_AGREEMENT:'This offer is terminal. Do not issue or sign an agreement from it.',
};

function verifiedPreparation(data,tenantId,offer){
 const row=data?.record;
 if(data?.schema!=='WILSY-HR23-TENANT-AGREEMENT-PREPARATION/V1'
   ||data.tenant_id!==tenantId||row?.offer_id!==offer.offer_id
   ||row.offer_revision!==offer.revision
   ||row.candidate_id!==offer.candidate_id
   ||row.requisition_id!==offer.requisition_id
   ||!/^EAP-[A-F0-9]{32}$/.test(row.preparation_id||'')
   ||row.status!=='PREPARATION_AWAITING_INDEPENDENT_APPROVALS'
   ||row.document_generated!==false||row.agreement_executed!==false
   ||row.employee_admitted!==false||row.iam_granted!==false)
   throw Error('HR23_PREPARATION_READBACK_INVALID');
 return row;
}

export default function HrTenantAgreementCase({tenantId,offer,scopeKey,focusOfferId}){
  const offerId=offer?.offer_id;
  const valid=Boolean(tenantId&&ID.test(offerId||'')&&offer?.candidate_id&&offer?.requisition_id);
  const scope=JSON.stringify([tenantId,scopeKey,offerId,offer?.revision]);
  const current=useRef(scope);current.current=scope;
  const generation=useRef(0);
  const [state,setState]=useState({status:'IDLE',caseRow:null,message:''});
  const [opened,setOpened]=useState(false);
  const [preparation,setPreparation]=useState({status:'IDLE',record:null});
  const [preparing,setPreparing]=useState(false);
  const [prepareMessage,setPrepareMessage]=useState({tone:'info',message:''});
  const idempotency=useRef(null);
  const read=useCallback(async()=>{
    if(!valid)return;
    const serial=++generation.current,origin=scope;
    setState({status:'PENDING',caseRow:null,message:''});
    try{
      const response=await api.get('/hr/employment-agreements/offers/'+encodeURIComponent(offerId),
        {headers:{'X-Tenant-ID':tenantId}});
      const data=response?.data,row=data?.case;
      if(data?.schema!=='WILSY-HR23-TENANT-AGREEMENT-CASE/V1'
        ||row?.tenant_id!==tenantId||row.offer_id!==offerId
        ||row.offer_revision!==offer.revision
        ||row.candidate_id!==offer.candidate_id
        ||row.requisition_id!==offer.requisition_id
        ||row.agreement_executed!==false||row.employee_admitted!==false
        ||row.iam_granted!==false
        ||row.checks?.candidate_offer_binding!=='VERIFIED'
        ||row.checks?.approved_requisition!=='VERIFIED'
        ||typeof row.position_title!=='string'||!row.position_title.trim()
        ||!Object.hasOwn(NEXT_ACTION,row.next_action))
        throw Error('HR23_TENANT_AGREEMENT_SOURCE_MISMATCH');
      let prepared=null;
      if(row.offer_status==='APPROVED'){
        try{
          const answer=await api.get('/hr/employment-agreements/offers/'
            +encodeURIComponent(offerId)+'/preparations',
            {headers:{'X-Tenant-ID':tenantId}});
          prepared=verifiedPreparation(answer?.data,tenantId,offer);
        }catch(error){
          if(error?.response?.status!==404)throw error;
        }
      }
      if(serial!==generation.current||origin!==current.current)return;
      setPreparation({status:prepared?'VERIFIED':'ABSENT',record:prepared});
      setState({status:'READY',caseRow:row,message:''});
    }catch(error){
      if(serial!==generation.current||origin!==current.current)return;
      setState({status:'FAILED',caseRow:null,message:error?.response?.status===403
        ?'Your active People role is not authorized to read all agreement sources.'
        :'Agreement evidence could not be verified. No document or signature has been created.'});
    }
  },[tenantId,offerId,offer?.revision,offer?.candidate_id,offer?.requisition_id,scope,valid]);
  useEffect(()=>{
    const focused=valid&&focusOfferId===offerId;
    setOpened(Boolean(focused));setState({status:'IDLE',caseRow:null,message:''});
    setPreparation({status:'IDLE',record:null});setPreparing(false);
    setPrepareMessage({tone:'info',message:''});idempotency.current=null;
    if(focused)void read();
    return()=>{generation.current+=1;};
  },[scope,focusOfferId,offerId,read,valid]);
  const prepare=async()=>{
    const row=state.caseRow,origin=scope;
    if(preparing||!row||state.status!=='READY'
      ||preparation.status!=='ABSENT'||row.offer_status!=='APPROVED'
      ||row.candidate_stage!=='SELECTED')return;
    const key=idempotency.current||(idempotency.current='hr23-tenant-'+crypto.randomUUID());
    setPreparing(true);
    setPrepareMessage({tone:'info',message:'Recording source-bound preparation…'});
    try{
      const uri='/hr/employment-agreements/offers/'+encodeURIComponent(offerId)+'/preparations';
      const response=await api.post(uri,{
        expected_offer_revision:row.offer_revision,
        expected_candidate_revision:row.candidate_revision,
        expected_requisition_revision:row.requisition_revision,
      },{headers:{'X-Tenant-ID':tenantId,'Idempotency-Key':key}});
      verifiedPreparation(response?.data,tenantId,offer);
      const confirmed=await api.get(uri,{headers:{'X-Tenant-ID':tenantId}});
      const receipt=verifiedPreparation(confirmed?.data,tenantId,offer);
      if(origin!==current.current)return;
      setPreparation({status:'VERIFIED',record:receipt});
      setPrepareMessage({tone:'success',message:'Preparation saved and independently read back. Legal, Finance, identity and signing remain separate approvals.'});
    }catch(error){
      if(origin!==current.current)return;
      setPrepareMessage({tone:'error',message:error?.response?.status===403
        ?'Current HR capacity is not authorized to prepare agreements.'
        :'Preparation was not confirmed. Refresh the case before retrying; the same request key will be used.'});
    }finally{if(origin===current.current)setPreparing(false);}
  };
  if(!valid)return null;
  return <section aria-label="Employment agreement case" className="mt-3 rounded-lg border border-[#b8cbe0] bg-white p-3">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h5 className="text-sm font-bold text-[#102a43]">Employment agreement</h5>
        <p className="mt-1 text-xs text-[#425a73]">For this tenant, candidate, approved position and offer.</p>
      </div>
      <button type="button" className="min-h-11 rounded-lg border border-[#7560aa] bg-[#eeeafd] px-3 text-xs font-bold text-[#29235a] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
        aria-expanded={opened} onClick={()=>{if(!opened)void read();setOpened(value=>!value);}}>
        {opened?'Close agreement case':'Open agreement case'}
      </button>
    </div>
    {opened&&<div className="mt-3" aria-live="polite">
      {state.status==='PENDING'&&<p role="status" className="text-xs text-[#425a73]">Verifying tenant agreement sources…</p>}
      {state.status==='FAILED'&&<p role="alert" className="text-xs font-semibold text-[#8a1f27]">{state.message}</p>}
      {state.status==='READY'&&<>
        <p className="text-sm font-bold text-[#173c70]">{state.caseRow.position_title}</p>
        <p className="mt-1 text-xs text-[#425a73]">Approved requisition and candidate-to-offer link verified. Independent agreement execution remains outstanding.</p>
        <AgreementExecutionStages checks={state.caseRow.checks}/>
        <p role="status" className="mt-2 text-xs font-semibold text-[#805000]">{NEXT_ACTION[state.caseRow.next_action]||'Next action requires authorized EOS source review.'}</p>
        {preparation.status==='VERIFIED'&&<p role="status" className="mt-2 text-xs font-semibold text-[#085a3d]">
          Governed agreement preparation recorded · Awaiting independent approvals
        </p>}
        {state.caseRow.offer_status==='APPROVED'&&state.caseRow.candidate_stage==='SELECTED'
          &&preparation.status==='ABSENT'&&<button type="button"
            className="mt-2 min-h-11 rounded-md border border-[#6952a3] bg-[#eae5fc] px-3 text-xs font-bold text-[#252055] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:opacity-60"
            disabled={preparing} onClick={()=>void prepare()}>
            {preparing?'Recording preparation…':'Start governed agreement preparation'}
          </button>}
        {prepareMessage.message&&<p role={prepareMessage.tone==='error'?'alert':'status'}
          className={'mt-2 text-xs font-semibold '+(prepareMessage.tone==='error'?'text-[#8a1f27]':prepareMessage.tone==='success'?'text-[#085a3d]':'text-[#425a73]')}>
          {prepareMessage.message}
        </p>}
        <p className="mt-1 text-xs text-[#425a73]">Founder-only signing permission is not transferable to this tenant or employee.</p>
        <button type="button" className="mt-3 min-h-11 rounded-md border border-[#9cb4d4] px-3 text-xs font-bold text-[#173c70] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700" onClick={()=>void read()}>Refresh verified case</button>
      </>}
    </div>}
  </section>;
}
/*
 * ARTIFACT: client/src/components/hr/HrTenantAgreementCase.jsx
 * VERSION: v1.4.0-P0-EXACT-MY-WORK-HANDOFF
 * AUTHORITY BOUNDARY: Current HR maker preparation only; no agreement execution.
 * TENANT POSTURE: Session and server-verified tenant, offer and candidate only.
 * FAIL-CLOSED POSTURE: No green saved status without independently read receipt.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
