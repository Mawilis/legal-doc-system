/**
 * TITLE: WILSY OS — Independent CIPC Evidence Review Workspace
 * VERSION: v1.0.1-CIPC-REVIEW-REPLAY-SAFE-FORM
 * AUTHORITY: Current Python EOS corporate evidence review IAM, not client capacity.
 * EPITOME: A separate authorized HR Director may inspect official current CIPC
 *   disclosures and record attributable documentary review; no owner self-review.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderCorporateEvidenceReview.jsx
 * COLLABORATION / OWNERSHIP: Exact WILSY authenticated People HR Director route
 *   and Founder corporate evidence registry; downstream employment remains separate.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.1-CIPC-REVIEW-REPLAY-SAFE-FORM preserves the review command's idempotency key across transient submission retries, gives the acknowledgement a properly sized checkbox and retains session-bound close/reset behavior.
 * CHANGELOG: v1.0.0-CIPC-REVIEW-QUEUE-AND-ATTESTATION renders a protected, source-verified independent current-disclosure queue, explicit official-reference evidence review and reloaded persisted readback without creating director, employee, IAM or financial authority.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: No certificate PDF bytes, identity numbers, residential addresses or source object coordinates.
 * TENANT BOUNDARY: Exact canonical WILSY company only; review admission is separately enforced by EOS.
 * AUTHORITY BOUNDARY: Actual principal, current membership, selected HR Director,
 *   separate review IAM, and maker-checker are all verified server side.
 * FINANCIAL AUTHORITY BOUNDARY: No salary, payroll or expenditure.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import api from '../../services/api.js';

const TENANT='WILSYTENANT-4CD2FZ4O';
const ui=`
.cipcReview{color:#162f4d!important;-webkit-text-fill-color:#162f4d!important;background:#f3f6fa;min-height:68vh;padding:clamp(14px,2.5vw,28px)}
.cipcReview *{box-sizing:border-box}
.cipcReview :is(h1,h2,h3,label,span,p,strong,small){color:#162f4d!important;-webkit-text-fill-color:#162f4d!important;text-transform:none!important;letter-spacing:normal!important}
.cipcReview__inner{max-width:1040px;margin:0 auto;display:grid;gap:16px}
.cipcReview h1{font-size:clamp(22px,2vw,28px);font-weight:800;margin:0}
.cipcReview h2{font-size:17px;font-weight:800;margin:0}
.cipcReview p{font-size:13px;line-height:1.6;margin:0}
.cipcReview__muted{color:#49627f!important;-webkit-text-fill-color:#49627f!important}
.cipcReview__header,.cipcReview__row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.cipcReview__panel{padding:18px;border-radius:12px;border:1px solid #cad8e8;background:#fff;display:grid;gap:14px}
.cipcReview__button{background:#fff;border:1px solid #9bb2d0;color:#164174!important;-webkit-text-fill-color:#164174!important;border-radius:8px;padding:9px 14px;min-height:43px;cursor:pointer;font-size:13px;font-weight:750}
.cipcReview__button--primary{background:#174578;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#174578}
.cipcReview__button:focus-visible,.cipcReview input:focus-visible,.cipcReview textarea:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.cipcReview__button:disabled{opacity:.55;cursor:not-allowed}
.cipcReview__item{border:1px solid #d0dcea;border-radius:9px;padding:14px;display:grid;gap:10px}
.cipcReview__form{display:grid;gap:12px}
.cipcReview__form label{display:grid;gap:5px;font-size:13px;font-weight:700}
.cipcReview__form input:not([type=checkbox]),.cipcReview__form textarea{width:100%;border-radius:8px;min-height:44px;border:1px solid #9bb2d0;padding:10px;background:#fff;color:#173350!important;-webkit-text-fill-color:#173350!important;font-size:14px;resize:vertical}
.cipcReview__form input[type=checkbox]{width:18px;height:18px;min-height:18px;accent-color:#174578;flex:none}
.cipcReview__form label:has(input[type=checkbox]){display:flex;align-items:flex-start;gap:9px;line-height:1.5;font-weight:550}
.cipcReview__notice{padding:12px;border:1px solid #d3dfec;border-radius:8px;background:#f5f8fd}
.cipcReview__alert{padding:12px;border:1px solid #dfa9a9;border-radius:8px;background:#fff4f4}
`;
const validQueue=data=>data?.schema==='WILSY-FOUNDER-CIPC-REVIEW-QUEUE/V1'
  && data?.tenant_id===TENANT && Number.isSafeInteger(data.count)
  && data.count>=0 && data.count<=50 && Array.isArray(data.items)
  && data.items.length===data.count
  && data.items.every(item=>/^CEV-[A-F0-9]{32}$/.test(item.evidence_id)
    && item.document_kind==='CIPC_CURRENT_DISCLOSURE'
    && Number.isFinite(Date.parse(item.registered_at))
    && /^\d{4}-\d{2}-\d{2}$/.test(item.claimed_document_date));

export default function FounderCorporateEvidenceReview({principalId,sessionGeneration}){
  const navigate=useNavigate();
  const scope=JSON.stringify([principalId,sessionGeneration]);
  const scopeRef=useRef(scope);scopeRef.current=scope;
  const seq=useRef(0);
  const [list,setList]=useState({scope:null,status:'PENDING',items:[],message:''});
  const [selected,setSelected]=useState(null);
  const [reviewKey,setReviewKey]=useState(null);
  const [reference,setReference]=useState('');
  const [reason,setReason]=useState('');
  const [acknowledge,setAcknowledge]=useState(false);
  const [saving,setSaving]=useState({status:'IDLE',message:''});
  const reload=useCallback(async()=>{
    const request=++seq.current,requested=scope;
    setList({scope:requested,status:'PENDING',items:[],message:''});
    try{
      const response=await api.get('/hr/founder/corporate-evidence/review-queue',
        {headers:{'X-Tenant-ID':TENANT}});
      if(request!==seq.current||scopeRef.current!==requested)return;
      if(!validQueue(response?.data))throw new Error('CIPC_REVIEW_CONTRACT_INVALID');
      setList({scope:requested,status:'VERIFIED',items:response.data.items,message:''});
    }catch(error){
      if(request!==seq.current||scopeRef.current!==requested)return;
      const code=error?.response?.status;
      setList({scope:requested,status:code===403?'DENIED':'UNAVAILABLE',items:[],
        message:code===403?'Python EOS requires a separate authorized reviewer. A Founder cannot review their own certificate by switching capacities.'
          :'The current CIPC review queue is unavailable or its source response could not be verified.'});
    }
  },[scope]);
  useEffect(()=>{void reload();return()=>{seq.current+=1;}},[reload]);
  useEffect(()=>{
    setSelected(null);setReviewKey(null);setReference('');setReason('');setAcknowledge(false);
    setSaving({status:'IDLE',message:''});
  },[scope]);
  const current=list.scope===scope?list:{status:'PENDING',items:[],message:''};
  const active=current.status==='VERIFIED'&&current.items.find(item=>item.evidence_id===selected);
  const submit=async event=>{
    event.preventDefault();
    if(!active||!reviewKey||!acknowledge||reason.trim().length<50||reference.trim().length<12
      ||saving.status==='PENDING')return;
    const requested=scope,evidenceId=active.evidence_id;
    setSaving({status:'PENDING',message:'Recording the independent EOS documentary review…'});
    try{
      const response=await api.post('/hr/founder/corporate-evidence/'+encodeURIComponent(evidenceId)+'/independent-review',{
        official_disclosure_reference:reference.trim(),
        company_registration_number:'2024/617944/07',
        observed_current_director:true,
        review_reason:reason.trim(),
        verified_issuer_channel:'CIPC_OFFICIAL_DISCLOSURE_PORTAL',
        expected_record_status:'CUSTODIED_PENDING_VERIFICATION',
      },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':reviewKey}});
      if(scopeRef.current!==requested)return;
      if(response?.data?.schema!=='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
        ||response?.data?.tenant_id!==TENANT
        ||response?.data?.record?.evidence_id!==evidenceId
        ||response?.data?.record?.status!=='INDEPENDENT_REVIEW_RECORDED'
        ||response?.data?.record?.current_director_verified!==false){
        throw new Error('CIPC_REVIEW_RECEIPT_INVALID');
      }
      setSaving({status:'SAVED',message:'Independent documentary review recorded in EOS. Current personal identity and employment remain unverified.'});
      setSelected(null);setReviewKey(null);setReference('');setReason('');setAcknowledge(false);
      await reload();
    }catch(error){
      if(scopeRef.current!==requested)return;
      const code=error?.response?.status;
      setSaving({status:'FAILED',message:code===403
        ?'Independent checker authority was denied. Switching capacities cannot bypass maker-checker.'
        :code===409?'The original disclosure is no longer current or its review state changed. Refresh the queue.'
        :'EOS did not confirm a recorded review. Verify the official source and retry safely.'});
    }
  };
  return <main className="cipcReview" aria-label="Independent CIPC disclosure review">
    <style>{ui}</style>
    <div className="cipcReview__inner">
      <header className="cipcReview__header">
        <div><p className="cipcReview__muted">People / Corporate governance</p><h1>Independent CIPC review</h1>
          <p className="cipcReview__muted">Review current official disclosures only under separate EOS checker authority.</p></div>
        <button className="cipcReview__button" type="button" onClick={()=>navigate('/people/overview')}>Back to People</button>
      </header>
      <div className="cipcReview__panel">
        <div className="cipcReview__header"><h2>Disclosures awaiting review</h2>
          <button type="button" className="cipcReview__button" disabled={current.status==='PENDING'}
            onClick={reload}>Refresh</button></div>
        {current.status==='VERIFIED'?(
          current.items.length?current.items.map(item=><div key={item.evidence_id} className="cipcReview__item">
            <div className="cipcReview__row"><div><strong>Current CIPC company disclosure</strong>
              <p className="cipcReview__muted">{item.evidence_id} · Document dated {item.claimed_document_date}</p></div>
              <button type="button" className="cipcReview__button"
                onClick={()=>{setSelected(old=>old===item.evidence_id?null:item.evidence_id);
                  setReviewKey(crypto.randomUUID());setReference('');setReason('');setAcknowledge(false);}}>
                {selected===item.evidence_id?'Close review':'Review document'}
              </button></div>
            {selected===item.evidence_id&&<form className="cipcReview__form" onSubmit={submit}>
              <p className="cipcReview__notice">Independently obtain and inspect the current disclosure through the official CIPC portal.
                Confirm the registered entity and director there. The uploaded PDF alone is not independent proof;
                this review will not grant employment or IAM.</p>
              <label>Official CIPC disclosure reference
                <input value={reference} minLength={12} maxLength={180} required
                  pattern="[A-Za-z0-9][A-Za-z0-9/._:-]{11,179}"
                  onChange={e=>setReference(e.target.value)} placeholder="Official reference issued by CIPC"/>
              </label>
              <label>Documented independent findings
                <textarea required minLength={50} maxLength={2000} rows={4} value={reason}
                  onChange={e=>setReason(e.target.value)}
                  placeholder="Record the official source, date, company and director facts personally checked."/>
              </label>
              <label><input type="checkbox" checked={acknowledge}
                onChange={e=>setAcknowledge(e.target.checked)} required/>
                I checked the current official CIPC source independently, and I am not the Founder whose document I am reviewing.</label>
              <button type="submit" className="cipcReview__button cipcReview__button--primary"
                disabled={!acknowledge||reason.trim().length<50||reference.trim().length<12||saving.status==='PENDING'}>
                Record documentary review
              </button>
            </form>}
          </div>):<p className="cipcReview__notice">EOS verified no current disclosures awaiting this independent reviewer.</p>
        ):<p role={current.status==='PENDING'?'status':'alert'} className="cipcReview__alert">
          {current.status==='PENDING'?'Verifying your corporate reviewer authority…':current.message}</p>}
        {saving.status!=='IDLE'&&<p role={saving.status==='FAILED'?'alert':'status'}
          className={saving.status==='FAILED'?'cipcReview__alert':'cipcReview__notice'}>{saving.message}</p>}
      </div>
    </div>
  </main>;
}

// ARTIFACT: client/src/components/workspaces/FounderCorporateEvidenceReview.jsx
// VERSION: v1.0.1-CIPC-REVIEW-REPLAY-SAFE-FORM
// AUTHORITY BOUNDARY: Exactly one admitted independent EOS reviewer; no self-review or IAM grant.
// TENANT POSTURE: Canonical WILSY only; no certificate personal information projected.
// FAIL-CLOSED POSTURE: Denial, expired source, mismatched receipt or changed session never become verified director or employee.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
