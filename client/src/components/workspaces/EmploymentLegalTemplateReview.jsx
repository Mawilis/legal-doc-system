/**
 * TITLE: WILSY OS HR23 Employment Legal Template Independent Review
 * VERSION: v1.0.0-HR23-LEGAL-TEMPLATE-REVIEW-ACTION
 * AUTHORITY: Current independently admitted EOS Legal instruction-write IAM.
 * EPITOME: Show exact immutable template text, require an independent counsel
 * decision and reconcile the source work item without pretending to sign.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/EmploymentLegalTemplateReview.jsx
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace, HR23 legal-template router.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-HR23-LEGAL-TEMPLATE-REVIEW-ACTION adds source-verified
 * counsel review, accessible decision form, maker-checker backend command,
 * persisted EOS revision readback and task completion reconciliation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Generic legal template only; no candidate PII.
 * TENANT BOUNDARY: Exact current tenant/principal and work revision.
 * AUTHORITY BOUNDARY: Legal template approval, not employer contract signature.
 * FINANCIAL AUTHORITY BOUNDARY: No salary, allocation, payment or settlement.
 */
import React, {useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

const KEY=/^LEGAL_TEMPLATE:(ELT-[A-F0-9]{32}):REVIEW$/;
const HEX=/^[a-f0-9]{128}$/;
const SAFE=/^[A-Z][A-Z0-9_]{2,100}$/;

export default function EmploymentLegalTemplateReview({
  task,tenantId,principalId,scopeKey,onVerified,
}){
  const match=typeof task?.work_item_id==='string'?KEY.exec(task.work_item_id):null;
  const valid=Boolean(match&&task.kind==='HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW'
    &&task.source==='HR'&&task.owner_principal_id===principalId
    &&Number.isSafeInteger(task.revision)&&task.revision>=1
    &&typeof tenantId==='string'&&tenantId.length>0);
  const scope=String(scopeKey||'')+':'+String(task?.source_key||'')
    +':'+String(task?.revision||'');
  const current=useRef('');
  const [review,setReview]=useState({phase:'IDLE',record:null,message:''});
  const [reason,setReason]=useState('');
  const [choice,setChoice]=useState(null);
  useEffect(()=>{
    current.current=scope;
    setReview({phase:'IDLE',record:null,message:''});
    setReason('');setChoice(null);
  },[scope]);
  if(!valid)return <p role="alert" className="rounded-md border border-red-300 bg-red-50 p-3 text-sm text-red-900">
    The independently authorized Legal review task is not verified. No approval can be issued.
  </p>;

  const templateId=match[1],base='/hr/employment-legal-templates/drafts/'
    +encodeURIComponent(templateId);
  const inspect=async()=>{
    const expected=scope;
    setReview({phase:'CHECKING',record:null,message:''});
    try{
      const response=await api.get(base,{
        headers:{'X-Tenant-ID':tenantId},forceNetworkRetry:true,
      });
      if(current.current!==expected)return;
      const data=response?.data,row=data?.record;
      if(data?.schema!=='WILSY-HR23-LEGAL-TEMPLATE-REVIEW/V1'
        ||data.tenant_id!==tenantId||row?.template_id!==templateId
        ||row.revision!==task.revision||row.status!=='DRAFT'
        ||row.template_key!=='SA_BCEA_SENIOR_ARCHITECT'
        ||!HEX.test(row.content_sha3_512||'')
        ||typeof row.body_markdown!=='string'||row.body_markdown.length<600
        ||!Array.isArray(row.token_schema)||row.token_schema.length<15
        ||row.employee_admitted!==false||row.employment_agreement_executed!==false){
        throw Error('HR23_LEGAL_REVIEW_SOURCE_INVALID');
      }
      setReview({phase:'VERIFIED',record:row,message:''});
    }catch(error){
      if(current.current!==expected)return;
      const detail=error?.response?.data?.detail;
      setReview({phase:'FAILED',record:null,message:
        (typeof detail==='string'&&SAFE.test(detail)
          ?detail:'Legal template source unavailable')+
          '. No Legal decision has been recorded.'});
    }
  };
  const decide=async(event)=>{
    event.preventDefault();
    if(review.phase!=='VERIFIED'||!review.record||reason.trim().length<30
      ||typeof choice!=='boolean')return;
    const expected=scope, source=review.record;
    setReview(old=>({...old,phase:'SUBMITTING',message:''}));
    try{
      const result=await api.post(base+'/decision',{
        expected_revision:source.revision,
        expected_content_sha3_512:source.content_sha3_512,
        approved:choice,reason:reason.trim(),
      },{headers:{'X-Tenant-ID':tenantId}});
      if(current.current!==expected)return;
      const data=result?.data,record=data?.record;
      if(data?.schema!=='WILSY-HR23-LEGAL-TEMPLATE/V1'
        ||data.tenant_id!==tenantId||record?.template_id!==templateId
        ||record.revision!==source.revision+1
        ||record.content_sha3_512!==source.content_sha3_512
        ||record.status!==(choice?'APPROVED':'REJECTED')
        ||record.employee_admitted!==false
        ||record.employment_agreement_executed!==false){
        throw Error('HR23_LEGAL_DECISION_READBACK_INVALID');
      }
      const done=typeof onVerified==='function'&&await onVerified();
      setReview({phase:done?'DONE':'UNRECONCILED',record:null,
        message:done
          ?(choice
            ?'Independent Legal template approval verified in EOS. Contract generation and signatures remain separate.'
            :'Legal rejection verified in EOS. The agreement remains blocked pending a valid approved template.')
          :'EOS returned the Legal decision, but My Work could not reconcile the task. Refresh and verify source before continuing.'});
    }catch(error){
      if(current.current!==expected)return;
      const detail=error?.response?.data?.detail;
      setReview({phase:'FAILED',record:null,message:
        (typeof detail==='string'&&SAFE.test(detail)
          ?detail:'Legal approval readback could not be verified')+
          '. No completed review is claimed.'});
    }
  };
  return <section aria-label="Employment Legal template review"
    className="rounded-lg border border-indigo-300 bg-indigo-50 p-4 text-slate-950">
    <h3 className="text-base font-bold">Independent employment template review</h3>
    <p className="mt-1 text-sm leading-6 text-slate-800">
      Review the actual source text and all statutory merge tokens before approving or rejecting.
      Approval records Legal template authority only—not an employer signature or employee admission.
    </p>
    <p className="mt-2 text-xs text-slate-700">Template {templateId} · Revision {task.revision}</p>
    {review.phase!=='DONE'&&review.phase!=='UNRECONCILED'&&
      <button type="button" disabled={review.phase==='CHECKING'||review.phase==='SUBMITTING'}
        onClick={()=>void inspect()}
        className="mt-3 min-h-11 rounded-md bg-indigo-900 px-4 py-2 text-sm font-semibold text-white disabled:bg-slate-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-700">
        {review.phase==='CHECKING'?'Reading EOS Legal source…':'Open source template for review'}
      </button>}
    {review.phase==='VERIFIED'&&<form className="mt-4 grid gap-3" onSubmit={decide}>
      <p role="status" className="text-sm font-semibold text-green-800">
        Exact Legal template and revision verified. Read all clauses before making a decision.
      </p>
      <div className="max-h-80 overflow-y-auto rounded-md border border-slate-400 bg-white p-3 text-sm text-slate-900"
        role="region" tabIndex={0} aria-label="Employment template clauses and statutory tokens">
        <pre className="whitespace-pre-wrap break-words font-sans leading-6">{review.record.body_markdown}</pre>
      </div>
      <p className="text-xs text-slate-700">
        Content SHA3-512: <code className="break-all">{review.record.content_sha3_512}</code>
      </p>
      <fieldset className="grid gap-2">
        <legend className="text-sm font-semibold">Independent Legal decision</legend>
        <label className="flex items-center gap-2 text-sm">
          <input type="radio" name="legal-template-decision" checked={choice===true}
            onChange={()=>setChoice(true)} className="size-4 accent-indigo-900"/>
          Approve this exact Legal template version
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input type="radio" name="legal-template-decision" checked={choice===false}
            onChange={()=>setChoice(false)} className="size-4 accent-indigo-900"/>
          Reject and require a corrected Legal template
        </label>
      </fieldset>
      <label className="grid gap-1 text-sm font-semibold">
        Independent review reason
        <textarea required minLength={30} maxLength={2000} rows={3}
          value={reason} onChange={e=>setReason(e.target.value)}
          className="rounded-md border border-slate-500 bg-white p-3 text-slate-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-indigo-800"
          placeholder="Explain the statutory and contractual basis for your decision"/>
      </label>
      <button type="submit" disabled={typeof choice!=='boolean'||reason.trim().length<30}
        className="min-h-11 rounded-md bg-indigo-900 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400">
        Record independent Legal decision
      </button>
    </form>}
    {review.message&&<p role={review.phase==='DONE'?'status':'alert'}
      className={'mt-3 text-sm font-semibold '+(review.phase==='DONE'?'text-green-800':'text-red-900')}>
      {review.message}
    </p>}
  </section>;
}

// ARTIFACT: client/src/components/workspaces/EmploymentLegalTemplateReview.jsx
// VERSION: v1.0.0-HR23-LEGAL-TEMPLATE-REVIEW-ACTION
// AUTHORITY BOUNDARY: Legal review not signed document or employee admission.
// TENANT POSTURE: Exact template, legal principal and current task revision.
// FAIL-CLOSED POSTURE: No unverified Legal decision can clear My Work.
// FINANCIAL EXECUTION AUTHORITY: No budget, payroll or settlement.
 // END OF WILSY OS SOVEREIGN ARTIFACT
