/**
 * TITLE: WILSY OS Authenticated Candidate Interview Portal
 * VERSION: v1.1.1-CANDIDATE-CONSENT-CTA-CONTRAST
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Present verified candidate enrollment, interview notice consent,
 *          current interview invitations and exact identity-bound RSVP actions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCandidateInterviewPortal.jsx
 * COLLABORATION / OWNERSHIP: App authenticated candidate route and EOS
 *                           separately enrolled candidate-only session.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.1.1-CANDIDATE-CONSENT-CTA-CONTRAST secures white-on-navy candidate opt-in action and dark-on-pale disabled state against legacy global brand overrides without implying consent.
 * CHANGELOG: v1.1.1-CANDIDATE-CONSENT-CTA-CONTRAST requires deliberately checked interview contact disclosure, no prechecked agreement, and keeps governed candidate-only EOS readback and withdrawal.
 * CHANGELOG: v1.1.1-CANDIDATE-CONSENT-CTA-CONTRAST enables explicit
 *            candidate-owned contact opt-in/withdrawal, scheduled interview
 *            inbox and source-confirmed response without HR proxy authority.
 * COMPLIANCE: AGENTS.md; POPIA sections 11,13,19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No client-supplied principal/subject, no contact
 *                            PII, identity document or invitation bearer token.
 * TENANT BOUNDARY: Exact authenticated tenant and current global candidate.
 * AUTHORITY BOUNDARY: Every command passes independent enrollment and identity
 *                     revalidation in EOS, not a browser role label.
 * FINANCIAL AUTHORITY BOUNDARY: No offer, compensation or employment action.
 */
import React,{useEffect,useRef,useState} from 'react';
import api from '../../services/api';

const button = {
  minHeight:42,padding:'9px 12px',border:'1px solid #afc2d8',
  background:'#fff',borderRadius:8,color:'#173c70',fontWeight:750,fontSize:13,
};
const statusInk={
  OPTED_IN:'#166534',WITHDRAWN:'#991b1b',NOT_GRANTED:'#92400e',NOT_RECORDED:'#92400e',
  QUEUED:'#92400e',IN_FLIGHT:'#92400e',PROVIDER_ACCEPTED:'#92400e',
  RECIPIENT_DELIVERED:'#166534',CANDIDATE_CONFIRMED:'#166534',
  CANDIDATE_DECLINED:'#991b1b',DELIVERY_FAILED:'#991b1b',
  RECONCILIATION_REQUIRED:'#991b1b',
};
const statusCopy={
  OPTED_IN:'Interview notice consent active',
  WITHDRAWN:'Interview notices withdrawn',
  NOT_GRANTED:'Interview notice consent not yet granted',
  NOT_RECORDED:'Interview contact consent is required',
  QUEUED:'Notice queued — not sent',
  IN_FLIGHT:'Delivery worker preparing notice',
  PROVIDER_ACCEPTED:'Provider accepted — delivery unverified',
  RECIPIENT_DELIVERED:'Recipient mail server accepted notice',
  CANDIDATE_CONFIRMED:'Your attendance is confirmed',
  CANDIDATE_DECLINED:'You declined the invitation',
  DELIVERY_FAILED:'Delivery failed',
  RECONCILIATION_REQUIRED:'Delivery outcome requires review',
};

/**
 * @description Authenticated candidate task-first interview consent and RSVP.
 * @param {{tenantId:string,principalId:string,scopeKey:string}} props - Current
 *   EOS session identifiers; backend independently verifies every action.
 * @returns {React.ReactElement} Candidate source-backed interview workbench.
 */
export default function HrCandidateInterviewPortal({tenantId,principalId,scopeKey}) {
  const [enrollments,setEnrollments]=useState([]);
  const [consents,setConsents]=useState({});
  const [consentAcknowledged,setConsentAcknowledged]=useState({});
  const [inboxes,setInboxes]=useState({});
  const [state,setState]=useState('PENDING');
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  const fence=useRef(0);
  const keys=useRef({});

  const headers={'X-Tenant-ID':tenantId};
  const load=async()=>{
    if(!tenantId||!principalId||!scopeKey)return;
    const generation=fence.current;
    setState('PENDING');setMessage('');
    try{
      const page=(await api.get('/hr/hiring/candidate-portal/interviews/my',{headers})).data;
      if(!page || page.tenant_id!==tenantId || !Array.isArray(page.items)
        || page.items.some(row=>typeof row.candidate_id!=='string')){
        throw new Error('Candidate enrollment source invalid.');
      }
      const data=await Promise.all(page.items.map(async({candidate_id})=>{
        const encoded=encodeURIComponent(candidate_id);
        const [consent,inbox]=await Promise.all([
          api.get(`/hr/hiring/candidate-portal/interviews/candidates/${encoded}/contact-consent`,{headers}),
          api.get(`/hr/hiring/candidate-portal/interviews/candidates/${encoded}/invitations`,{headers}),
        ]);
        if(consent.data?.candidate_id!==candidate_id
          || inbox.data?.candidate_id!==candidate_id
          || inbox.data?.tenant_id!==tenantId
          || !Array.isArray(inbox.data?.items)){
          throw new Error('Candidate interview source scope invalid.');
        }
        return {candidate_id,consent:consent.data,inbox:inbox.data};
      }));
      if(generation!==fence.current)return;
      setEnrollments(page.items);
      setConsents(Object.fromEntries(data.map(row=>[row.candidate_id,row.consent])));
      setInboxes(Object.fromEntries(data.map(row=>[row.candidate_id,row.inbox.items])));
      setState('VERIFIED');
    }catch(error){
      if(generation!==fence.current)return;
      setState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
      setEnrollments([]);setInboxes({});setConsents({});
      setMessage(error?.response?.status===403
        ?'Current candidate access has not been admitted.'
        :'Candidate interview sources could not be verified.');
    }
  };

  useEffect(()=>{
    fence.current+=1;
    setEnrollments([]);setConsents({});setInboxes({});
    setConsentAcknowledged({});
    keys.current={};
    void load();
    return ()=>{fence.current+=1;};
  },[tenantId,principalId,scopeKey]);

  const changeConsent=async(candidateId,granted)=>{
    if(state!=='VERIFIED'||busy)return;
    if(granted&&!consentAcknowledged[candidateId]){
      setMessage('Read the interview contact notice and actively agree before saving.');
      return;
    }
    const generation=fence.current;
    setBusy(true);setMessage('');
    const url=`/hr/hiring/candidate-portal/interviews/candidates/${encodeURIComponent(candidateId)}/contact-consent`;
    const previous=consents[candidateId];
    const k='consent:'+candidateId;
    if(!keys.current[k])keys.current[k]=crypto.randomUUID();
    try{
      const receipt=(await api.post(url,{
        consent:granted,expected_revision:previous?.revision??null,
      },{headers:{...headers,'Idempotency-Key':keys.current[k]}})).data;
      if(generation!==fence.current)return;
      const source=(await api.get(url,{headers})).data;
      if(generation!==fence.current)return;
      if(source.candidate_id!==candidateId
        || source.status!==(granted?'OPTED_IN':'WITHDRAWN')
        || source.revision!==receipt?.revision
        || source.consent_reference!==receipt?.consent_reference)
        throw new Error('Interview consent did not pass EOS source readback.');
      setConsents(prior=>({...prior,[candidateId]:source}));
      setConsentAcknowledged(previous=>({...previous,[candidateId]:false}));
      keys.current[k]=null;
      setMessage('Your interview contact preference was verified in EOS.');
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message||'Consent could not be verified.',
      );
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  const respond=async(candidateId,record,confirmed)=>{
    if(state!=='VERIFIED'||busy||record.invitation_status!=='RECIPIENT_DELIVERED')return;
    const generation=fence.current;
    setBusy(true);setMessage('');
    const url=`/hr/hiring/candidate-portal/interviews/candidates/${encodeURIComponent(candidateId)}/invitations/${encodeURIComponent(record.invitation_id)}/response`;
    const k='rsvp:'+candidateId+':'+record.invitation_id;
    if(!keys.current[k])keys.current[k]=crypto.randomUUID();
    try{
      const receipt=(await api.post(url,{
        expected_invitation_revision:record.invitation_revision,confirmed,
      },{headers:{...headers,'Idempotency-Key':keys.current[k]}})).data;
      if(generation!==fence.current)return;
      const inbox=(await api.get(
        `/hr/hiring/candidate-portal/interviews/candidates/${encodeURIComponent(candidateId)}/invitations`,
        {headers},
      )).data;
      if(generation!==fence.current)return;
      const stored=inbox?.items?.find(row=>row.invitation_id===record.invitation_id
        && row.invitation_status===(confirmed?'CANDIDATE_CONFIRMED':'CANDIDATE_DECLINED')
        && row.invitation_revision===receipt?.revision);
      if(inbox.tenant_id!==tenantId||!stored)
        throw new Error('Your invitation response did not pass source readback.');
      setInboxes(prev=>({...prev,[candidateId]:inbox.items}));
      keys.current[k]=null;
      setMessage('Your interview response was verified by EOS.');
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message||'Response not verified.',
      );
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  return <main data-wilsy-candidate-consent="true"
    style={{maxWidth:980,margin:'30px auto',padding:'0 20px',display:'grid',gap:16}}>
    <style>{`
      [data-wilsy-candidate-consent] button.wilsyCandidateConsentPrimary:not(:disabled) {
        background:#174078 !important;color:#ffffff !important;
        -webkit-text-fill-color:#ffffff !important;border:2px solid #174078 !important;
      }
      [data-wilsy-candidate-consent] button.wilsyCandidateConsentPrimary:disabled {
        background:#e2e8f0 !important;color:#334155 !important;
        -webkit-text-fill-color:#334155 !important;border:1px solid #94a3b8 !important;
      }
    `}</style>
    <header style={{display:'flex',alignItems:'center',justifyContent:'space-between',
      gap:12,flexWrap:'wrap'}}>
      <div>
        <h1 style={{fontSize:25,fontWeight:800,color:'#102e50'}}>My interviews</h1>
        <p style={{fontSize:13,color:'#4d637e'}}>Consent, upcoming invitations and your own response.</p>
      </div>
      <button type="button" style={button} disabled={busy} onClick={()=>void load()}>
        Refresh source
      </button>
    </header>
    {state==='PENDING'&&<p role="status" style={{color:'#526780'}}>Verifying candidate enrollment and invitations…</p>}
    {state==='DENIED'&&<p role="alert" style={{color:'#991b1b'}}>Candidate session not admitted.</p>}
    {state==='UNAVAILABLE'&&<p role="alert" style={{color:'#991b1b'}}>Candidate interview source unavailable.</p>}
    {message&&<p role="status" style={{padding:10,color:'#153958',background:'#e8f0f9',
      borderRadius:8}}>{message}</p>}
    {state==='VERIFIED'&&enrollments.length===0&&
      <p role="status" style={{color:'#92400e'}}>No active interview candidate enrollment is assigned to this session.</p>}
    {state==='VERIFIED'&&enrollments.map(row=>{
      const candidateId=row.candidate_id;
      const consent=consents[candidateId];
      const records=inboxes[candidateId]||[];
      return <section key={candidateId} style={{background:'#fff',border:'1px solid #cbd9e8',
        borderRadius:12,padding:18,display:'grid',gap:13}}>
        <h2 style={{color:'#143554',fontWeight:800,fontSize:16}}>Application {candidateId}</h2>
        <div aria-label="Interview contact consent"
          style={{borderLeft:'4px solid '+(consent?.status==='OPTED_IN'?'#15803d':'#a16207'),
            borderRadius:6,padding:'10px 12px',background:'#f8fafc',
            display:'grid',gap:9}}>
          <strong style={{fontSize:13,fontWeight:750,
            color:statusInk[consent?.status]||'#92400e',
            WebkitTextFillColor:statusInk[consent?.status]||'#92400e'}}>
            {statusCopy[consent?.status]||'Consent verification required'}
          </strong>
          {consent?.status!=='OPTED_IN'&&<>
            <p style={{fontSize:13,lineHeight:1.5,margin:0,color:'#173654'}}>
              I agree that this employer may use my existing application contact
              details to send interview scheduling notices for this application.
              This is separate from offer acceptance, employment and marketing
              consent. I can withdraw my preference here.
            </p>
            <label style={{display:'flex',gap:9,alignItems:'flex-start',
              fontSize:13,fontWeight:650,color:'#173654'}}>
              <input type="checkbox" aria-label="I agree to interview scheduling contact"
                checked={Boolean(consentAcknowledged[candidateId])}
                onChange={event=>setConsentAcknowledged(previous=>({
                  ...previous,[candidateId]:event.target.checked,
                }))}
                style={{width:18,height:18,marginTop:1,flexShrink:0}}/>
              I have read this notice and agree to receive interview scheduling contact.
            </label>
            <div>
              <button className="wilsyCandidateConsentPrimary"
                style={{...button,background:'#174078',color:'#fff',
                WebkitTextFillColor:'#fff',minHeight:38,padding:'7px 12px'}}
                type="button" disabled={busy||!consentAcknowledged[candidateId]}
                onClick={()=>void changeConsent(candidateId,true)}>
                Save my interview contact consent
              </button>
            </div>
          </>}
          {consent?.status==='OPTED_IN'&&
            <div>
              <button style={{...button,minHeight:36}} type="button"
                disabled={busy} onClick={()=>void changeConsent(candidateId,false)}>
                Withdraw interview contact consent
              </button>
            </div>}
        </div>
        <h3 style={{fontSize:14,fontWeight:800,color:'#173654'}}>Interview invitations</h3>
        {records.length===0&&<p style={{fontSize:12,color:'#536782'}}>No current invitations have been issued to this application.</p>}
        {records.map(item=><article key={item.invitation_id}
          style={{border:'1px solid #d0ddeb',borderRadius:8,padding:12,
            display:'grid',gap:8}}>
          <strong style={{color:'#143554',fontSize:13}}>
            {item.booking?.interview_type||'Interview'} · {item.booking?.channel||'Scheduled'}
          </strong>
          <p style={{color:'#516981',fontSize:12}}>
            {item.booking?.starts_at ? new Date(item.booking.starts_at).toLocaleString():'Time unverified'}
            {item.booking?.location_reference ? ' · '+item.booking.location_reference : ''}
          </p>
          <p style={{color:statusInk[item.invitation_status]||'#92400e',
            fontSize:12,fontWeight:750}}>
            {statusCopy[item.invitation_status]||'Invitation source requires verification'}
          </p>
          {item.invitation_status==='RECIPIENT_DELIVERED'&&
            <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
              <button type="button" style={{...button,background:'#173c70',color:'#fff'}}
                disabled={busy} onClick={()=>void respond(candidateId,item,true)}>
                Confirm attendance
              </button>
              <button type="button" style={button} disabled={busy}
                onClick={()=>void respond(candidateId,item,false)}>
                Decline interview
              </button>
            </div>}
        </article>)}
      </section>;
    })}
    <p style={{fontSize:11,color:'#526982'}}>Your notice consent is separate from
      interview attendance, offer acceptance and employment admission. Delivery
      evidence is reported only when independently verified.</p>
  </main>;
}

/* ARTIFACT: client/src/components/hr/HrCandidateInterviewPortal.jsx
 * VERSION: v1.1.1-CANDIDATE-CONSENT-CTA-CONTRAST
 * AUTHORITY BOUNDARY: Independently enrolled candidate session only.
 * TENANT POSTURE: Authenticated exact candidate and source-owned enrollment.
 * FAIL-CLOSED POSTURE: No inferred delivery, consent or employment admission.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
