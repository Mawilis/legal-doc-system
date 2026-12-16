/**
 * TITLE: WILSY OS candidate enrollment handoff
 * VERSION: v1.1.0-STALE-IDENTITY-ENROLLMENT-UX
 * CHANGELOG: v1.1.0-STALE-IDENTITY-ENROLLMENT-UX Displays superseded candidate enrollment as historical stale evidence, never as current activation.
 * AUTHORITY: EOS candidate enrollment, authority and activation registries.
 * EPITOME: A single issuer-proof workflow for authorized People and My Work actors.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCandidateEnrollment.jsx
 * COLLABORATION / OWNERSHIP: HR, IAM, My Work and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT reconciles each explicit action with independent source readback.
 * COMPLIANCE: POPIA section 19, WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No proof storage, telemetry, activation secrets or proxy consent.
 * TENANT BOUNDARY: Exact tenant and candidate, remounted for each authenticated scope.
 * AUTHORITY BOUNDARY: Current EOS permission and maker-checker controls remain mandatory.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useEffect,useRef,useState} from 'react';
import {getHiringCandidateEnrollment,submitCandidateEnrollment} from '../../services/hrService';

const steps={
  PROPOSAL:['Identity administrator','Submit signed identity proof','Submit enrollment'],
  REVIEW:['Independent reviewer','Review the issuer proof and decide','Record decision'],
  PROVISION:['Identity administrator','Provision suspended access with the approved proof','Prepare activation'],
  ACTIVATION:['Candidate','Complete secure activation and MFA when the invitation arrives'],
  ACTIVATED:['Candidate','Manage interview contact consent in the candidate portal'],
  REJECTED:['Identity administrator','Enrollment rejected. Review the decision before further action'],
  REVOKED:['Identity administrator','Access revoked. Review the revocation record'],
  EXPIRED:['Identity administrator','Enrollment expired. Review eligibility for renewal'],
};
const control={minHeight:42,border:'1px solid #94a3b8',borderRadius:7,padding:'6px 10px',
  background:'#fff',color:'#173451',WebkitTextFillColor:'#173451',maxWidth:'100%',fontSize:13};
const primary={...control,background:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',justifySelf:'start'};
const paint=color=>({color,WebkitTextFillColor:color});

/** @description Display one exact-scope enrollment action and its immutable source receipt.
 * @collaboration Interview invitation status and authenticated My Work task details.
 * @institutional The issuer file is held only for one submission. Unknown writes require readback. */
export default function HrCandidateEnrollment({tenantId,candidateId,initial,onChanged,expectedStep}) {
  const [row,setRow]=useState(initial);
  const [error,setError]=useState('');
  const [busy,setBusy]=useState(false);
  const [decision,setDecision]=useState('');
  const [uncertain,setUncertain]=useState(false);
  const mounted=useRef(false);
  const pending=useRef(false);
  const refresh=async()=>{
    const current=await getHiringCandidateEnrollment(candidateId,tenantId);
    if(mounted.current){setRow(current);setError('');setUncertain(false);setDecision('');}
    return current;
  };
  useEffect(()=>{
    mounted.current=true;
    // Strict Mode can retire an initial request before it completes. A stale
    // read must never reset a reviewer's decision or re-enable an old action.
    let active=true;
    if(!initial)void getHiringCandidateEnrollment(candidateId,tenantId)
      .then(current=>{if(active)setRow(current);})
      .catch(()=>{if(active)setError('Enrollment status unavailable. Check your access and retry.');});
    return ()=>{active=false;mounted.current=false;};
  },[tenantId,candidateId]);
  const submit=async event=>{
    event.preventDefault();
    if(!row?.authorized||pending.current||uncertain)return;
    const data=new FormData(event.currentTarget);
    pending.current=true;setBusy(true);setError('');
    let sent=false;
    try{
      const body={};
      if(row.step==='REVIEW'){
        body.decision=decision;
        body.expected_revision=row.revision;
        body.reason=String(data.get('reason')).trim();
        if(decision==='APPROVE')body.valid_until=new Date(String(data.get('until'))).toISOString();
      }
      if(decision!=='REJECT'){
        const file=data.get('proof');
        if(!file?.size||file.size>32768)throw new Error('Invalid proof');
        const proof=JSON.parse(await file.text());
        if(!proof?.attestation||typeof proof.signature_base64!=='string')throw new Error('Invalid proof');
        body.proof={attestation:proof.attestation,signature_base64:proof.signature_base64};
      }
      if(!mounted.current)return;
      sent=true;
      const receipt=await submitCandidateEnrollment(candidateId,tenantId,row.step,body);
      if(!mounted.current)return;
      const fresh=await getHiringCandidateEnrollment(candidateId,tenantId);
      if(row.step==='PROVISION'?fresh.step!=='ACTIVATION'||fresh.outbox_id!==receipt.activation_outbox_id
        :fresh.revision!==receipt.revision||fresh.receipt?.action!==({PROPOSAL:'PROPOSE',REVIEW:decision})[row.step])
        throw new Error('Pending reconciliation');
      if(mounted.current){setRow(fresh);setExpanded(false);setDecision('');await onChanged?.();}
    }catch(failure){
      if(!mounted.current)return;
      const denied=[400,403,404,409,422].includes(failure?.response?.status);
      setUncertain(sent&&!denied);
      setError(!sent?'Select a signed issuer JSON file up to 32 KB and check the fields.'
        :denied?'EOS denied this action. Check your authority, issuer proof and current policy.'
        :'Outcome unverified. Read the current record before taking further action.');
    }finally{pending.current=false;if(mounted.current)setBusy(false);}
  };
  const [actor,next,action]=steps[row?.step]||[];
  const [expanded,setExpanded]=useState(Boolean(expectedStep));
  const failed=['REJECTED','REVOKED','EXPIRED'].includes(row?.step);
  const stale=row?.step==='STALE';
  return <section data-testid="candidate-enrollment-workflow" aria-label="Candidate enrollment"
    style={{display:'grid',gap:7,fontSize:13,background:'#fff',...paint('#173451'),overflowWrap:'anywhere'}}>
    <style>{`
      section[data-testid="candidate-enrollment-workflow"] .enrollmentPrimary.enrollmentPrimary {
        color:#fff !important;-webkit-text-fill-color:#fff !important;background:#173c70 !important;
        text-transform:none !important;font-weight:600;box-sizing:border-box;min-height:42px;
      }
      section[data-testid="candidate-enrollment-workflow"] .enrollmentPrimary:focus-visible {
        outline:3px solid #1d4ed8;outline-offset:3px;
      }
      section[data-testid="candidate-enrollment-workflow"] label {display:grid;gap:4px;min-width:0;}
      section[data-testid="candidate-enrollment-workflow"] input {box-sizing:border-box;width:100%;min-width:0;}
      section[data-testid="candidate-enrollment-workflow"] form {max-width:34rem;}
      section[data-testid="candidate-enrollment-workflow"] details[open] > summary.enrollmentPrimary {
        background:#eef4fc !important;color:#173451 !important;-webkit-text-fill-color:#173451 !important;
      }
    `}</style>
    {row&&<>
      {stale
        ? <strong style={paint('var(--wilsy-status-attention-text)')}>Previous candidate enrollment is stale</strong>
        : <span style={paint(failed?'#991b1b':'#854d0e')}>{actor} · {next}</span>}
      {row.receipt&&<details>
        <summary style={paint(stale?'var(--wilsy-status-attention-text)':failed?'var(--wilsy-status-danger-text)':'var(--wilsy-status-success-text)')}>{stale
          ? 'Previous enrollment · stale identity'
          : {{PROPOSE:'Proposal recorded',APPROVE:'Enrollment approved',
              RENEW:'Enrollment renewed',REJECT:'Enrollment rejected',REVOKE:'Enrollment revoked'}[row.receipt.action]}
          } · Revision {row.revision}</summary>
        <small>Audit receipt · {row.receipt.fingerprint}</small>
      </details>}
      {row.step==='ACTIVATED'&&<span style={paint('#166534')}>Activation verified</span>}
      {stale&&<p role="status" style={paint('#92400e')}>
        The applicant profile was replaced under an approved recovery. This previous candidate identity enrollment cannot be reused; fresh identity proof and a new independently approved enrollment are required.
      </p>}
      {expectedStep&&expectedStep!==row.step&&<span>Assignment changed. Reopen My Work for the current task.</span>}
      {row.authorized&&action&&!uncertain&&(!expectedStep||expectedStep===row.step)&&
        <details key={row.step} open={expanded} onToggle={event=>setExpanded(event.currentTarget.open)}>
          <summary className="enrollmentPrimary" style={{...primary,display:'inline-flex',alignItems:'center',cursor:'pointer'}}>{expanded?'Close enrollment workflow':'Open enrollment workflow'}</summary>
          <form onSubmit={submit} style={{display:'grid',gap:8,marginTop:8}}>
            {row.step==='REVIEW'&&<>
              <label>Independent decision <select style={control} required value={decision} onChange={e=>setDecision(e.target.value)}>
                <option value="">Select a decision</option><option value="APPROVE">Approve</option><option value="REJECT">Reject</option>
              </select></label>
              {decision==='APPROVE'&&<label>Valid until (local time) <input type="datetime-local" name="until" required style={control}/></label>}
              <label>Decision reason <input required name="reason" minLength={12} maxLength={1000} style={control}/></label>
            </>}
            {decision!=='REJECT'&&<label>Signed identity proof <input style={control} name="proof" type="file" accept=".json,application/json" required/></label>}
            <button className="enrollmentPrimary" type="submit" disabled={busy} style={primary}>{busy?'Verifying…':action}</button>
          </form>
        </details>}
    </>}
    {!row&&!error&&<span role="status">Checking enrollment…</span>}
    {error&&<div role="alert" style={paint('#991b1b')}>{error} <button type="button" style={control}
      onClick={()=>void refresh().catch(()=>setError('Enrollment status unavailable. Retry readback.'))}>Read current record</button></div>}
  </section>;
}

/* ARTIFACT: HrCandidateEnrollment.jsx
 * VERSION: v1.1.0-STALE-IDENTITY-ENROLLMENT-UX
 * AUTHORITY BOUNDARY: Source-authorized enrollment only.
 * TENANT POSTURE: Exact tenant, principal scope and candidate.
 * FAIL-CLOSED POSTURE: Unconfirmed commands require independent readback.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
