/**
 * TITLE: WILSY OS Interview Invitation Source-Truth Workbench
 * VERSION: v1.4.1-DISPATCH-PROGRESS-STATE
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Queue verified-contact-consent interviews and show only authoritative
 *          dispatch/receipt state without pretending to deliver an invitation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewInvitationStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, hrService and EOS outbox.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.4.1-DISPATCH-PROGRESS-STATE recognizes source-owned IN_FLIGHT as purple progress, never delivery; missing consent/enrollment still cannot be bypassed.
 * CHANGELOG: v1.4.1-DISPATCH-PROGRESS-STATE makes independently verified queued/dispatch pending a purple progress state rather than repeating the amber unqueued warning, explains explicit candidate consent and enrollment prerequisites, and never asserts invitation delivery before provider proof.
 * CHANGELOG: v1.4.1-DISPATCH-PROGRESS-STATE scopes explicit white-on-navy queue action and dark-on-pale disabled styling against global CSS overrides without changing consent, authorization or delivery semantics.
 * CHANGELOG: v1.4.1-DISPATCH-PROGRESS-STATE reserves green for verified recipient delivery/response, amber for not queued or pending dispatch and red for denied/failed/reconciliation states; gives the real source-owned queue command prominent accessible contrast.
 * CHANGELOG: v1.4.1-DISPATCH-PROGRESS-STATE replaces old pale-amber invitation statuses with readable source-truth purple pending and green verified, plus a concise operator next action; keeps consent and provider readback boundaries.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-CONSENT-GATED-QUEUE enables opt-in checked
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
  IN_FLIGHT:['Dispatch in progress · Delivery not verified','#6b21a8'],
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
      setMessage('Invitation queued and independently verified in EOS. Awaiting provider dispatch; no email delivery is yet proven.');
      commandKey.current=null;
    }catch(error){
      if(generation===fence.current){
        const payload=error?.response?.data||{};
        const code=typeof payload.detail==='string' ? payload.detail
          : typeof payload.error_code==='string' ? payload.error_code : '';
        const reason={
          INTERVIEW_CANDIDATE_CONTACT_CONSENT_REQUIRED:
            'Candidate contact consent has not been independently verified. The candidate must opt in through the authorized candidate channel; HR cannot grant consent on their behalf.',
          INTERVIEW_CURRENT_CANDIDATE_ENROLLMENT_REQUIRED:
            'Current candidate portal enrollment is not independently approved. Complete the authorized candidate identity and enrollment workflow before queueing.',
          INTERVIEW_NOT_SCHEDULED:
            'The interview is not currently scheduled in EOS. Refresh the booking.',
          INTERVIEW_INVITATION_SOURCE_UNAVAILABLE:
            'Invitation evidence storage is unavailable. Verify EOS source health before retrying.',
          INTERVIEW_CONSENT_SOURCE_UNAVAILABLE:
            'Candidate consent source is unavailable. Do not assume consent.',
        };
        const status=error?.response?.status;
        setMessage(reason[code] || (status===403
          ? 'EOS denied this operator permission to queue an invitation.'
          : status===409
            ? 'EOS rejected an invitation prerequisite. Verify candidate consent, enrollment and current interview revision before retrying.'
            : status===503
              ? 'Invitation or consent source is unavailable. Retry after source recovery.'
              : 'Invitation queue result could not be independently verified. Refresh the current invitation before retrying.'));
      }
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  const detail=source?stateText[source.status]:null;
  const invitationComplete=state==='VERIFIED' &&
    ['RECIPIENT_DELIVERED','CANDIDATE_CONFIRMED'].includes(source?.status);
  const invitationFailed=state==='DENIED'||state==='UNAVAILABLE' ||
    ['DELIVERY_FAILED','RECONCILIATION_REQUIRED','CANDIDATE_DECLINED'].includes(source?.status);
  const invitationPending=state==='VERIFIED' &&
    ['QUEUED','IN_FLIGHT','PROVIDER_ACCEPTED'].includes(source?.status);
  const invitationTone=invitationComplete
    ? {bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
    : invitationFailed
      ? {bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
      : invitationPending
        ? {bg:'#f5f3ff',border:'#7c3aed',ink:'#5b21b6'}
        : {bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  return <section aria-label="Candidate interview invitation status"
    data-wilsy-interview-invitation-tone={invitationComplete?'verified':invitationFailed?'exception':invitationPending?'pending':'action-required'}
    style={{gridColumn:'1 / -1',display:'grid',gap:9,padding:14,
      border:'2px solid '+invitationTone.border,borderRadius:9,
      background:invitationTone.bg,marginTop:10,
      color:invitationTone.ink,WebkitTextFillColor:invitationTone.ink}}>
    <style>{`
      [data-wilsy-interview-invitation-tone] button.wilsyInterviewQueueAction:not(:disabled) {
        background:#174078 !important;
        color:#ffffff !important;
        -webkit-text-fill-color:#ffffff !important;
        border:2px solid #174078 !important;
        opacity:1 !important;
      }
      [data-wilsy-interview-invitation-tone] button.wilsyInterviewQueueAction:disabled {
        background:#e2e8f0 !important;
        color:#334155 !important;
        -webkit-text-fill-color:#334155 !important;
        border:2px solid #94a3b8 !important;
        opacity:1 !important;
      }
    `}</style>
    <div style={{display:'flex',justifyContent:'space-between',flexWrap:'wrap',gap:8}}>
      <strong style={{color:invitationTone.ink,WebkitTextFillColor:invitationTone.ink,
        fontSize:15}}>Candidate invitation · {invitationComplete?'Delivery verified'
          :invitationFailed?'Attention required':invitationPending?'Queued · awaiting dispatch':'Action required'}</strong>
      <span style={{fontSize:12,fontWeight:750,padding:'5px 9px',
        background:'#ffffff',border:'1px solid '+invitationTone.border,
        borderRadius:7,color:invitationTone.ink,WebkitTextFillColor:invitationTone.ink}}>
        {detail?.[0]||(state==='PENDING'?'Checking invitation source…':
          state==='DENIED'?'Source access denied':'Source unavailable')}
      </span>
    </div>
    {state==='VERIFIED'&&source?.status==='NOT_QUEUED'&&canQueue&&
      <button type="button" className="wilsyInterviewQueueAction" style={{...action,justifySelf:'start',
          background:'#174078',color:'#ffffff',WebkitTextFillColor:'#ffffff',
          border:'2px solid #174078',fontSize:13,minHeight:44}} disabled={busy}
        onClick={()=>void queue()}>
        {busy?'Queuing…':'Queue candidate invitation'}
      </button>}
    {message&&<p role="status" style={{fontSize:13,fontWeight:650,lineHeight:1.55,
        color:invitationTone.ink,WebkitTextFillColor:invitationTone.ink}}>{message}</p>}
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
 * VERSION: v1.4.1-DISPATCH-PROGRESS-STATE
 * AUTHORITY BOUNDARY: Candidate consent and provider outcomes source-owned only.
 * TENANT POSTURE: Exact candidate, revision and current operator readback.
 * FAIL-CLOSED POSTURE: No sent/delivered/confirmed claim from QUEUED state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
