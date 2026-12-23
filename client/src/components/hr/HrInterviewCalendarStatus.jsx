/**
 * TITLE: WILSY OS Interview Calendar Provider Status
 * VERSION: v1.3.0-CALENDAR-STATUS-SEMANTIC-FOREGROUND
 * CHANGELOG: v1.3.0-CALENDAR-STATUS-SEMANTIC-FOREGROUND labels pending, unavailable, denied and neutral calendar copy with the shared semantic status families so the parent scheduler's legacy !important text rules cannot erase the status colours.
 * CHANGELOG: v1.1.2-QUEUED-RECEIPT-PERSISTENCE keeps the successful EOS queue receipt visible after the exact job readback suppresses duplicate queue controls.\n * CHANGELOG: v1.2.0-HR21-EXPLICIT-GOOGLE-EVENT-QUEUE discovers the signed-in principal's active Google consent, exposes one explicit idempotent event queue action only for the assigned interviewer and exact SCHEDULED revision, and displays queued receipt separately from provider verification.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Present current exact-interview EOS calendar execution custody.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewCalendarStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and hrService; Python EOS owns every source.
 * CERTIFICATION OR UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.1.1-HR-EVENT-EXCEPTION-PRIORITY prevents an earlier verified event from hiding a newer or coexisting reconciliation/error state: red exception has precedence over green verified.
 * CHANGELOG: v1.1.1-HR-EVENT-EXCEPTION-PRIORITY differentiates verified calendar events (green), missing/pending provider evidence (amber) and source errors/uncertain events (red) without equating any event with candidate invitation or RSVP.
 * CHANGELOG: v1.1.1-HR-EVENT-EXCEPTION-PRIORITY refuses a false-empty provider result if a calendar job references a newer interview revision than the displayed source.
 * HISTORICAL CHANGELOG: v1.0.0-HR21-VERIFIED-EVENT-WORKLIST creates bounded, accessible exact-source calendar event readback and retry.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No credentials, event URLs, emails, candidate PII or invitation claims.
 * TENANT BOUNDARY: Session fence and exact tenant/candidate/interview source IDs.
 * AUTHORITY BOUNDARY: Existing EOS read IAM; provider verification is not candidate RSVP.
 * FINANCIAL AUTHORITY BOUNDARY: No financial authority.
 */
import React, {useCallback,useEffect,useRef,useState} from 'react';
import {getHiringInterviewCalendarEvents,listHiringCalendarConnections,queueHiringInterviewCalendarEvent} from '../../services/hrService';

const palette = {
  QUEUED:{bg:'#ede9fe',ink:'#5b21b6',label:'Awaiting provider sync'},
  IN_FLIGHT:{bg:'#dbeafe',ink:'#1e40af',label:'Provider sync in progress'},
  PROVIDER_VERIFIED:{bg:'#dcfce7',ink:'#166534',label:'Calendar event verified'},
  UNCERTAIN:{bg:'#fee2e2',ink:'#991b1b',label:'Provider reconciliation required'},
};
export default function HrInterviewCalendarStatus({tenantId,candidateId,principalId,scopeKey,interview}) {
  const [state,setState]=useState({status:'PENDING',items:[],hasMore:false});
  const [connections,setConnections]=useState({status:'PENDING',items:[]});
  const [selectedConnection,setSelectedConnection]=useState('');
  const [queueState,setQueueState]=useState({status:'IDLE',message:''});
  const fence=useRef(0);
  const connectionFence=useRef(0);
  const queueFence=useRef(0);
  const interviewId=interview?.interview_id;
  const revision=interview?.revision;
  const readConnections=useCallback(async()=>{
    const generation=++connectionFence.current;
    try {
      const page=await listHiringCalendarConnections(tenantId,principalId);
      if(generation!==connectionFence.current)return;
      const active=page.items.filter(row=>row.status==='ACTIVE'&&row.provider==='GOOGLE');
      setConnections({status:'VERIFIED',items:active});
      setSelectedConnection(current=>active.some(row=>row.connection_id===current)
        ? current : active.length===1 ? active[0].connection_id : '');
    } catch(error) {
      if(generation===connectionFence.current)
        setConnections({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',items:[]});
    }
  },[tenantId,principalId]);
  const read=useCallback(async () => {
    const generation=++fence.current;
    setState({status:'PENDING',items:[],hasMore:false});
    try {
      const page=await getHiringInterviewCalendarEvents(candidateId,interviewId,tenantId);
      if(generation===fence.current) setState(
        page.items.some(item=>item.interview_revision>revision)
          ? {status:'STALE',items:[],hasMore:false}
          : {status:'VERIFIED',items:page.items,hasMore:page.has_more},
      );
    } catch(error) {
      if(generation===fence.current) setState({
        status:error?.response?.status===403?'DENIED':'UNAVAILABLE',items:[],hasMore:false,
      });
    }
  },[tenantId,candidateId,interviewId,revision,scopeKey]);
  useEffect(()=>{
    if(tenantId&&candidateId&&scopeKey&&/^IVS-[A-F0-9]{32}$/.test(interviewId||'')) {
      read();
    }
    return ()=>{fence.current+=1;};
  },[read,tenantId,candidateId,scopeKey,interviewId]);
  useEffect(()=>{if(tenantId&&principalId)readConnections();return ()=>{connectionFence.current+=1;queueFence.current+=1;};},[readConnections,tenantId,principalId,scopeKey,interviewId,revision]);
  const providerVerified=state.status==='VERIFIED'
    && state.items.some(item=>item.status==='PROVIDER_VERIFIED');
  const calendarException=['DENIED','UNAVAILABLE','STALE'].includes(state.status)
    || state.items.some(item=>item.status==='UNCERTAIN');
  const currentRevisionJob=state.items.some(item=>item.interview_revision===revision);
  const selected=connections.items.find(row=>row.connection_id===selectedConnection);
  const assignedInterviewer=Array.isArray(interview?.booking?.panel_principal_ids)
    && interview.booking.panel_principal_ids.includes(principalId);
  const queueEligible=interview?.status==='SCHEDULED'&&assignedInterviewer;
  const queue=async()=>{
    if(!selected||!queueEligible||queueState.status==='PENDING'||currentRevisionJob)return;
    const generation=++queueFence.current;
    setQueueState({status:'PENDING',message:''});
    const key='hr21-'+String(interviewId||'').replace(/[^A-F0-9]/g,'')+'-'+String(revision);
    try {
      const receipt=await queueHiringInterviewCalendarEvent(candidateId,interviewId,revision,selected,tenantId,key);
      if(generation!==queueFence.current)return;
      setState(current=>({status:'VERIFIED',items:[receipt,...current.items.filter(item=>item.job_id!==receipt.job_id)],hasMore:current.hasMore}));
      setQueueState({status:'QUEUED',message:'Google Calendar event request accepted by EOS. Provider creation is pending worker execution and exact event readback.'});
    } catch(error) {
      if(generation!==queueFence.current)return;
      const detail=error?.response?.data?.detail;
      const safe=typeof detail==='string'&&/^[A-Z0-9_]{3,100}$/.test(detail)?detail:'CALENDAR_EVENT_QUEUE_NOT_CONFIRMED';
      setQueueState({status:'ERROR',message:safe==='CALENDAR_CONNECTION_NOT_CURRENT'
        ? 'Your Google Calendar connection changed. Refresh connections before retrying.'
        : safe==='CALENDAR_INTERVIEWER_NOT_ASSIGNED'
          ? 'Only an assigned interviewer with a verified own Google Calendar connection can queue this event.'
          : safe==='CALENDAR_INTERVIEW_SOURCE_NOT_CURRENT'
            ? 'The interview revision changed. Refresh the interview before queueing a calendar event.'
            : 'EOS did not confirm the Google Calendar event request ('+safe+'). No provider event is claimed.'});
    }
  };
  const calendarTone=calendarException
    ? {bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
    : providerVerified
      ? {bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
      : {bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  return <section aria-label="Calendar provider verification"
    data-wilsy-calendar-tone={calendarException?'exception':providerVerified?'verified':'pending'}
    style={{marginTop:10,border:'1px solid '+calendarTone.border,
      background:calendarTone.bg,color:calendarTone.ink,
      WebkitTextFillColor:calendarTone.ink,borderRadius:9,padding:12,
      display:'grid',gap:8}}>
    <div style={{display:'flex',alignItems:'center',gap:8,justifyContent:'space-between',flexWrap:'wrap'}}>
      <strong style={{fontSize:14,color:calendarTone.ink,WebkitTextFillColor:calendarTone.ink}}>
        {calendarException?'Calendar synchronization needs attention'
          :providerVerified?'Calendar provider event verified'
          :'Calendar event not yet verified'}
      </strong>
      <button type="button" onClick={read} disabled={state.status==='PENDING'}
        style={{background:'#fff',color:'#173c70',border:'1px solid #9eb4cd',
          borderRadius:7,padding:'7px 11px',minHeight:36,fontSize:12,fontWeight:750}}>
        {state.status==='PENDING'?'Verifying…':'Refresh calendar status'}
      </button>
    </div>
    {state.status==='DENIED' ? <p role="alert" data-wilsy-status-family="danger" style={{color:'#991b1b',fontSize:13}}>
      Calendar source access denied by EOS for this operating capacity.</p>
    : state.status==='UNAVAILABLE' ? <p role="status" data-wilsy-status-family="attention" style={{color:'#92400e',fontSize:13}}>
      Calendar source unavailable. No provider state can be confirmed.</p>
    : state.status==='STALE' ? <p role="alert" data-wilsy-status-family="danger" style={{color:'#991b1b',fontSize:13}}>
      The interview record changed after this page loaded. Refresh the exact
      interview before relying on provider event status.</p>
    : state.status==='PENDING' ? <p role="status" data-wilsy-status-family="neutral" style={{color:'#475569',fontSize:13}}>
      Checking authorized calendar event custody…</p>
    : state.items.length===0 ? <p role="status" data-wilsy-status-family="attention" style={{color:'#92400e',fontSize:13}}>
      No calendar provider event is recorded. The EOS interview schedule is not a
      provider calendar invitation; verify the provider connection separately.</p>
    : state.items.map(item=>{
      const tone=palette[item.status];
      return <div key={item.job_id} style={{display:'flex',alignItems:'center',gap:9,
        flexWrap:'wrap',paddingTop:8,borderTop:'1px solid #dbe4f0'}}>
        <span style={{background:tone.bg,color:tone.ink,borderRadius:7,padding:'5px 9px',
          fontWeight:750,fontSize:12}}>{tone.label}</span>
        <span style={{color:'#415a77',fontSize:12}}>{item.provider} · interview revision {item.interview_revision}</span>
      </div>;
    })}
    {state.status==='VERIFIED' && !currentRevisionJob &&
      <div style={{display:'grid',gap:7,paddingTop:8,borderTop:'1px solid #dbe4f0'}}>
        <strong style={{fontSize:13,color:'#173c70',WebkitTextFillColor:'#173c70'}}>Create the provider calendar event</strong>
        {!assignedInterviewer
          ? <p role="status" data-wilsy-status-family="attention" style={{margin:0,fontSize:12,color:'#713f12'}}>Only an interviewer assigned to this exact interview revision can queue its provider event using their own verified Google Calendar connection.</p>
          : interview?.status!=='SCHEDULED'
            ? <p role="status" style={{margin:0,fontSize:12,color:'#713f12'}}>A provider event can only be queued while this interview is in the scheduled state. No new event request was submitted.</p>
            : connections.status==='VERIFIED' && connections.items.length===0
          ? <p role="status" style={{margin:0,fontSize:12,color:'#713f12'}}>No active Google Calendar connection is verified for this signed-in interviewer. Connect Google Calendar from People overview first.</p>
          : connections.status==='DENIED' || connections.status==='UNAVAILABLE'
            ? <p role="alert" style={{margin:0,fontSize:12,color:'#991b1b'}}>EOS could not verify your own Google Calendar connection. No event can be queued.</p>
            : connections.status==='PENDING'
              ? <p role="status" style={{margin:0,fontSize:12,color:'#475569'}}>Checking your authorized Google Calendar connection…</p>
              : <></>}
        {queueEligible && connections.items.length===1 && <p style={{margin:0,fontSize:12,color:'#415a77'}}>Using your connected Google Calendar · {connections.items[0].calendar_id}</p>}
        {queueEligible && connections.items.length>1 && <label style={{display:'grid',gap:4,fontSize:12,color:'#334155'}}>Google Calendar connection
          <select value={selectedConnection} onChange={event=>setSelectedConnection(event.target.value)} style={{minHeight:36,border:'1px solid #9eb4cd',borderRadius:6,padding:'6px 8px',background:'#fff',color:'#173c70'}}>
            <option value="">Choose a connected calendar</option>
            {connections.items.map(row=><option key={row.connection_id} value={row.connection_id}>Google Calendar · {row.calendar_id}</option>)}
          </select>
        </label>}
        {queueEligible && connections.items.length>0 && <button type="button" onClick={queue} disabled={!selected||queueState.status==='PENDING'} style={{justifySelf:'start',background:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',border:0,borderRadius:7,padding:'8px 12px',minHeight:38,fontSize:12,fontWeight:750}}>
          {queueState.status==='PENDING'?'Queueing…':'Create Google Calendar event'}
        </button>}
      </div>}
    {state.status==='VERIFIED' && queueState.message && <p role={queueState.status==='ERROR'?'alert':'status'} style={{margin:0,fontSize:12,lineHeight:1.45,color:queueState.status==='ERROR'?'#991b1b':'#14532d'}}>{queueState.message}</p>}
    {state.status==='VERIFIED' && state.hasMore &&
      <p style={{fontSize:12,color:'#475569'}}>More historical calendar jobs exist; this view shows the latest 20.</p>}
    <small data-wilsy-status-family="neutral" style={{fontSize:12,color:'#51647d'}}>
      Provider event verification does not establish candidate invitation delivery, RSVP or attendance.
    </small>
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrInterviewCalendarStatus.jsx
 * VERSION: v1.1.2-QUEUED-RECEIPT-PERSISTENCE
 * AUTHORITY BOUNDARY: EOS independently verifies every calendar read.
 * TENANT POSTURE: Exact current scope and interview identity.
 * FAIL-CLOSED POSTURE: No provider event becomes invitation or RSVP proof.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
