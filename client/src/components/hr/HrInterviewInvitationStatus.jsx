/**
 * TITLE: WILSY OS Interview Invitation Source-Truth Workbench
 * VERSION: v1.6.0-CONSENT-READY-QUEUE-GATE
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Queue verified-contact-consent interviews and show only authoritative
 *          dispatch/receipt state without pretending to deliver an invitation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewInvitationStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, hrService and EOS outbox.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE independently reads current EOS candidate opt-in and approved enrollment before offering Queue; errors fail closed and the UI tells HR which candidate-owned step is outstanding without creating consent or delivery.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE compresses invitation into one focused operational row, makes source status small and readable, replaces oversized CTA with compact 36px action, shortens consent error without changing its meaning, and retains independent delivery verification and accessible alert.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE recognizes source-owned IN_FLIGHT as purple progress, never delivery; missing consent/enrollment still cannot be bypassed.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE makes independently verified queued/dispatch pending a purple progress state rather than repeating the amber unqueued warning, explains explicit candidate consent and enrollment prerequisites, and never asserts invitation delivery before provider proof.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE scopes explicit white-on-navy queue action and dark-on-pale disabled styling against global CSS overrides without changing consent, authorization or delivery semantics.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE reserves green for verified recipient delivery/response, amber for not queued or pending dispatch and red for denied/failed/reconciliation states; gives the real source-owned queue command prominent accessible contrast.
 * CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE replaces old pale-amber invitation statuses with readable source-truth purple pending and green verified, plus a concise operator next action; keeps consent and provider readback boundaries.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-CONSENT-GATED-QUEUE enables opt-in checked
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
  minHeight:34,border:'1px solid #b5c7dc',borderRadius:6,
  background:'#fff',color:'#173c70',padding:'6px 10px',fontSize:12,
  fontWeight:750,cursor:'pointer',
};
const stateText={
  NOT_QUEUED:['Not queued','#713f12'],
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
  const [readiness,setReadiness]=useState(null);
  const [state,setState]=useState('PENDING');
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  const fence=useRef(0);
  const commandKey=useRef(null);
  const allowed=Boolean(tenantId&&candidateId&&principalId&&scopeKey
    &&interview?.interview_id&&interview?.status==='SCHEDULED');
  const canQueue=allowed&&principalId===interview.created_by_principal_id
    &&readiness?.status==='READY'&&readiness?.can_queue===true;

  const load=async()=>{
    const generation=fence.current;
    setState('PENDING');
    setMessage('');
    const row=await hrService.getHiringInterviewInvitation(
      candidateId,interview.interview_id,tenantId,
    );
    const gate=row.status==='NOT_QUEUED'
      ? await hrService.getHiringInterviewInvitationReadiness(
          candidateId,interview.interview_id,tenantId,
        ) : null;
    if(generation!==fence.current)return;
    if(row.interview_revision!==interview.revision
      || (gate && gate.interview_revision!==interview.revision)){
      setState('UNAVAILABLE');
      setMessage('Interview has changed. Refresh the appointment.');
      return;
    }
    setSource(row);
    setReadiness(gate);
    setState('VERIFIED');
  };

  useEffect(()=>{
    const generation=++fence.current;
    setSource(null);setReadiness(null);setState('PENDING');setMessage('');
    commandKey.current=null;
    if(allowed){
      void load().catch(error=>{
        if(generation!==fence.current)return;
        setState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
        setMessage('Invitation or consent readiness source cannot be verified. Queueing is unavailable.');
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
  const consentBlocked=message.includes('Candidate contact consent has not been independently verified');
  const enrollmentBlocked=message.includes('Current candidate portal enrollment is not independently approved');
  const visibleMessage=consentBlocked
    ? 'Candidate consent required. Candidate must opt in through the authorized channel; HR cannot consent for them.'
    : enrollmentBlocked
      ? 'Candidate enrollment approval required before an invitation can be queued.'
      : message;
  const invitationTone=invitationComplete
    ? {bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
    : invitationFailed
      ? {bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
      : invitationPending
        ? {bg:'#f5f3ff',border:'#7c3aed',ink:'#5b21b6'}
        : {bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  return <section aria-label="Candidate interview invitation status"
    data-wilsy-interview-invitation-tone={invitationComplete?'verified':invitationFailed?'exception':invitationPending?'pending':'action-required'}
    style={{gridColumn:'1 / -1',display:'grid',gap:7,padding:'10px 12px',
      borderLeft:'4px solid '+invitationTone.border,
      borderTop:'1px solid #cbd5e1',borderRight:'1px solid #cbd5e1',
      borderBottom:'1px solid #cbd5e1',borderRadius:7,
      background:'#ffffff',marginTop:8,color:'#153654'}}>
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
    <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',
      gap:8,flexWrap:'wrap'}}>
      <strong style={{fontSize:13,color:'#153654',WebkitTextFillColor:'#153654'}}>
        Candidate invitation
      </strong>
      <span aria-label="Current invitation source status"
        style={{fontSize:11,fontWeight:750,padding:'3px 7px',
          background:invitationTone.bg,border:'1px solid '+invitationTone.border,
          borderRadius:5,color:invitationTone.ink,WebkitTextFillColor:invitationTone.ink}}>
        {detail?.[0]||(state==='PENDING'?'Checking source…':
          state==='DENIED'?'Source access denied':'Source unavailable')}
      </span>
    </div>
    <div style={{display:'flex',alignItems:'center',flexWrap:'wrap',gap:8}}>
      {state==='VERIFIED'&&source?.status==='NOT_QUEUED'&&canQueue&&
        <button type="button" className="wilsyInterviewQueueAction"
          style={{...action,background:'#174078',color:'#fff',
            WebkitTextFillColor:'#fff',border:'1px solid #174078',
            minHeight:36,fontSize:12}} disabled={busy} onClick={()=>void queue()}>
          {busy?'Queuing…':'Queue invitation'}
        </button>}
      <button type="button" style={{...action,background:'#fff',
        color:'#173c70',WebkitTextFillColor:'#173c70',minHeight:34}}
        disabled={busy} onClick={()=>void load().catch(()=>{
          setState('UNAVAILABLE');
          setMessage('Invitation or consent readiness source unavailable.');
        })}>
        Refresh status
      </button>
      {state==='VERIFIED'&&source?.status==='NOT_QUEUED'&&
        <span style={{fontSize:12,color:'#475569',WebkitTextFillColor:'#475569'}}>
          {readiness?.status==='READY'
            ? 'Consent and enrollment verified · Queue when ready'
            : readiness?.status==='CANDIDATE_CONSENT_REQUIRED'
              ? 'Awaiting candidate interview-contact consent'
              : readiness?.status==='CANDIDATE_ENROLLMENT_REQUIRED'
                ? 'Awaiting independently approved candidate enrollment'
                : 'Invitation prerequisite cannot be verified'}
        </span>}
    </div>
    {source?.status==='NOT_QUEUED'&&readiness?.status==='CANDIDATE_CONSENT_REQUIRED'&&
      <p role="status" style={{margin:0,fontSize:12,lineHeight:1.5,
        color:'#713f12',WebkitTextFillColor:'#713f12'}}>
        Candidate action: sign in independently to Candidate Portal → My interviews,
        read the interview-contact notice and explicitly opt in. HR cannot do this for them.
      </p>}
    {source?.status==='NOT_QUEUED'&&readiness?.status==='CANDIDATE_ENROLLMENT_REQUIRED'&&
      <p role="status" style={{margin:0,fontSize:12,lineHeight:1.5,
        color:'#713f12',WebkitTextFillColor:'#713f12'}}>
        Candidate identity enrollment needs separate governed approval before
        consent or invitation queueing is possible.
      </p>}
    {visibleMessage&&<div role={consentBlocked||enrollmentBlocked?'alert':'status'}
      style={{fontSize:12,lineHeight:1.5,padding:'7px 9px',
        borderLeft:'3px solid '+(consentBlocked||enrollmentBlocked?'#a16207':invitationTone.border),
        background:consentBlocked||enrollmentBlocked?'#fffbeb':invitationTone.bg,
        color:consentBlocked||enrollmentBlocked?'#713f12':invitationTone.ink,
        WebkitTextFillColor:consentBlocked||enrollmentBlocked?'#713f12':invitationTone.ink}}>
      {visibleMessage}
    </div>}
    {state==='VERIFIED'&&['QUEUED','IN_FLIGHT','PROVIDER_ACCEPTED',
      'RECIPIENT_DELIVERED','CANDIDATE_CONFIRMED','DELIVERY_FAILED'].includes(source?.status)&&
      <p style={{fontSize:12,margin:0,color:'#475569'}}>
        {source?.status==='QUEUED'?'Next: verify provider dispatch and delivery.'
        :source?.status==='IN_FLIGHT'?'Dispatch running; delivery not yet verified.'
        :source?.status==='PROVIDER_ACCEPTED'?'Next: verify recipient delivery.'
        :source?.status==='RECIPIENT_DELIVERED'?'Next: await candidate response.'
        :source?.status==='CANDIDATE_CONFIRMED'?'Candidate response verified.'
        :'Review delivery failure and authorized recovery.'}
      </p>}
    <details style={{fontSize:12,color:'#475569'}}>
      <summary style={{cursor:'pointer',fontWeight:650}}>Consent and delivery evidence</summary>
      Candidate opt-in must be verified independently. Queued does not mean sent,
      delivered or accepted. The current interview revision and candidate enrollment
      must be authorized by EOS.
    </details>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewInvitationStatus.jsx
 * VERSION: v1.6.0-CONSENT-READY-QUEUE-GATE
 * AUTHORITY BOUNDARY: Candidate consent and provider outcomes source-owned only.
 * TENANT POSTURE: Exact candidate, revision and current operator readback.
 * FAIL-CLOSED POSTURE: No sent/delivered/confirmed claim from QUEUED state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
