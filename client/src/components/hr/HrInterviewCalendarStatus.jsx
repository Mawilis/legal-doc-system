/**
 * TITLE: WILSY OS Interview Calendar Provider Status
 * VERSION: v1.3.0-COMPACT-CALENDAR-RECOVERY
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Present current exact-interview EOS calendar execution custody.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewCalendarStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and hrService; Python EOS owns every source.
 * CERTIFICATION OR UPDATE DATE: 2026-12-10
 * CHANGELOG: v1.3.0-COMPACT-CALENDAR-RECOVERY separates source failure from pending event state, exposes a compact connection recovery action and preserves source-owned creation guards.
 * HISTORICAL CHANGELOG: v1.2.0-CALENDAR-EXECUTION-WORKSPACE connects own-principal calendar enrollment and guarded queue actions to verified interview readback; historical jobs never imply current event verification.
 * HISTORICAL CHANGELOG: v1.1.1-HR-EVENT-EXCEPTION-PRIORITY prevents an earlier verified event from hiding a newer or coexisting reconciliation/error state: red exception has precedence over green verified.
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
import HrCalendarConnectionEnrollment from './HrCalendarConnectionEnrollment.jsx';

const palette = {
  QUEUED:{bg:'#ede9fe',ink:'#5b21b6',label:'Awaiting provider sync'},
  IN_FLIGHT:{bg:'#dbeafe',ink:'#1e40af',label:'Provider sync in progress'},
  PROVIDER_VERIFIED:{bg:'#dcfce7',ink:'#166534',label:'Calendar event verified'},
  UNCERTAIN:{bg:'#fee2e2',ink:'#991b1b',label:'Provider reconciliation required'},
};
export default function HrInterviewCalendarStatus({tenantId,candidateId,scopeKey,interview,principalId}) {
  const [state,setState]=useState({status:'PENDING',items:[],hasMore:false});
  const fence=useRef(0);
  const command=useRef(null);
  const busy=useRef(false);
  const [connections,setConnections]=useState([]);
  const [connectionState,setConnectionState]=useState('PENDING');
  const [selected,setSelected]=useState('');
  const [working,setWorking]=useState(false);
  const [message,setMessage]=useState('');
  const [messageFamily,setMessageFamily]=useState('neutral');
  const [showEnrollment,setShowEnrollment]=useState(false);
  const interviewId=interview?.interview_id;
  const revision=interview?.revision;
  const assigned=Boolean(principalId&&interview?.booking?.panel_principal_ids?.includes(principalId));
  const canSchedule=assigned&&['SCHEDULED','CONFIRMED'].includes(interview?.status);
  const read=useCallback(async () => {
    const generation=++fence.current;
    setState({status:'PENDING',items:[],hasMore:false});
    setConnectionState('PENDING');setConnections([]);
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
    if(!principalId){if(generation===fence.current)setConnectionState('BLOCKED');return;}
    try{
      const page=await listHiringCalendarConnections(tenantId,principalId);
      if(generation===fence.current){
        setConnections(page.items.filter(row=>row.status==='ACTIVE'));
        setConnectionState('VERIFIED');
      }
    }catch(error){
      if(generation===fence.current)setConnectionState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
    }
  },[tenantId,candidateId,interviewId,revision,scopeKey,principalId]);
  useEffect(()=>{
    if(tenantId&&candidateId&&scopeKey&&/^IVS-[A-F0-9]{32}$/.test(interviewId||'')) {
      read();
    }
    return ()=>{fence.current+=1;};
  },[read,tenantId,candidateId,scopeKey,interviewId]);
  const currentItems=state.items.filter(item=>item.interview_revision===revision);
  const providerVerified=state.status==='VERIFIED'
    && currentItems.some(item=>item.status==='PROVIDER_VERIFIED');
  const connection=connections.find(row=>row.connection_id===selected);
  const mayQueue=canSchedule&&state.status==='VERIFIED'&&!state.hasMore
    && state.items.length===0&&connectionState==='VERIFIED'&&connection&&!working;
  const queue=async()=>{
    if(!mayQueue||busy.current)return;
    const generation=fence.current;
    const fingerprint=JSON.stringify([tenantId,principalId,interviewId,revision,connection.connection_id,connection.revision]);
    if(command.current?.fingerprint!==fingerprint){
      if(!globalThis.crypto?.randomUUID){setMessageFamily('danger');setMessage('Secure command identity unavailable.');return;}
      command.current={fingerprint,key:globalThis.crypto.randomUUID()};
    }
    busy.current=true;setWorking(true);setMessage('');
    try{
      await queueHiringInterviewCalendarEvent(candidateId,interviewId,revision,connection,tenantId,command.current.key);
      if(generation!==fence.current)return;
      await read();
      // readback is independently loaded; never derive green status from POST.
      if(generation+1===fence.current){setMessageFamily('progress');setMessage('Creation requested. Provider verification is separate.');}
    }catch(error){
      if(generation===fence.current){setMessageFamily('danger');setMessage(error?.response?.status===403
        ?'EOS denied calendar creation for this capacity.'
        :error?.response?.status===409
          ?'Calendar source conflict. Refresh status; existing jobs require reconciliation.'
          :'Calendar creation could not be confirmed. Refresh before retrying.');}
    }finally{busy.current=false;setWorking(false);}
  };
  const calendarException=['DENIED','UNAVAILABLE','STALE'].includes(state.status)
    || state.items.some(item=>item.status==='UNCERTAIN');
  const calendarTone=calendarException
    ? {bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
    : providerVerified
      ? {bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
      : {bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  const family=calendarException?'danger':providerVerified?'success':state.status==='PENDING'||currentItems.some(item=>['QUEUED','IN_FLIGHT'].includes(item.status))?'progress':'attention';
  return <section aria-label="Calendar provider verification"
    data-wilsy-calendar-tone={calendarException?'exception':providerVerified?'verified':'pending'}
    style={{marginTop:8,color:'#334155',display:'grid',gap:8}}>
    <div style={{display:'flex',alignItems:'center',gap:8,justifyContent:'space-between',flexWrap:'wrap'}}>
      <span data-wilsy-status-family={family} style={{fontSize:13,fontWeight:750,color:calendarTone.ink,WebkitTextFillColor:calendarTone.ink}}>
        {calendarException?'Calendar synchronization needs attention'
          :providerVerified?'Calendar provider event verified'
          :state.status==='PENDING'?'Checking calendar event':currentItems.some(item=>['QUEUED','IN_FLIGHT'].includes(item.status))?'Calendar synchronization pending':'Calendar event not yet verified'}
      </span>
      <button type="button" onClick={read} disabled={state.status==='PENDING'||working}
        style={{background:'#fff',color:'#173c70',border:'1px solid #9eb4cd',
          borderRadius:7,padding:'7px 11px',minHeight:36,fontSize:12,fontWeight:750}}>
        {state.status==='PENDING'?'Verifying…':'Refresh status'}
      </button>
    </div>
    {state.status==='DENIED' ? <p data-wilsy-status-family="danger" role="alert" style={{margin:0,color:'#991b1b',fontSize:13}}>
      Calendar source access denied by EOS for this operating capacity.</p>
    : state.status==='UNAVAILABLE' ? <p data-wilsy-status-family="danger" role="alert" style={{margin:0,color:'#991b1b',fontSize:13}}>
      Calendar source unavailable. No provider state can be confirmed.</p>
    : state.status==='STALE' ? <p role="alert" style={{color:'#991b1b',fontSize:13}}>
      The interview record changed after this page loaded. Refresh the exact
      interview before relying on provider event status.</p>
    : state.status==='PENDING' ? <p role="status" data-wilsy-status-family="neutral" style={{margin:0,color:'#475569',fontSize:12}}>
      Checking authorized calendar event custody…</p>
    : state.items.length===0 ? <p role="status" style={{color:'#475569',fontSize:13}}>
      No provider event recorded.</p>
    : state.items.map(item=>{
      const tone=palette[item.status]||{bg:'#fee2e2',ink:'#991b1b',label:'Unrecognized provider state'};
      return <div key={item.job_id} style={{display:'flex',alignItems:'center',gap:9,
        flexWrap:'wrap',paddingTop:8,borderTop:'1px solid #dbe4f0'}}>
        <span style={{background:tone.bg,color:tone.ink,borderRadius:7,padding:'5px 9px',
          fontWeight:750,fontSize:12}}>{tone.label}</span>
        <span style={{color:'#415a77',fontSize:12}}>{item.provider} · interview revision {item.interview_revision}</span>
      </div>;
    })}
    {canSchedule&&state.status==='VERIFIED'&&state.items.length===0&&!state.hasMore&&
      <div style={{display:'grid',gap:7}}>
        {connectionState==='VERIFIED'&&connections.length===0&&
          <span data-wilsy-status-family="attention" style={{fontSize:12,color:'var(--wilsy-status-attention-text,#92400e)'}}>Connect your calendar to create the event.</span>}
        {['DENIED','UNAVAILABLE'].includes(connectionState)&&
          <span role="alert" data-wilsy-status-family="danger" style={{fontSize:12,color:'var(--wilsy-status-danger-text,#991b1b)'}}>Calendar connection source unavailable.</span>}
        <button type="button" onClick={()=>setShowEnrollment(v=>!v)} aria-expanded={showEnrollment}
          style={{justifySelf:'start',minHeight:36,border:'1px solid #9eb4cd',borderRadius:7,padding:'7px 11px',background:'#fff',color:'#173c70'}}>
          {showEnrollment?'Hide connection settings':'Calendar connection settings'}
        </button>
        {showEnrollment&&<HrCalendarConnectionEnrollment tenantId={tenantId} principalId={principalId}/>}
        {connectionState==='VERIFIED'&&connections.length>0&&
          <label style={{fontSize:12}}>Calendar for this interview
            <select aria-label="Calendar for this interview" value={selected} disabled={working}
              onChange={e=>setSelected(e.target.value)} style={{display:'block',minHeight:36,maxWidth:'100%'}}>
              <option value="">Select an authorized calendar</option>
              {connections.map(row=><option key={row.connection_id} value={row.connection_id}>{row.provider==='GOOGLE'?'Google Calendar':'Microsoft Outlook'} · {row.connection_id.slice(-8)}</option>)}
            </select>
          </label>}
        {connections.length>0&&<button type="button" disabled={!mayQueue} onClick={queue}
          style={{justifySelf:'start',minHeight:36,borderRadius:7,padding:'7px 11px',background:mayQueue?'#174078':'#e2e8f0',color:mayQueue?'#fff':'#334155'}}>
          {working?'Recording intent…':'Create calendar event'}
        </button>}
        
      </div>}
    {message&&<p role={messageFamily==='danger'?'alert':'status'} data-wilsy-status-family={messageFamily} style={{fontSize:12,margin:0}}>{message}</p>}
    {state.status==='VERIFIED'&&state.items.length>0&&!currentItems.length&&
      <p role="status" style={{fontSize:12,color:'var(--wilsy-status-attention-text,#92400e)'}}>Earlier revision has calendar custody. Reconcile it before creating another event.</p>}
    {state.status==='VERIFIED' && state.hasMore &&
      <p style={{fontSize:12,color:'#475569'}}>More historical calendar jobs exist; this view shows the latest 20.</p>}
    <details style={{fontSize:12,color:'#334155'}}><summary data-wilsy-status-family="neutral">Verification details</summary><small data-wilsy-status-family="neutral">Provider event verification does not establish candidate invitation delivery, RSVP or attendance.</small></details>
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrInterviewCalendarStatus.jsx
 * VERSION: v1.3.0-COMPACT-CALENDAR-RECOVERY
 * AUTHORITY BOUNDARY: EOS independently verifies every calendar read.
 * TENANT POSTURE: Exact current scope and interview identity.
 * FAIL-CLOSED POSTURE: No provider event becomes invitation or RSVP proof.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
