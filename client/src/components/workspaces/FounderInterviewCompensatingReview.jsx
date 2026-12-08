/**
 * TITLE: WILSY OS Founder Interview Compensating Review
 * VERSION: v1.2.4-EXPLICIT-DECISION-FORM-READINESS
 * AUTHORITY: EOS interview-plan decision IAM + canonical Founder designation.
 * EPITOME: Source-verified exceptional maker-review, never an HR Director role switch.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderInterviewCompensatingReview.jsx
 * COLLABORATION / OWNERSHIP: Owner People governance and HR19 registry.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.2.4-EXPLICIT-DECISION-FORM-READINESS displays live reason length, shortfall and explicit disabled-action explanations without relaxing EOS reason/authority gates.
 * HISTORICAL CHANGELOG: v1.2.3-APPROVAL-ONLY-HR-BOOKING-HANDOFF blocks the interview booking handoff after a verified REJECTED decision; only APPROVED EOS source status admits the next scheduling action.
 * HISTORICAL CHANGELOG: v1.2.2-VERIFIED-FOUNDER-TO-INTERVIEW-HANDOFF provides the next secure HR interview step only after a verified EOS Founder decision; no automatic capacity transfer, booking or employee progression.
 * HISTORICAL CHANGELOG: v1.2.1-FOUNDER-DECISION-ACTION-COPY presents the actionable Founder review instead of misleading unrelated IAM instructions, retaining verified four-criterion evidence and consent.
 * HISTORICAL CHANGELOG: v1.2.0-SOURCE-VERIFIED-FOUR-CRITERION-REVIEW requires EOS readback of exact submitted rubric and all four questions and scoring anchors before Founder approval is enabled; no fabricated review or candidate progression.
 * HISTORICAL CHANGELOG: v1.1.3-FOUNDER-ACCESSIBLE-FORM-CONTRAST removes gold/cream from Founder decision status and form, enforces dark legible labels in inherited night chrome, normal-case typography and visible control focus; global light-surface contract applies to full desk.
 * HISTORICAL CHANGELOG: v1.1.2-FOUNDER-DECISION-READABLE-HEADING makes the Founder interview decision heading readable against the light Headquarters canvas while preserving precise 404/contract error messages.
 * HISTORICAL CHANGELOG: v1.1.1-FOUNDER-ROUTE-READBACK-DIAGNOSTICS distinguishes pre-decision queue IAM 403 from verified Founder designation failure and preserves fail-closed denial.\n * CHANGELOG: v1.2.4-EXPLICIT-DECISION-FORM-READINESS distinguishes stale EOS mount 404, response contract mismatch and uncertain post-write readback without another permission workaround.
 * HISTORICAL CHANGELOG: v1.1.0-FOUNDER-EXECUTIVE-SOURCE-ROUTES uses Founder-specific EOS queue and exact-case readback under current executive-governance IAM, without HR Director cross-role dependency.
 * HISTORICAL CHANGELOG: v1.0.2-FOUNDER-DECISION-SCOPE-FENCING fences asynchronous decision receipts to the current authenticated scope and never asserts failure to write when readback is unavailable.
 * HISTORICAL CHANGELOG: v1.0.1-FOUNDER-INTERVIEW-PREFLIGHT-READBACK verifies maker identity, read permission and submitted source revision before any exceptional write, and excludes ordinary independent decisions from Founder override.
 * HISTORICAL CHANGELOG: v1.0.0-FOUNDER-INTERVIEW-REVIEW-DESK provides a guarded, reasoned,
 * idempotent, revision-checked Owner-only review of submitted interview standards
 * with exact EOS readback and no invented decision on failed source verification.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: No candidate identity, tokens or interview responses.
 * TENANT BOUNDARY: Only canonical Wilsy tenant; source rechecks all scope.
 * AUTHORITY BOUNDARY: Founder designation alone never grants interviewer IAM.
 * FINANCIAL AUTHORITY BOUNDARY: No offer, compensation or employee admission.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';

const TENANT='WILSYTENANT-4CD2FZ4O';
const BASIS='WILSY_CANONICAL_FOUNDER_INTERVIEW_COMPENSATING_REVIEW_V1';
const ID=/^IAP-[A-F0-9]{32}$/;
const REQ=/^REQ-[A-Z0-9-]{8,90}$/;
const button={minHeight:40,padding:'8px 13px',border:'1px solid #9db3cb',borderRadius:8,background:'#fff',color:'#173c70',fontSize:13,fontWeight:700,cursor:'pointer'};
const messageFor=error=>{
  const status=error?.response?.status;
  if(status===403){
    const code=error?.response?.data?.detail;
    if(code==='HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED')return 'The canonical Founder designation was not verified. Review the active designation source; the decision remains blocked.';
    if(code==='INTERVIEW_PLAN_FOUNDER_DECISION_NOT_AUTHORIZED')return 'The authenticated capacity is not the canonical WILSY Owner. Return through the verified Owner sign-in.';
    return 'Founder executive review source denied (HTTP 403). Verify current canonical Owner headcount-decision IAM and active Founder designation; the review is not an HR Director task.';
  }
  if(status===404)return 'Founder interview endpoint not mounted in the running EOS API (HTTP 404). Restart the Python EOS service on the synchronized revision; refreshing Vite alone cannot register backend routes.';
  if(status===409)return 'The plan or role changed, or the exceptional decision is not applicable. Refresh the authoritative plan.';
  if(status===422)return 'EOS rejected the decision contract. Confirm the reason, revision and acknowledgment.';
  if(status===503)return 'The EOS decision or custody source is unavailable (HTTP 503). No approval or rejection is confirmed by this screen.';
  if(error?.message==='SOURCE_CONTRACT_UNVERIFIED')return 'Founder decision queue response failed its source contract. Check the running EOS revision, returned status/fields and current tenant; no pending plans are assumed empty.';
  if(error?.message==='FOUNDER_ASSESSMENT_REVIEW_NOT_VERIFIED')return 'The submitted assessment questions and scoring anchors could not be verified; approval is disabled.';
  if(error?.message==='FOUNDER_PREFLIGHT_NOT_VERIFIED')return 'The exact submitted plan could not be verified for this Founder principal; no decision was sent.';
  if(error?.message==='FOUNDER_READBACK_NOT_VERIFIED')return 'EOS returned a decision but its final source readback did not match. Inspect the source before retrying; the write outcome is uncertain.';
  if(error?.message==='FOUNDER_RECEIPT_CONTRACT_UNVERIFIED')return 'EOS returned an unexpected decision receipt. Inspect exact readback before retrying; the write outcome is uncertain.';
  return status ? 'Founder source request failed (HTTP '+status+'). Inspect the EOS response and running route; no approval or rejection is confirmed.' : 'Founder source request did not complete. Check Python EOS availability, client authorization and API proxy; no approval or rejection is confirmed.';
};
export default function FounderInterviewCompensatingReview({tenantId,principalId,operatingCapacity,sessionScope,onEnterHrCapacity}) {
  const admitted=tenantId===TENANT&&operatingCapacity==='tenant_owner'&&Boolean(principalId&&sessionScope);
  const scope=JSON.stringify([tenantId,principalId,operatingCapacity,sessionScope]);
  const [state,setState]=useState({status:'PENDING',items:[],message:''});
  const [selected,setSelected]=useState(null);
  const [reviewEvidence,setReviewEvidence]=useState({status:'IDLE',plan:null,message:''});
  const [reason,setReason]=useState('');
  const [ack,setAck]=useState(false);
  const [decision,setDecision]=useState('APPROVE');
  const [receipt,setReceipt]=useState(null);
  const pending=useRef(false);
  const fence=useRef(0);
  const currentScope=useRef(scope);
  currentScope.current=scope;
  const mutationKey=useRef(null);
  const load=async()=>{
    if(!admitted)return;
    const generation=++fence.current;
    setState({status:'PENDING',items:[],message:''});
    try {
      const result=await api.get('/hr/hiring/founder-interview-plans/pending-decisions',{
        headers:{'X-Tenant-ID':TENANT},params:{limit:12},
      });
      const data=result?.data;
      if(data?.scope!=='CURRENT_APPROVED_REQUISITIONS'||data?.limit!==12
        || !Array.isArray(data.items)||typeof data.has_more!=='boolean'
        || data.items.some(item=>!ID.test(item.plan_id)||!REQ.test(item.requisition_id)
          ||item.status!=='SUBMITTED'||!Number.isInteger(item.revision)
          || typeof item.position_title!=='string'||typeof item.can_request_decision!=='boolean')){
        throw new Error('SOURCE_CONTRACT_UNVERIFIED');
      }
      if(generation===fence.current)setState({status:'VERIFIED',items:data.items,message:''});
    }catch(error){
      if(generation===fence.current)setState({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',items:[],message:'Submitted interview decision queue: '+messageFor(error)});
    }
  };
  useEffect(()=>{
    ++fence.current;
    setSelected(null);setReviewEvidence({status:'IDLE',plan:null,message:''});setReason('');setAck(false);setReceipt(null);mutationKey.current=null;
    if(admitted)void load();
    else setState({status:'DENIED',items:[],message:'Founder Owner session required.'});
    return ()=>{++fence.current;};
    // scope change requires new verified read and no retained form state
  },[scope]);
  const choose=async plan=>{
    const generation=++fence.current;
    const capturedScope=scope;
    setSelected(plan);setReviewEvidence({status:'PENDING',plan:null,message:''});
    setReason('');setAck(false);setDecision('APPROVE');
    mutationKey.current=null;setReceipt(null);
    try {
      const path='/hr/hiring/founder-requisitions/'+encodeURIComponent(plan.requisition_id)+
        '/interview-plans/'+encodeURIComponent(plan.plan_id);
      const response=await api.get(path,{headers:{'X-Tenant-ID':TENANT}});
      const source=response?.data;
      const criteria=source?.criteria;
      if(source?.plan_id!==plan.plan_id||source?.requisition_id!==plan.requisition_id
        ||source?.revision!==plan.revision||source?.status!=='SUBMITTED'
        ||source?.created_by_principal_id!==principalId
        ||typeof source?.rubric_fingerprint!=='string'
        ||!Array.isArray(criteria)||criteria.length!==4
        ||criteria.some(row=>typeof row.code!=='string'||typeof row.question!=='string'
          ||typeof row.weight_basis_points!=='number'
          ||!row.anchors||['1','3','5'].some(k=>typeof row.anchors[k]!=='string')))
        throw new Error('FOUNDER_ASSESSMENT_REVIEW_NOT_VERIFIED');
      if(generation===fence.current&&capturedScope===currentScope.current)
        setReviewEvidence({status:'VERIFIED',plan:source,message:''});
    }catch(error){
      if(generation===fence.current&&capturedScope===currentScope.current)
        setReviewEvidence({status:'FAILED',plan:null,message:messageFor(error)});
    }
  };
  const record=async()=>{
    if(!admitted||pending.current||!selected||reviewEvidence.status!=='VERIFIED'||!ack||reason.trim().length<20||reason.trim().length>120)return;
    if(!state.items.some(row=>row.plan_id===selected.plan_id&&row.revision===selected.revision&&!row.can_request_decision))return;
    const capturedScope=scope;
    pending.current=true;
    const key=mutationKey.current||crypto.randomUUID();
    mutationKey.current=key;
    setReceipt({status:'PENDING',message:'Recording governed Founder review…'});
    try{
      const endpoint='/hr/hiring/requisitions/'+encodeURIComponent(selected.requisition_id)+
        '/interview-plans/'+encodeURIComponent(selected.plan_id);
      // Require read permission and exact maker/revision source evidence BEFORE
      // writing. A post-success readback failure must never be mistaken for an
      // authenticated completed workflow.
      const founderRead='/hr/hiring/founder-requisitions/'+encodeURIComponent(selected.requisition_id)+
        '/interview-plans/'+encodeURIComponent(selected.plan_id);
      const before=await api.get(founderRead,{headers:{'X-Tenant-ID':TENANT}});
      const current=before?.data;
      if(current?.plan_id!==selected.plan_id||current?.requisition_id!==selected.requisition_id
        ||current?.revision!==selected.revision||current?.status!=='SUBMITTED'
        ||current?.created_by_principal_id!==principalId
        ||current?.rubric_fingerprint!==reviewEvidence.plan?.rubric_fingerprint)
        throw new Error('FOUNDER_PREFLIGHT_NOT_VERIFIED');
      const response=await api.post(endpoint+'/founder-decision',{
        expected_revision:selected.revision,action:decision,
        reason_code:reason.trim(),founder_override_acknowledged:true,
      },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':key}});
      const result=response?.data;
      if(result?.plan_id!==selected.plan_id||result?.requisition_id!==selected.requisition_id
        ||result?.decision_basis!==BASIS||result?.revision!==selected.revision+1
        ||result?.status!==(decision==='APPROVE'?'APPROVED':'REJECTED'))
        throw new Error('FOUNDER_RECEIPT_CONTRACT_UNVERIFIED');
      const verification=await api.get(founderRead,{headers:{'X-Tenant-ID':TENANT}});
      const source=verification?.data;
      if(capturedScope!==currentScope.current)return;
      if(source?.plan_id!==result.plan_id||source?.revision!==result.revision
        ||source?.status!==result.status||source?.rubric_fingerprint!==result.rubric_fingerprint
        ||source?.decision_basis!==BASIS)
        throw new Error('FOUNDER_READBACK_NOT_VERIFIED');
      setReceipt({status:'VERIFIED',outcome:source.status,message:'EOS verified '+source.status.toLowerCase()+
        ' Founder compensating review, revision '+source.revision+'. This does not conduct an interview or select a candidate.'});
      mutationKey.current=null;
      setSelected(null);setReviewEvidence({status:'IDLE',plan:null,message:''});setReason('');setAck(false);
      await load();
    }catch(error){
      if(capturedScope===currentScope.current)setReceipt({status:'FAILED',message:messageFor(error)});
    }finally{pending.current=false;}
  };
  if(!admitted)return null;
  const candidate=selected&&state.items.find(p=>p.plan_id===selected.plan_id&&p.revision===selected.revision);
  const reasonLength=reason.trim().length;
  const reasonShortfall=Math.max(0,20-reasonLength);
  const reasonValid=reasonLength>=20&&reasonLength<=120;
  const decisionReady=reviewEvidence.status==='VERIFIED'&&ack&&reasonValid&&!pending.current;
  return <><style>{`
    .wilsyFounderInterviewDecisionDesk :is(label,legend) {
      color:#193854 !important;
      -webkit-text-fill-color:#193854 !important;
      text-transform:none !important;
      letter-spacing:normal !important;
      font-size:13px !important;
      font-weight:700 !important;
      opacity:1 !important;
      line-height:1.5 !important;
    }
    .wilsyFounderInterviewDecisionDesk :is(label,legend) :is(span,small,strong) {
      color:inherit !important;
      -webkit-text-fill-color:currentColor !important;
    }
    .wilsyFounderInterviewDecisionDesk :is(select,textarea,option) {
      background:#fff !important;
      color:#193854 !important;
      -webkit-text-fill-color:#193854 !important;
      font-size:14px !important;
      letter-spacing:normal !important;
      text-transform:none !important;
    }
    .wilsyFounderInterviewDecisionDesk input[type="checkbox"] {
      accent-color:#173c70 !important;
      width:18px;
      height:18px;
    }
    .wilsyFounderInterviewDecisionDesk h3 {
      color:#183451 !important;
      -webkit-text-fill-color:#183451 !important;
      text-shadow:none !important;
      font-size:16px !important;
      text-transform:none !important;
      letter-spacing:normal !important;
    }
  `}</style><section aria-label="Founder interview review" className="wilsyFounderInterviewDecisionDesk" data-wilsy-surface="light" style={{background:'#fff',border:'1px solid #c9d8e9',borderLeft:'4px solid #173c70',borderRadius:10,padding:14,display:'grid',gap:10,color:'#183451'}}>
    <div style={{display:'flex',justifyContent:'space-between',gap:12,alignItems:'center',flexWrap:'wrap'}}>
      <div>
        <h3 style={{fontSize:16,fontWeight:800,color:'#183451',WebkitTextFillColor:'#183451',margin:0}}>Founder interview-standard decisions</h3>
        <p style={{fontSize:12,color:'#405975',margin:'4px 0 0'}}>Canonical Founder compensating review · no HR Director capacity switch</p>
      </div>
      <button type="button" style={button} disabled={pending.current} onClick={()=>void load()}>Refresh source</button>
    </div>
    {state.status!=='VERIFIED'&&<p role={state.status==='DENIED'?'alert':'status'} style={{fontSize:13,color:state.status==='DENIED'?'#991b1b':'#445c74'}}>
      {state.status==='PENDING'?'Verifying authorized interview decisions…':state.message}
    </p>}
    {state.status==='VERIFIED'&&state.items.length===0&&
      <p role="status" style={{fontSize:13,color:'#425b73'}}>No submitted plans on this authorized page. Other pages and sources are not represented as empty.</p>}
    {state.status==='VERIFIED'&&state.items.map(plan=>
      <div key={plan.plan_id} style={{border:'1px solid #d4dfeb',borderRadius:8,padding:11,display:'flex',flexWrap:'wrap',alignItems:'center',justifyContent:'space-between',gap:10,background:'#f4f7fc'}}>
        <div style={{display:'grid',gap:3}}>
          <strong style={{fontSize:13,color:'#183451'}}>{plan.position_title}</strong>
          <span style={{fontSize:12,color:'#244869'}}>SUBMITTED · Revision {plan.revision} · {plan.can_request_decision?'Ordinary independent review available':'Founder compensating decision available · Review the assessment before recording your choice'}</span>
        </div>
        {!plan.can_request_decision?<button style={button} type="button" onClick={()=>choose(plan)}>Review as Founder</button>
          :<span style={{fontSize:12,color:'#405975'}}>Use ordinary independent reviewer process</span>}
      </div>)}
    {candidate&&<form onSubmit={event=>{event.preventDefault();void record();}} style={{display:'grid',gap:10,border:'1px solid #c7d7ec',padding:12,borderRadius:8,background:'#f4f7fc'}}>
      <strong style={{fontSize:14,color:'#183451'}}>Compensating decision · {candidate.position_title}</strong>
      <p style={{fontSize:12,color:'#445a70'}}>This decision concerns the four role-specific questions and scoring anchors only. It does not conduct an interview, select a candidate, issue an offer or admit an employee.</p>
      {reviewEvidence.status==='PENDING'&&<p role="status">Loading the original assessment evidence from EOS…</p>}
      {reviewEvidence.status==='FAILED'&&<p role="alert" style={{color:'#991b1b'}}>{reviewEvidence.message}</p>}
      {reviewEvidence.status==='VERIFIED'&&<div aria-label="Verified assessment criteria" style={{display:'grid',gap:9}}>
        <strong style={{fontSize:13,color:'#193854'}}>Review all four competencies before deciding</strong>
        {reviewEvidence.plan.criteria.map((criterion,index)=><div key={criterion.code} style={{border:'1px solid #d5e1ef',borderRadius:8,background:'#fff',padding:11,display:'grid',gap:5}}>
          <strong style={{color:'#193854',fontSize:13}}>{index+1}. {criterion.code.replaceAll('_',' ')} · {criterion.weight_basis_points/100}%</strong>
          <p style={{fontSize:13,color:'#193854',margin:0}}>{criterion.question}</p>
          <details><summary style={{cursor:'pointer',color:'#173c70',fontWeight:700,fontSize:12}}>Read scoring anchors 1, 3 and 5</summary>
            <div style={{display:'grid',gap:4,paddingTop:7,fontSize:12,color:'#405975'}}>{['1','3','5'].map(k=><p key={k}><strong>Score {k}:</strong> {criterion.anchors[k]}</p>)}</div>
          </details>
        </div>)}
      </div>}
      <label style={{fontSize:13,fontWeight:700,color:'#183451'}}>Decision
        <select value={decision} onChange={event=>{setDecision(event.target.value);mutationKey.current=null;}} style={{display:'block',width:'100%',minHeight:42,marginTop:5,color:'#183451',background:'#fff',border:'1px solid #9bb2ca',borderRadius:7,padding:8}}>
          <option value="APPROVE">Approve interview standard</option><option value="REJECT">Reject interview standard</option>
        </select>
      </label>
      <label style={{fontSize:13,fontWeight:700,color:'#183451'}}>Exceptional governance reason (20–120 characters)
        <textarea value={reason} minLength={20} maxLength={120} required rows={3} aria-describedby="wilsy-founder-interview-reason-help" onChange={event=>{setReason(event.target.value);mutationKey.current=null;}}
          style={{display:'block',width:'100%',marginTop:5,color:'#183451',background:'#fff',border:'1px solid #9bb2ca',borderRadius:7,padding:9,fontSize:13}}/>
        <span id="wilsy-founder-interview-reason-help" role="status" aria-live="polite" style={{display:'block',fontSize:12,marginTop:6,color:reasonShortfall>0?'#991b1b':'#166534',fontWeight:650}}>
          {reasonLength}/120 characters · {reasonShortfall>0
            ? 'Add '+reasonShortfall+' more characters explaining the decision; “Approved” alone is not a governance reason.'
            : 'Reason length meets the EOS requirement. Record only a truthful justification.'}
        </span>
      </label>
      <label style={{display:'flex',alignItems:'flex-start',gap:9,color:'#183451',fontSize:12,lineHeight:1.5}}>
        <input type="checkbox" checked={ack} onChange={event=>setAck(event.target.checked)} style={{width:18,height:18,flexShrink:0}}/>
        I acknowledge this is an exceptional canonical Founder compensating review, not independent maker-checker approval. EOS must verify my active Founder executive IAM, durable designation and exact source revision.
      </label>
      <div style={{display:'flex',gap:9,flexWrap:'wrap'}}>
        <button style={{...button,background:'#173c70',color:'#fff'}} type="submit"
          disabled={!decisionReady}>Record exceptional decision</button>
        <button style={button} type="button" onClick={()=>{++fence.current;setSelected(null);setReviewEvidence({status:'IDLE',plan:null,message:''});}}>Cancel</button>
      </div>
      {!decisionReady&&<p role="status" style={{margin:0,fontSize:12,color:'#8b2432',fontWeight:650}}>
        {reviewEvidence.status!=='VERIFIED'
          ? 'Decision unavailable until the four interview criteria are verified from EOS.'
          : reasonShortfall>0
            ? 'Decision disabled: enter a specific governance reason of at least 20 characters ('+reasonShortfall+' more required).'
            : !ack
              ? 'Decision disabled: acknowledge the exceptional Founder review.'
              : 'Decision in progress; awaiting source confirmation.'}
      </p>}
    </form>}
    {receipt&&<p role={receipt.status==='FAILED'?'alert':'status'} style={{fontSize:13,color:receipt.status==='VERIFIED'?'#126346':receipt.status==='FAILED'?'#991b1b':'#405975',fontWeight:650}}>{receipt.message}</p>}
    {receipt?.status==='VERIFIED'&&receipt?.outcome==='APPROVED'&&typeof onEnterHrCapacity==='function'&&
      <div style={{display:'flex',gap:9,alignItems:'center',flexWrap:'wrap'}}>
        <button type="button" style={{...button,background:'#173c70',color:'#fff'}}
          onClick={onEnterHrCapacity}>Continue to HR interview scheduling</button>
        <span style={{fontSize:12,color:'#405975'}}>Complete secure HR sign-in, open Senior Architect in Hiring → Interviews, then create a real interview draft. No booking was created by approval.</span>
      </div>}
  </section></>;
}
/* ARTIFACT: FounderInterviewCompensatingReview.jsx
 * VERSION: v1.2.4-EXPLICIT-DECISION-FORM-READINESS
 * AUTHORITY BOUNDARY: Explicit Founder EOS permission & designation required.
 * TENANT POSTURE: Canonical tenant and authenticated session.
 * FAIL-CLOSED POSTURE: No UI success without GET source readback.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
