/**
 * TITLE: WILSY OS Interview Calendar Provider Status
 * VERSION: v1.3.0-COMPACT-CALENDAR-PRACTICE-BOUNDARY
 * AUTHORITY: Wilsy OS Core Governance
 * CHANGELOG: v1.3.0-COMPACT-CALENDAR-PRACTICE-BOUNDARY uses one compact calendar action surface and avoids live enrollment in disposable tenants.
 * HISTORICAL CHANGELOG: v1.2.1-HR-CALENDAR-QUEUE-RECOVERY Restore assigned-interviewer connection discovery and governed event queue action; retain independent readback.
 * EPITOME: Present current exact-interview EOS calendar execution custody.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewCalendarStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and hrService; Python EOS owns every source.
 * CERTIFICATION OR UPDATE DATE: 2026-12-16
 * CHANGELOG: v1.2.1-HR-CALENDAR-QUEUE-RECOVERY prevents an earlier verified event from hiding a newer or coexisting reconciliation/error state: red exception has precedence over green verified.
 * CHANGELOG: v1.2.1-HR-CALENDAR-QUEUE-RECOVERY differentiates verified calendar events (green), missing/pending provider evidence (amber) and source errors/uncertain events (red) without equating any event with candidate invitation or RSVP.
 * CHANGELOG: v1.2.1-HR-CALENDAR-QUEUE-RECOVERY refuses a false-empty provider result if a calendar job references a newer interview revision than the displayed source.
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
  const [connections,setConnections]=useState({status:'PENDING',items:[]});
  const [command,setCommand]=useState({busy:false,message:''});
  const [showEnrollment,setShowEnrollment]=useState(false);
  const commandLock=useRef(false);
  const assigned=Boolean(principalId && interview?.booking?.panel_principal_ids?.includes(principalId));
  const practice=typeof tenantId==='string' && tenantId.startsWith('browser-tenant-');
  const canQueue=assigned && interview?.status==='SCHEDULED' && !practice;
  const actionStyle={background:'#fff',color:'#173c70',WebkitTextFillColor:'#173c70',border:'1px solid #9eb4cd',borderRadius:7,padding:'7px 11px',minHeight:36,fontSize:12,fontWeight:750};
  const readConnections=useCallback(async()=>{
    const generation=fence.current;
    setConnections({status:'PENDING',items:[]});
    try {
      const page=await listHiringCalendarConnections(tenantId,principalId);
      if(generation===fence.current) setConnections({status:'VERIFIED',items:page.items.filter(x=>x.status==='ACTIVE')});
    } catch(error) {
      if(generation===fence.current) setConnections({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',items:[]});
    }
  },[tenantId,principalId]);

  const interviewId=interview?.interview_id;
  const revision=interview?.revision;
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
      if(canQueue) readConnections();
    }
    return ()=>{fence.current+=1;};
  },[read,tenantId,candidateId,scopeKey,interviewId,canQueue,readConnections]);
  const queue=async connection=>{
    if(commandLock.current||!canQueue||state.status!=='VERIFIED'||state.items.length||state.hasMore||connections.status!=='VERIFIED')return;
    commandLock.current=true;
    const generation=fence.current;
    setCommand({busy:true,message:''});
    try{
      await queueHiringInterviewCalendarEvent(candidateId,interview,connection,tenantId,principalId);
      if(generation===fence.current){
        setCommand({busy:false,message:'EOS acknowledged the event request. Provider execution and readback remain separate.'});
        await read();
      }
    }catch(error){
      if(generation===fence.current){
        setCommand({busy:false,message:'Calendar request not confirmed. Refresh custody before retrying; the same request key is retained.'});
        await read();
      }
    }finally{commandLock.current=false;}
  };
  const providerVerified=state.status==='VERIFIED'
    && state.items.some(item=>item.status==='PROVIDER_VERIFIED' && item.interview_revision===revision);
  const calendarException=['DENIED','UNAVAILABLE','STALE'].includes(state.status)
    || state.items.some(item=>item.status==='UNCERTAIN');
  const calendarTone=calendarException
    ? {bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
    : providerVerified
      ? {bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
      : {bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  return <section aria-label="Calendar provider verification"
    data-wilsy-calendar-tone={calendarException?'exception':providerVerified?'verified':'pending'}
    style={{marginTop:10,border:'1px solid '+calendarTone.border,
      background:'#fff',color:'#173451',
      WebkitTextFillColor:'#173451',borderRadius:9,padding:12,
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
    {state.status==='DENIED' ? <p role="alert" style={{color:'#991b1b',fontSize:13}}>
      Calendar source access denied by EOS for this operating capacity.</p>
    : state.status==='UNAVAILABLE' ? <p role="status" style={{color:'#92400e',fontSize:13}}>
      Calendar source unavailable. No provider state can be confirmed.</p>
    : state.status==='STALE' ? <p role="alert" style={{color:'#991b1b',fontSize:13}}>
      The interview record changed after this page loaded. Refresh the exact
      interview before relying on provider event status.</p>
    : state.status==='PENDING' ? <p role="status" style={{color:'#475569',fontSize:13}}>
      Checking authorized calendar event custody…</p>
    : state.items.length===0 ? <p role="status" style={{color:'#475569',fontSize:13}}>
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
    {state.status==='VERIFIED' && state.hasMore &&
      <p style={{fontSize:12,color:'#475569'}}>More historical calendar jobs exist; this view shows the latest 20.</p>}

    {practice && <HrCalendarConnectionEnrollment tenantId={tenantId} principalId={principalId}/>}
    {canQueue && <div style={{display:'grid',gap:8}}>
      {connections.status==='VERIFIED' && connections.items.length===0 && <p role="status">No active calendar connection for the assigned interviewer.</p>}
      {['DENIED','UNAVAILABLE'].includes(connections.status) && <p role="alert" style={{fontSize:13,color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>Calendar connection unavailable. No event can be queued.</p>}
      <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
        <button type="button" style={actionStyle} onClick={()=>setShowEnrollment(x=>!x)}>{showEnrollment?'Close calendar connections':'Manage calendar connections'}</button>
        {!showEnrollment && <button type="button" style={actionStyle} onClick={readConnections} disabled={connections.status==='PENDING'||command.busy}>Refresh connections</button>}
        {state.status==='VERIFIED' && !state.items.length && !state.hasMore && connections.status==='VERIFIED' && connections.items.map(connection=><button type="button" style={actionStyle} key={connection.connection_id} disabled={command.busy} onClick={()=>queue(connection)}>Synchronize with {connection.provider==='GOOGLE'?'Google Calendar':'Microsoft Outlook'}</button>)}
      </div>
      {showEnrollment && <HrCalendarConnectionEnrollment tenantId={tenantId} principalId={principalId}/>}
      {command.message && <p role="status">{command.message}</p>}
    </div>}
    <small style={{fontSize:12,color:'#51647d'}}>
      Provider event verification does not establish candidate invitation delivery, RSVP or attendance.
    </small>
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrInterviewCalendarStatus.jsx
 * VERSION: v1.3.0-COMPACT-CALENDAR-PRACTICE-BOUNDARY
 * AUTHORITY BOUNDARY: EOS independently verifies every calendar read.
 * TENANT POSTURE: Exact current scope and interview identity.
 * FAIL-CLOSED POSTURE: No provider event becomes invitation or RSVP proof.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
