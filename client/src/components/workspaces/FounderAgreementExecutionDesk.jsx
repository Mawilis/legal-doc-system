/**
 * TITLE: WILSY OS Founder Employment Agreement Operating Desk
 * VERSION: v1.1.0-FORENSIC-READBACK-DIAGNOSTICS
 * AUTHORITY: Source-admitted authenticated EOS client projection
 * EPITOME: Source-gated Founder agreement issuance request with persistent EOS readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderAgreementExecutionDesk.jsx
 * COLLABORATION / OWNERSHIP: Headquarters, My Work, People, legal/Finance
 * source authority, and exact FEI/offer/candidate readback.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.1.0-FORENSIC-READBACK-DIAGNOSTICS separates preflight and issuance readback failures with bounded safe EOS status/error codes, preserving fail-closed actions and avoiding protected response disclosure.
 * HISTORICAL CHANGELOG: v1.0.1-SOVEREIGN-HR23-UX adds mandatory sovereign metadata without
 * altering existing source-gated issuance or test behavior.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: No private document bytes or invented signature.
 * TENANT BOUNDARY: Exact authenticated tenant, source and revision.
 * AUTHORITY BOUNDARY: Client never grants employment or employer signature.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
import AgreementExecutionStages from './AgreementExecutionStages.jsx';

const TENANT='WILSYTENANT-4CD2FZ4O';
const BASE='/hr/founder';
const FEI=/^FEI-[A-F0-9]{32}$/;
const FAG=/^FAG-[A-F0-9]{32}$/;
const PRECONDITIONS=[
 'instruction_audit_and_staffing','agreement_dossier','approved_legal_template',
 'independent_finance_review','committed_budget_and_fte',
 'independently_verified_employee_identity',
];
const lateKeys=['employer_signing_authority','candidate_or_employee_protected_document_delivery',
 'employee_cryptographic_acceptance','signed_document_immutable_custody','separate_employment_admission'];

function assertPreflight(data,id,revision){
 const row=data?.case;
 if(data?.schema!=='WILSY-HR23-DOCUMENT-EXECUTION-PREFLIGHT/V1'
   ||data?.tenant_id!==TENANT||row?.instruction_id!==id
   ||row.instruction_revision!==revision
   ||row.document_generation_admitted!==false
   ||row.agreement_executed!==false||row.employee_admitted!==false||row.iam_granted!==false
   ||!PRECONDITIONS.every(k=>['VERIFIED','BLOCKED'].includes(row.checks?.[k]))
   ||!['VERIFIED','BLOCKED'].includes(row.checks?.document_issuance_intent)
   ||!['VERIFIED','BLOCKED'].includes(row.checks?.unsigned_draft_custody)
   ||!lateKeys.every(k=>row.checks?.[k]==='NOT_CONNECTED')
   ||typeof row.next_action!=='string'
   ||(row.dossier_id!==null&&!FAG.test(row.dossier_id))
   ||(row.dossier_revision!==null&&(!Number.isSafeInteger(row.dossier_revision)
      ||row.dossier_revision<1)))throw Error('HR23_PREFLIGHT_SOURCE_MISMATCH');
 return row;
}
function assertIntent(data,id,revision,dossierId,dossierRevision){
 const record=data?.record;
 if(data?.schema!=='WILSY-HR23-DOCUMENT-ISSUANCE-INTENT/V1'
   ||data?.tenant_id!==TENANT||record?.instruction_id!==id
   ||record.instruction_revision!==revision
   ||record.dossier_id!==dossierId||record.dossier_revision!==dossierRevision
   ||!/^FAI-[A-F0-9]{32}$/.test(record.intent_id||'')
   ||!['WAITING_PROTECTED_SOURCE_BINDINGS','ISSUANCE_WORKER_CLAIMED',
      'UNEXECUTED_DRAFT_CUSTODY_VERIFIED'].includes(record.status)
   ||typeof record.pdf_created!=='boolean'
   ||typeof record.document_custody_verified!=='boolean'
   ||record.pdf_created!==record.document_custody_verified
   ||(record.status==='UNEXECUTED_DRAFT_CUSTODY_VERIFIED')
     !==record.document_custody_verified
   ||record.employer_signature_verified!==false
   ||record.employee_signature_verified!==false
   ||record.agreement_executed!==false||record.employee_admitted!==false
   ||record.iam_granted!==false)throw Error('HR23_ISSUANCE_SOURCE_MISMATCH');
 return record;
}
const READBACK_HINT={
  401:'Sign in again with the current authorized Founder session.',
  403:'The active Founder capacity is not authorized for this case.',
  404:'The requested EOS source was not found. Confirm the current instruction and deployed API revision.',
  409:'EOS rejected the source evidence as stale or inconsistent. Review the instruction, dossier and source audit.',
  422:'EOS rejected this instruction or revision. Verify that the workspace and API use the same current contract.',
  503:'A required EOS database or evidence provider is unavailable. Restore that source before retrying.',
};
function readbackError(error,operation){
  const status=error?.response?.status;
  const raw=error?.response?.data?.detail ?? error?.response?.data?.error_code;
  const candidate=typeof raw==='string'?raw:'';
  // Only admit institutional identifier syntax; never echo source content, personal
  // data, request bodies, headers, tokens or arbitrary provider exception text.
  const code=/^[A-Z][A-Z0-9_]{2,95}$/.test(candidate)?candidate:'';
  const contract=error?.message;
  const localCode=typeof contract==='string'&&/^HR23_[A-Z0-9_]{3,95}$/.test(contract)?contract:'';
  const diagnostic=[operation,status?'HTTP '+status:'Network or client validation',
    code||localCode].filter(Boolean).join(' · ');
  const help=READBACK_HINT[status]||(localCode?
    'EOS returned a response that does not match the expected tenant, revision or source contract.':
    'Verify the EOS service and API route, then refresh the authoritative source.');
  return diagnostic+'. '+help+' No contract, signature or employee admission was confirmed.';
}
const MESSAGE={
 PREPARE_SOURCE_BOUND_AGREEMENT_DOSSIER:'Prepare a governed agreement dossier using the approved position and current employment instruction.',
 VERIFY_INDEPENDENT_LEGAL_TEMPLATE:'Independent Legal approval is required before generation.',
 COMPLETE_INDEPENDENT_FINANCE_REVIEW:'Finance Controller must review the agreed compensation.',
 COMMIT_APPROVED_BUDGET_AND_FTE:'Finance must reserve the approved annual cost and one FTE.',
 VERIFY_EXTERNAL_EMPLOYEE_IDENTITY:'Independent identity verification is still required.',
 REQUEST_SOURCE_BOUND_DOCUMENT_ISSUANCE:'Verified prerequisites are ready for a document issuance request.',
 EXECUTE_PROTECTED_DOCUMENT_ISSUANCE_WORKER:'Issuance request recorded. The protected execution worker must generate and verify the PDF.',
 VERIFY_EMPLOYER_SIGNING_MANDATE:'Unsigned draft custody verified. Employer signing authority must be established separately.',
};
const styles=`
.hr23Desk{display:grid;gap:12px;border:1px solid #c9d7ed;border-radius:11px;padding:15px;background:#fff;color:#193752}
.hr23Desk *{box-sizing:border-box}
.hr23Desk__top{display:flex;gap:12px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap}
.hr23Desk__top h3{font-size:16px;margin:0;font-weight:800;color:#193752}
.hr23Desk__intro{margin:3px 0 0;font-size:12px;color:#47617e;line-height:1.5}
.hr23Desk__steps{list-style:none;margin:0;padding:0;display:grid;gap:0}
.hr23Desk__step{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;border-top:1px solid #e0e7f0;padding:10px 0}
.hr23Desk__stepText{display:grid;gap:3px;flex:1;min-width:0}
.hr23Desk__stepText strong{font-size:13px;color:#153650}
.hr23Desk__stepText small{font-size:12px;line-height:1.5;color:#52677f}
.hr23Desk__tag{white-space:nowrap;border-radius:5px;padding:4px 7px;font-weight:750;font-size:11px;border:1px solid #c2cedd;background:#f1f5fa;color:#36516e}
.founderEmployment .hr23Desk__tag[data-state="VERIFIED"]{background:#e2f6ec;color:#085a3d!important;-webkit-text-fill-color:#085a3d!important;border-color:#7cbea1}
.founderEmployment .hr23Desk__tag[data-state="BLOCKED"]{background:#fff1dc;color:#805000!important;-webkit-text-fill-color:#805000!important;border-color:#d7b36c}
.founderEmployment .hr23Desk__tag[data-state="NOT_CONNECTED"]{background:#eef2f7;color:#344b66!important;-webkit-text-fill-color:#344b66!important;border-color:#afbed0}
.founderEmployment .hr23Desk__notice[data-tone="error"]{color:#8a1f27!important;-webkit-text-fill-color:#8a1f27!important}
.founderEmployment .hr23Desk__notice[data-tone="success"]{color:#105c3d!important;-webkit-text-fill-color:#105c3d!important}
.hr23Desk__actions{display:flex;flex-wrap:wrap;align-items:center;gap:9px}
.hr23Desk__button{min-height:44px;padding:9px 12px;background:#fff;color:#2b2869;border:1px solid #7064af;border-radius:7px;cursor:pointer;font-size:13px;font-weight:750}
.hr23Desk__button--primary{background:#eae5fc;border-color:#6952a3;color:#252055}
.hr23Desk__button:disabled{opacity:.6;cursor:not-allowed}
.hr23Desk__button:focus-visible,.hr23Desk summary:focus-visible{outline:3px solid #2563eb;outline-offset:3px}
.hr23Desk__notice{font-size:12px;line-height:1.6;margin:0;padding:10px;border-left:3px solid #7463af;background:#f5f3fd;color:#252b5d}
.hr23Desk__notice[data-tone="error"]{background:#fff0f0;border-color:#b83232;color:#8a1f27}
.hr23Desk__notice[data-tone="success"]{background:#e8f7ef;border-color:#178257;color:#105c3d}
.hr23Desk__audit{font-size:11px;color:#49617c;overflow-wrap:anywhere}
.hr23Desk__acceptance{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;border:1px solid #cbd7e5;border-radius:9px;padding:12px;background:#f6f8fb}
.hr23Desk__acceptance>div{display:grid;gap:4px;min-width:0}
.hr23Desk__acceptance>div>strong{font-size:13px;color:#193752}
.hr23Desk__acceptance .hr23Desk__intro{max-width:680px}
.hr23Desk__acceptance .hr23Desk__button:disabled{background:#edf1f6;color:#52677f;border-color:#c6d0dc;opacity:1;cursor:not-allowed}

@media(max-width:620px){.hr23Desk{padding:12px}.hr23Desk__step{flex-wrap:wrap}.hr23Desk__tag{margin-left:0}}
`;

export default function FounderAgreementExecutionDesk({instruction,scopeKey,onOpenHrSources,positionTitle}){
 const id=instruction?.instruction_id,revision=instruction?.revision;
 const valid=FEI.test(id||'')&&Number.isSafeInteger(revision)&&revision>=1
   &&instruction?.status==='PREPARED_AGREEMENT_REQUIRED';
 const generation=useRef(0);
 const scope=JSON.stringify([scopeKey,id,revision]);
 const active=useRef(scope);
 active.current=scope;
 const [state,setState]=useState({status:'IDLE',gate:null,intent:null,error:''});
 const [notice,setNotice]=useState({tone:'info',text:''});
 const idempotency=useRef(null);
 const [busy,setBusy]=useState(false);
 const refresh=useCallback(async()=>{
   if(!valid)return;
   const sequence=++generation.current,requested=scope;
   setState(s=>({...s,status:'PENDING',error:''}));
   let operation='Agreement preflight';
   try{
     const response=await api.get(BASE+'/agreement-document-preflight/instructions/'
       +encodeURIComponent(id),{headers:{'X-Tenant-ID':TENANT}});
     const gate=assertPreflight(response?.data,id,revision);
     let intent=null;
     if(gate.checks.document_issuance_intent==='VERIFIED'){
       operation='Issuance intent readback';
       const receipt=await api.get(BASE+'/agreement-document-issuance/instructions/'
         +encodeURIComponent(id)+'/intents',{headers:{'X-Tenant-ID':TENANT}});
       intent=assertIntent(receipt?.data,id,revision,gate.dossier_id,gate.dossier_revision);
       if(intent.document_custody_verified!==(gate.checks.unsigned_draft_custody==='VERIFIED'))
         throw Error('HR23_CUSTODY_PROJECTION_MISMATCH');
     }
     if(sequence!==generation.current||requested!==active.current)return;
     setState({status:'READY',gate,intent,error:''});
   }catch(error){
     if(sequence!==generation.current||requested!==active.current)return;
     setState({status:'FAILED',gate:null,intent:null,error:readbackError(error,operation)});
   }
 },[scope,id,revision,valid]);

 useEffect(()=>{
   idempotency.current=null;
   setNotice({tone:'info',text:''});
   if(valid)void refresh();
   return()=>{generation.current+=1;};
 },[refresh,valid]);

 const gate=state.gate,checks=gate?.checks||{};
 const ready=state.status==='READY'
   &&PRECONDITIONS.every(key=>checks[key]==='VERIFIED')
   &&checks.document_issuance_intent==='BLOCKED'
   &&checks.unsigned_draft_custody==='BLOCKED'
   &&Number.isSafeInteger(gate.dossier_revision)&&gate.dossier_revision>=2
   &&FAG.test(gate.dossier_id||'');
 const request=async()=>{
   if(!ready||busy)return;
   const requested=scope,sequence=generation.current;
   const key=idempotency.current||(idempotency.current='hr23-ui-'+crypto.randomUUID());
   setBusy(true);
   setNotice({tone:'info',text:'Submitting the source-bound issuance request to EOS…'});
   try{
     const result=await api.post(BASE+'/agreement-document-issuance/instructions/'
       +encodeURIComponent(id)+'/intents',{
         expected_instruction_revision:revision,
         expected_dossier_revision:gate.dossier_revision,
       },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':key}});
     assertIntent(result?.data,id,revision,gate.dossier_id,gate.dossier_revision);
     const read=await api.get(BASE+'/agreement-document-issuance/instructions/'
       +encodeURIComponent(id)+'/intents',{headers:{'X-Tenant-ID':TENANT}});
     const confirmed=assertIntent(read?.data,id,revision,gate.dossier_id,gate.dossier_revision);
     if(requested!==active.current||sequence!==generation.current)return;
     setNotice({tone:'success',text:'Issuance request saved and independently read back. This is not a generated or signed agreement.'});
     await refresh();
     if(confirmed.document_custody_verified)idempotency.current=null;
   }catch(error){
     if(requested!==active.current||sequence!==generation.current)return;
     setNotice({tone:'error',text:error?.response?.status===403
       ?'Founder issuance authority denied. No document action was confirmed.'
       :'Issuance was not confirmed. Refresh EOS status before retrying; the same request key will be reused to prevent duplicates.'});
   }finally{if(requested===active.current)setBusy(false);}
 };
 if(!valid)return null;
 return <section className="hr23Desk" aria-label="Employment agreement execution desk">
   <style>{styles}</style>
   <div className="hr23Desk__top">
     <div><h3>Employment agreement · Execution desk</h3>
       <p className="hr23Desk__intro">{positionTitle||"Approved position"} · Instruction revision {revision} · EOS-controlled stages</p>
     </div>
     <button type="button" className="hr23Desk__button" onClick={()=>void refresh()}
       disabled={state.status==='PENDING'||busy}>Refresh live status</button>
   </div>
   {state.status==='PENDING'&&<p role="status" className="hr23Desk__notice">Reading current EOS sources…</p>}
   {state.status==='FAILED'&&<p role="alert" className="hr23Desk__notice" data-tone="error">{state.error}</p>}
   {state.status==='READY'&&<>
            <AgreementExecutionStages checks={checks}/>
     <p className="hr23Desk__notice" role="status" aria-live="polite">
       {MESSAGE[gate.next_action]||'A separate authorized EOS source must complete the next stage.'}
     </p>
     <div className="hr23Desk__actions">
       {ready&&<button type="button" className="hr23Desk__button hr23Desk__button--primary"
         disabled={busy} onClick={()=>void request()}>
         {busy?'Requesting issuance…':'Request agreement draft issuance'}
       </button>}
       {checks.document_issuance_intent==='VERIFIED'&&
         <span className="hr23Desk__audit">Issuance intent recorded · {state.intent?.status.replaceAll('_',' ').toLowerCase()}</span>}
       {!ready&&checks.document_issuance_intent==='BLOCKED'
         &&typeof onOpenHrSources==='function'&&<button type="button" className="hr23Desk__button"
           onClick={onOpenHrSources}>Open authorized People sources</button>}
     </div>
     <section className="hr23Desk__acceptance" aria-label="Employee agreement review and acceptance">
       <div>
         <strong>Employee review &amp; acceptance</strong>
         <p className="hr23Desk__intro">Employee review requires a verified employer-signed agreement and protected delivery to the independently verified employee. The existing candidate accept/decline service is currently fail-closed (503), so employee review and acceptance cannot yet be completed here.</p>
       </div>
       <button type="button" className="hr23Desk__button" disabled aria-disabled="true"
         title="Available after verified employer signature and protected delivery">
         Employee acceptance not yet available
       </button>
     </section>
     <p className="hr23Desk__audit">The document viewer opens only after a protected read route is independently authorized. No downloadable PDF, employer signature, employee acceptance or admission is inferred from this desk.</p>
   </>}
   {notice.text&&<p className="hr23Desk__notice" data-tone={notice.tone==='error'?'error':notice.tone==='success'?'success':'info'}
     role={notice.tone==='error'?'alert':'status'} aria-live="polite">{notice.text}</p>}
 </section>;
}
/*
 * ARTIFACT: client/src/components/workspaces/FounderAgreementExecutionDesk.jsx
 * VERSION: v1.1.0-FORENSIC-READBACK-DIAGNOSTICS
 * AUTHORITY BOUNDARY: Presentation/test only; no issuer or signer authority.
 * TENANT POSTURE: Exact existing institution/client source.
 * FAIL-CLOSED POSTURE: No completed agreement without audited source.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
