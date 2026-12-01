/**
 * TITLE: WILSY OS Interview Invitation Source-Truth Workbench
 * VERSION: v1.1.0-HR21-SEMANTIC-INVITATION-HANDOFF
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Queue verified-contact-consent interviews and show only authoritative
 *          dispatch/receipt state without pretending to deliver an invitation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewInvitationStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, hrService and EOS outbox.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.1.0-HR21-SEMANTIC-INVITATION-HANDOFF replaces old pale-amber invitation statuses with readable source-truth purple pending and green verified, plus a concise operator next action; keeps consent and provider readback boundaries.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-CONSENT-GATED-QUEUE enables opt-in checked
 *            invitation intent, exact readback, distinct unproven/pending statuses.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant email, token, meeting secret or identity.
 * TENANT BOUNDARY: Exact principal/session/candidate/current interview revision.
 * AUTHORITY BOUNDARY: Client never grants consent; only independently enrolled
 *                     candidate may consent; provider send remains separate.
 * FINANCIAL AUTHORITY BOUNDARY: No offer funding or monetary execution.
 */
import React,{useEffect,useRef,useState} from 'react';
import * as hrService from '../../services/hrService';

const action={
  minHeight:38,border:'1px solid #b5c7dc',borderRadius:8,
  background:'#fff',color:'#173c70',padding:'8px 12px',fontSize:12,
  fontWeight:750,cursor:'pointer',
};
const stateText={
  NOT_QUEUED:['Invitation not queued','#405975'],
  QUEUED:['Awaiting dispatch worker','#6b21a8'],
  PROVIDER_ACCEPTED:['Provider accepted · Delivery pending','#6b21a8'],
  RECIPIENT_DELIVERED:['Provider delivery receipt verified','#166534'],
  CANDIDATE_CONFIRMED:['Candidate response verified','#166534'],
  CANDIDATE_DECLINED:['Candidate declined','#991b1b'],
  DELIVERY_FAILED:['Delivery failed','#991b1b'],
  RECONCILIATION_REQUIRED:['Provider outcome requires reconciliation','#991b1b'],
  CANCELLED:['Invitation cancelled','#991b1b'],
};

/**
 * @description Display source-backed consent-gated queue for current HR operator.
 * @param {Object} props - Authenticated scope and exact candidate interview.
 * @returns {React.ReactElement} Invitation source status and queue command.
 */
export default function HrInterviewInvitationStatus({
  tenantId,candidateId,principalId,scopeKey,interview,
}) {
  const [source,setSource]=useState(null);
  const [state,setState]=useState('PENDING');
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  const fence=useRef(0);
  const commandKey=useRef(null);
  const allowed=Boolean(tenantId&&candidateId&&principalId&&scopeKey
    &&interview?.interview_id&&interview?.status==='SCHEDULED');
  const canQueue=allowed&&principalId===interview.created_by_principal_id;

  const load=async()=>{
    const generation=fence.current;
    setState('PENDING');
    const row=await hrService.getHiringInterviewInvitation(
      candidateId,interview.interview_id,tenantId,
    );
    if(generation!==fence.current)return;
    if(row.interview_revision!==interview.revision){
      setState('UNAVAILABLE');
      setMessage('Interview has changed. Refresh the appointment.');
      return;
    }
    setSource(row);
    setState('VERIFIED');
  };

  useEffect(()=>{
    const generation=++fence.current;
    setSource(null);setState('PENDING');setMessage('');
    commandKey.current=null;
    if(allowed){
      hrService.getHiringInterviewInvitation(
        candidateId,interview.interview_id,tenantId,
      ).then(row=>{
        if(generation!==fence.current)return;
        if(row.interview_revision!==interview.revision){
          setState('UNAVAILABLE');setMessage('Interview revision is no longer current.');
          return;
        }
        setSource(row);setState('VERIFIED');
      }).catch(error=>{
        if(generation!==fence.current)return;
        setState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
      });
    }
    return()=>{fence.current+=1;};
  },[allowed,tenantId,candidateId,principalId,scopeKey,interview?.interview_id,interview?.revision]);

  if(!allowed)return null;

  const queue=async()=>{
    if(busy||!canQueue||state!=='VERIFIED'||source?.status!=='NOT_QUEUED')return;
    const generation=fence.current;
    setBusy(true);setMessage('');
    try{
      if(!commandKey.current)commandKey.current=crypto.randomUUID();
      const receipt=await hrService.queueHiringInterviewInvitation(
        candidateId,interview.interview_id,tenantId,commandKey.current,
      );
      if(generation!==fence.current)return;
      const stored=await hrService.getHiringInterviewInvitation(
        candidateId,interview.interview_id,tenantId,
      );
      if(generation!==fence.current)return;
      if(stored.status!=='QUEUED'||stored.invitation_id!==receipt?.invitation_id
        ||stored.interview_revision!==interview.revision
        ||stored.revision!==receipt?.revision){
        throw new Error('EOS invitation intent source readback not verified.');
      }
      setSource(stored);
      setState('VERIFIED');
      setMessage('Invitation intent queued in EOS. No email delivery is yet proven.');
      commandKey.current=null;
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message||'Invitation intent not verified.',
      );
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  const detail=source?stateText[source.status]:null;
  return <section aria-label="Candidate interview invitation status"
    style={{gridColumn:'1 / -1',display:'grid',gap:8,padding:10,
      border:'1px solid #d3deeb',borderRadius:8,background:'#f8fbff',marginTop:8}}>
    <div style={{display:'flex',justifyContent:'space-between',flexWrap:'wrap',gap:8}}>
      <strong style={{color:'#173654',fontSize:12}}>Candidate invitation</strong>
      <span style={{fontSize:12,color:detail?.[1]||(state==='DENIED'||state==='UNAVAILABLE'?'#991b1b':'#405975')}}>
        {detail?.[0]||(state==='PENDING'?'Checking invitation source…':
          state==='DENIED'?'Source access denied':'Source unavailable')}
      </span>
    </div>
    {state==='VERIFIED'&&source?.status==='NOT_QUEUED'&&canQueue&&
      <button type="button" style={{...action,justifySelf:'start'}} disabled={busy}
        onClick={()=>void queue()}>
        {busy?'Queuing…':'Queue candidate invitation'}
      </button>}
    {message&&<p role="status" style={{fontSize:12,color:'#173654'}}>{message}</p>}
    <div style={{fontSize:12,color:'#405975',WebkitTextFillColor:'#405975'}}>
      {state==='VERIFIED'&&source?.status==='QUEUED'
        ? 'Next action · Verify dispatch and delivery evidence.'
        : state==='VERIFIED'&&source?.status==='PROVIDER_ACCEPTED'
          ? 'Next action · Verify recipient delivery before requesting confirmation.'
          : state==='VERIFIED'&&source?.status==='RECIPIENT_DELIVERED'
            ? 'Next action · Await a verified candidate response.'
            : state==='VERIFIED'&&source?.status==='CANDIDATE_CONFIRMED'
              ? 'Candidate response verified. Interview participation remains separately governed.'
              : state==='VERIFIED'&&source?.status==='DELIVERY_FAILED'
                ? 'Delivery failed. Review the authorized delivery recovery process.'
                : null}
    </div>
    <details style={{fontSize:12,color:'#405975'}}>
      <summary style={{cursor:'pointer',fontWeight:650}}>Delivery evidence and consent</summary>
      Candidate opt-in must be verified independently. A queued intent does not prove
      provider acceptance, recipient delivery or candidate RSVP.
    </details>
    <button type="button" style={{...action,justifySelf:'start'}} disabled={busy}
      onClick={()=>void load().catch(()=>setState('UNAVAILABLE'))}>Refresh invitation</button>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewInvitationStatus.jsx
 * VERSION: v1.1.0-HR21-SEMANTIC-INVITATION-HANDOFF
 * AUTHORITY BOUNDARY: Candidate consent and provider outcomes source-owned only.
 * TENANT POSTURE: Exact candidate, revision and current operator readback.
 * FAIL-CLOSED POSTURE: No sent/delivered/confirmed claim from QUEUED state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
