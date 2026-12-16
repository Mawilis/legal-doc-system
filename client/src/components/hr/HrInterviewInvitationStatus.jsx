/**
 * TITLE: WILSY OS Interview Invitation Source-Truth Workbench
 * VERSION: v1.12.0-STALE-IDENTITY-REVISION-DISCLOSURE
 * CHANGELOG: v1.12.0-STALE-IDENTITY-REVISION-DISCLOSURE Shows prior portal access, consent and invitation evidence as stale without implying current delivery or readiness.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Queue verified-contact-consent interviews and show only authoritative
 *          dispatch/receipt state without pretending to deliver an invitation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewInvitationStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, hrService and EOS outbox.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.11.0-GOVERNED-ENROLLMENT-WORKFLOW reads the canonical maker-checker enrollment projection and exposes responsible internal workflow without fabricating identity proof, activation or consent.
 * HISTORICAL CHANGELOG: v1.10.0-CANDIDATE-ACCESS-FIRST prioritizes unverified candidate portal admission ahead of contact consent and replaces premature disabled queue actions with a source-owned onboarding next step; preserves the current invitation consent and enrollment gates.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST restores scoped high-contrast enabled/disabled task buttons and invalidates optimistic consent readiness on an authoritative EOS 409 queue refusal.\n * HISTORICAL CHANGELOG: v1.9.0-CANDIDATE-ACCESS-WORKFLOW surfaces real source-owned candidate access request, independent enrollment and absent activation email proof; lets authorized HR request onboarding work without representing the request as a sent email, and retains all consent/queue gates.\n * HISTORICAL CHANGELOG: v1.8.0-SEMANTIC-DETAIL-COLOURS applies independently computed semantic foreground colour to the actionable candidate instruction and each distinct consent/dispatch/delivery evidence statement; avoids neutralizing pending state inside details.
 * HISTORICAL CHANGELOG: v1.7.0-STATUS-TEXT-FIRST replaces routine status banners with high-contrast inline semantic text, exposes blocked queue reason and retains authorized actions and EOS evidence boundaries.
 * HISTORICAL CHANGELOG: v1.6.0-CONSENT-READY-QUEUE-GATE independently reads current EOS candidate opt-in and approved enrollment before offering Queue; errors fail closed and the UI tells HR which candidate-owned step is outstanding without creating consent or delivery.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST compresses invitation into one focused operational row, makes source status small and readable, replaces oversized CTA with compact 36px action, shortens consent error without changing its meaning, and retains independent delivery verification and accessible alert.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST recognizes source-owned IN_FLIGHT as purple progress, never delivery; missing consent/enrollment still cannot be bypassed.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST makes independently verified queued/dispatch pending a purple progress state rather than repeating the amber unqueued warning, explains explicit candidate consent and enrollment prerequisites, and never asserts invitation delivery before provider proof.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST scopes explicit white-on-navy queue action and dark-on-pale disabled styling against global CSS overrides without changing consent, authorization or delivery semantics.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST reserves green for verified recipient delivery/response, amber for not queued or pending dispatch and red for denied/failed/reconciliation states; gives the real source-owned queue command prominent accessible contrast.
 * CHANGELOG: v1.9.1-ACCESS-ACTION-SEMANTIC-CONTRAST replaces old pale-amber invitation statuses with readable source-truth purple pending and green verified, plus a concise operator next action; keeps consent and provider readback boundaries.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-CONSENT-GATED-QUEUE enables opt-in checked
 *            invitation intent, exact readback, distinct unproven/pending statuses.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant email, token, meeting secret or identity.
 * TENANT BOUNDARY: Exact principal/session/candidate/current interview revision.
 * AUTHORITY BOUNDARY: Client never grants consent; only independently enrolled
 *                     candidate may consent; provider send remains separate.
 * FINANCIAL AUTHORITY BOUNDARY: No offer funding or monetary execution.
 */
import React,{useEffect,useRef,useState} from 'react';
import HrCandidateEnrollment from './HrCandidateEnrollment.jsx';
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
  const [access,setAccess]=useState(null);
  const [enrollment,setEnrollment]=useState(null);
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
    const [gate,portalAccess,canonicalEnrollment]=await Promise.all([
      row.status==='NOT_QUEUED'
        ? hrService.getHiringInterviewInvitationReadiness(
            candidateId,interview.interview_id,tenantId,
          ) : Promise.resolve(null),
      hrService.getHiringCandidatePortalAccess(
        candidateId,interview.interview_id,tenantId,
      ),
      row.status==='NOT_QUEUED' ? hrService.getHiringCandidateEnrollment(candidateId,tenantId) : null,
    ]);
    if(generation!==fence.current)return;
    if(row.interview_revision!==interview.revision
      || (gate && gate.interview_revision!==interview.revision)
      || portalAccess.interview_revision!==interview.revision){
      setState('UNAVAILABLE');
      setMessage('Interview has changed. Refresh the appointment.');
      return;
    }
    setSource(row);
    setReadiness(gate);
    setAccess(portalAccess);
    setEnrollment(canonicalEnrollment);
    setState('VERIFIED');
  };

  useEffect(()=>{
    const generation=++fence.current;
    setSource(null);setReadiness(null);setAccess(null);setEnrollment(null);setState('PENDING');setMessage('');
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
        if(status===409) setReadiness(null);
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

  const requestAccess=async()=>{
    if(busy||state!=='VERIFIED'||!access?.can_request||
      principalId!==interview.created_by_principal_id)return;
    const generation=fence.current;
    setBusy(true);setMessage('');
    try{
      const receipt=await hrService.requestHiringCandidatePortalAccess(
        candidateId,interview.interview_id,tenantId,crypto.randomUUID(),
      );
      if(generation!==fence.current)return;
      const stored=await hrService.getHiringCandidatePortalAccess(
        candidateId,interview.interview_id,tenantId,
      );
      if(generation!==fence.current)return;
      if(stored.interview_revision!==interview.revision
        ||stored.request_status!=='REQUESTED'
        ||stored.request_id!==receipt?.request_id){
        throw new Error('Candidate access request source readback was not verified.');
      }
      setAccess(stored);
    }catch(error){
      if(generation!==fence.current)return;
      setMessage(error?.response?.status===403
        ? 'EOS denied this operator authority to request candidate access.'
        : 'Candidate access request was not independently verified. Refresh the current source.');
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  const verified=state==='VERIFIED';
  const notQueued=verified&&source?.status==='NOT_QUEUED';
  const consentMissing=notQueued&&readiness?.status==='CANDIDATE_CONSENT_REQUIRED';
  const consentStale=notQueued&&readiness?.status==='CANDIDATE_CONSENT_STALE';
  const enrollmentMissing=notQueued&&readiness?.status==='CANDIDATE_ENROLLMENT_REQUIRED';
  const previousInvitationStale=notQueued&&source?.stale_previous_invitation===true;
  const accessStale=notQueued&&access?.request_status==='STALE';
  const ready=notQueued&&readiness?.status==='READY'&&readiness?.can_queue===true;
  const portalMissing=notQueued&&access?.enrollment_status!=='ENROLLED';
  const accessRequested=portalMissing&&access?.request_status==='REQUESTED';
  const progress=verified&&['QUEUED','IN_FLIGHT','PROVIDER_ACCEPTED'].includes(source?.status);
  const completed=verified&&['RECIPIENT_DELIVERED','CANDIDATE_CONFIRMED'].includes(source?.status);
  const errorState=state==='DENIED'||state==='UNAVAILABLE'||(verified&&
    ['DELIVERY_FAILED','RECONCILIATION_REQUIRED','CANCELLED','CANDIDATE_DECLINED'].includes(source?.status));
  const tone=errorState?'danger':completed||ready?'success':progress?'progress':'attention';
  const colors={
    danger:'var(--wilsy-status-danger-text, #991b1b)',
    success:'var(--wilsy-status-success-text, #166534)',
    progress:'var(--wilsy-status-progress-text, #6b21a8)',
    attention:'var(--wilsy-status-attention-text, #92400e)',
    neutral:'var(--wilsy-status-neutral-text, #334155)',
  };
  const label=state==='PENDING'?'Checking invitation source…'
    :state==='DENIED'?'Invitation access denied'
    :state==='UNAVAILABLE'?'Invitation source unavailable'
    :portalMissing?'Candidate portal access required'
    :consentStale?'Candidate consent renewal required'
    :consentMissing?'Candidate consent required'
    :enrollmentMissing?'Candidate enrollment required'
    :ready?'Contact consent verified'
    :notQueued?'Invitation not ready'
    :source?.status==='QUEUED'?'Queued — dispatch pending'
    :source?.status==='IN_FLIGHT'?'Dispatch in progress — delivery pending'
    :source?.status==='PROVIDER_ACCEPTED'?'Provider accepted — delivery pending'
    :source?.status==='RECIPIENT_DELIVERED'?'Delivered — candidate response pending'
    :source?.status==='CANDIDATE_CONFIRMED'?'Candidate response verified'
    :stateText[source?.status]?.[0]||'Invitation status unavailable';
  const reason=previousInvitationStale
    ? 'The previous invitation belongs to interview revision '+source.stale_interview_revision+' and is not current.'
    :portalMissing
      ? accessRequested ? '' : accessStale
        ? 'The previous portal-access request belongs to an older interview revision. Request a new current-revision setup.'
        : 'Request portal access setup to begin candidate enrollment.'
    :consentStale
      ? 'Previous consent is bound to the superseded applicant profile. The candidate must complete current identity enrollment and opt in again.'
    :consentMissing
      ? 'Candidate must opt in through their verified portal access.'
    :enrollmentMissing?'Candidate identity needs independent enrollment approval.'
    :ready&&principalId!==interview.created_by_principal_id
      ? 'Only the authorized interview creator may queue.'
    :notQueued&&!ready?'Current invitation prerequisites cannot be verified in EOS.'
    :source?.status==='QUEUED'?'Dispatch and delivery have not been verified.'
    :source?.status==='IN_FLIGHT'?'Recipient delivery is not verified.'
    :source?.status==='PROVIDER_ACCEPTED'?'Provider acceptance is not delivery.'
    :source?.status==='RECIPIENT_DELIVERED'?'Candidate RSVP remains separate.'
    :source?.status==='DELIVERY_FAILED'?'Review provider failure and authorized recovery.'
    :'';
  const blockedConsent=message.includes('Candidate contact consent has not been independently verified');
  const blockedEnrollment=message.includes('Current candidate portal enrollment is not independently approved');
  const messageTone=message.startsWith('Invitation queued and independently verified')
    ?'progress':blockedConsent||blockedEnrollment?'attention':'danger';
  const visibleMessage=blockedConsent?'Candidate contact consent missing; candidate must opt in independently.'
    :blockedEnrollment?'Candidate enrollment approval required.':message;
  const showQueue=notQueued;
  const evidenceConsent=consentStale
    ? 'Previous candidate consent is stale because its identity binding references the superseded applicant profile.'
    :consentMissing||enrollmentMissing
      ? 'Candidate consent or enrollment remains outstanding.'
      : ready?'Candidate contact consent and enrollment verified in EOS.'
      : 'Candidate consent is not inferred from the scheduled interview.';
  const evidenceConsentTone=ready?'success':consentStale||consentMissing||enrollmentMissing?'attention':'neutral';
  return <section aria-label="Candidate interview invitation status"
    data-wilsy-interview-invitation-tone={tone}
    style={{gridColumn:'1 / -1',display:'grid',gap:7,padding:'9px 0',
      borderTop:'1px solid #cbd5e1',color:'#153654'}}>
    <style>{`
      [data-wilsy-interview-invitation-tone] button.wilsyInterviewQueueAction:not(:disabled) {
        background:#174078 !important;color:#ffffff !important;
        -webkit-text-fill-color:#ffffff !important;
        border:2px solid #174078 !important;opacity:1 !important;
      }
      [data-wilsy-interview-invitation-tone] button.wilsyInterviewQueueAction:disabled {
        background:#e2e8f0 !important;color:#334155 !important;
        -webkit-text-fill-color:#334155 !important;
        border:2px solid #94a3b8 !important;opacity:1 !important;
        cursor:not-allowed !important;
      }
    `}</style>
    
    <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',
      gap:8,flexWrap:'wrap'}}>
      <strong style={{fontSize:13,color:'#153654',WebkitTextFillColor:'#153654'}}>
        Candidate invitation
      </strong>
      <span role="status" aria-label="Current invitation source status"
        data-wilsy-status-family={tone}
        style={{fontSize:12,fontWeight:750,color:colors[tone],
          WebkitTextFillColor:colors[tone]}}>
        {label}
      </span>
    </div>
    {reason&&<p role="status" data-wilsy-status-family={errorState?'danger':progress?'progress':completed?'success':'attention'} style={{fontSize:12,lineHeight:1.5,margin:0,
      color:colors[errorState?'danger':progress?'progress':completed?'success':'attention'],
      WebkitTextFillColor:colors[errorState?'danger':progress?'progress':completed?'success':'attention']}}>
      {reason}
    </p>}
    {notQueued&&access&&<div aria-label="Candidate portal onboarding status"
      style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
      <span data-wilsy-status-family={accessRequested||!portalMissing?'success':'attention'}
        style={{fontSize:12,fontWeight:700,
          color:accessRequested||!portalMissing?colors.success:colors.attention,
          WebkitTextFillColor:accessRequested||!portalMissing?colors.success:colors.attention}}>
        {access.enrollment_status==='ENROLLED'?'Candidate enrollment verified'
          :access.request_status==='REQUESTED'?'Portal access setup requested'
          :accessStale?'Previous portal access request is stale'
          :'Candidate portal access not established'}
      </span>
      <span data-wilsy-status-family="attention"
        style={{fontSize:12,color:colors.attention,WebkitTextFillColor:colors.attention}}>
        Activation email not verified
      </span>
      {portalMissing&&access.can_request&&<button type="button"
        className="wilsyInterviewQueueAction"
        style={{...action,minHeight:36}}
        disabled={busy||principalId!==interview.created_by_principal_id}
        onClick={()=>void requestAccess()}>
        {busy?'Requesting…':'Request portal access setup'}
      </button>}
    </div>}
    {notQueued&&enrollment&&(accessRequested||enrollment.revision>0)&&
      <HrCandidateEnrollment key={JSON.stringify([scopeKey,candidateId,interview.revision,enrollment.step,enrollment.revision])}
        initial={enrollment} tenantId={tenantId} candidateId={candidateId} onChanged={load}/>}

    <div style={{display:'flex',alignItems:'center',flexWrap:'wrap',gap:8}}>
      {showQueue&&!portalMissing&&<button type="button" className="wilsyInterviewQueueAction"
        style={{...action,minHeight:36,fontSize:12}}
        disabled={busy||!canQueue||state!=='VERIFIED'}
        aria-label={canQueue?'Queue invitation':'Queue invitation unavailable: '+(reason||'EOS prerequisites not verified')}
        onClick={()=>void queue()}>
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

    </div>
    {visibleMessage&&<p data-wilsy-status-family={messageTone} role={state==='DENIED'||state==='UNAVAILABLE'?'alert':'status'}
      style={{fontSize:12,lineHeight:1.5,fontWeight:650,margin:0,
        color:colors[messageTone],WebkitTextFillColor:colors[messageTone]}}>
      {visibleMessage}
    </p>}
    <details style={{fontSize:12,color:colors.neutral,WebkitTextFillColor:colors.neutral}}>
      <summary style={{cursor:'pointer',fontWeight:650,color:colors.neutral,
        WebkitTextFillColor:colors.neutral}}>Consent and delivery evidence</summary>
      <div style={{display:'grid',gap:5,marginTop:6}}>
        <span data-wilsy-status-family={evidenceConsentTone}
          style={{fontWeight:650,color:colors[evidenceConsentTone],
            WebkitTextFillColor:colors[evidenceConsentTone]}}>
          {evidenceConsent}
        </span>
        <span data-wilsy-status-family="progress"
          style={{color:colors.progress,WebkitTextFillColor:colors.progress}}>
          Queued and provider accepted are transport progress, not confirmed delivery.
        </span>
        <span data-wilsy-status-family="neutral"
          style={{color:colors.neutral,WebkitTextFillColor:colors.neutral}}>
          Delivery and candidate response require independent EOS receipts.
        </span>
      </div>
    </details>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewInvitationStatus.jsx
 * VERSION: v1.12.0-STALE-IDENTITY-REVISION-DISCLOSURE
 * AUTHORITY BOUNDARY: Candidate consent and provider outcomes source-owned only.
 * TENANT POSTURE: Exact candidate, revision and current operator readback.
 * FAIL-CLOSED POSTURE: No sent/delivered/confirmed claim from QUEUED state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
