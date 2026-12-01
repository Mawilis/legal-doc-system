/**
 * TITLE: WILSY OS Interview Calendar Provider Status
 * VERSION: v1.2.0-HR21-CONTEXT-FENCED-SYNC
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Present current exact-interview EOS calendar execution custody.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewCalendarStatus.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and hrService; Python EOS owns every source.
 * CERTIFICATION OR UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.2.0-HR21-CONTEXT-FENCED-SYNC fences in-flight calendar commands against actor, interview and revision switches; blocks synchronous duplicate dispatch and preserves one scoped idempotency key.\n * HISTORICAL CHANGELOG: v1.1.0-HR21-ACTIONABLE-INTERVIEW-CALENDAR-SYNC connects authenticated interview sync intents to independently sourced own-calendar selection, idempotent EOS command and exact job readback without invitation/RSVP claims.\n * HISTORICAL CHANGELOG: v1.0.1-HR21-STALE-INTERVIEW-SOURCE-FENCE refuses a false-empty provider result if a calendar job references a newer interview revision than the displayed source.
 * HISTORICAL CHANGELOG: v1.0.0-HR21-VERIFIED-EVENT-WORKLIST creates bounded, accessible exact-source calendar event readback and retry.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No credentials, event URLs, emails, candidate PII or invitation claims.
 * TENANT BOUNDARY: Session fence and exact tenant/candidate/interview source IDs.
 * AUTHORITY BOUNDARY: Existing EOS read IAM; provider verification is not candidate RSVP.
 * FINANCIAL AUTHORITY BOUNDARY: No financial authority.
 */
import React, {useCallback,useEffect,useRef,useState} from 'react';
import {
  getHiringInterviewCalendarEvents,listHiringCalendarConnections,
  queueHiringInterviewCalendarEvent,
} from '../../services/hrService';

const palette = {
  QUEUED:{bg:'#ede9fe',ink:'#5b21b6',label:'Awaiting provider sync'},
  IN_FLIGHT:{bg:'#dbeafe',ink:'#1e40af',label:'Provider sync in progress'},
  PROVIDER_VERIFIED:{bg:'#dcfce7',ink:'#166534',label:'Calendar event verified'},
  UNCERTAIN:{bg:'#fee2e2',ink:'#991b1b',label:'Provider reconciliation required'},
};
export default function HrInterviewCalendarStatus({
  tenantId,candidateId,principalId,scopeKey,interview,
}) {
  const [state,setState]=useState({status:'PENDING',items:[],hasMore:false});
  const fence=useRef(0);
  const commandKey=useRef(null);
  const commandScope=useRef('');
  const commandBusy=useRef(false);
  const syncGeneration=useRef(0);
  const [connection,setConnection]=useState({
    status:'PENDING',items:[],selected:'',hasMore:false,
  });
  const [sync,setSync]=useState({busy:false,message:'',failure:false});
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
  const commandIdentity=JSON.stringify([tenantId,candidateId,principalId,scopeKey,interviewId,revision]);
  useEffect(()=>{
    syncGeneration.current+=1;
    commandKey.current=null;
    commandScope.current=commandIdentity;
    commandBusy.current=false;
    setSync({busy:false,message:'',failure:false});
    return ()=>{syncGeneration.current+=1;};
  },[commandIdentity]);
  const eligible=interview?.status==='SCHEDULED'
    && Array.isArray(interview?.booking?.panel_principal_ids)
    && interview.booking.panel_principal_ids.includes(principalId);

  useEffect(()=>{
    if(!eligible || !tenantId || !principalId || !scopeKey){
      setConnection({status:'BLOCKED',items:[],selected:'',hasMore:false});
      return undefined;
    }
    let cancelled=false;
    setConnection({status:'PENDING',items:[],selected:'',hasMore:false});
    listHiringCalendarConnections(tenantId,principalId).then(page=>{
      if(cancelled)return;
      const active=page.items.filter(row=>row.status==='ACTIVE');
      setConnection({status:'VERIFIED',items:active,
        selected:active[0]?.connection_id||'',hasMore:page.has_more});
    }).catch(error=>{
      if(cancelled)return;
      setConnection({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',
        items:[],selected:'',hasMore:false});
    });
    return ()=>{cancelled=true;};
  },[eligible,tenantId,principalId,scopeKey,interviewId,revision]);

  const synchronize=async()=>{
    if(commandBusy.current || sync.busy || !eligible || state.status!=='VERIFIED'
      || state.items.some(row=>row.interview_revision===revision)
      || connection.status!=='VERIFIED')return;
    const selected=connection.items.find(row=>row.connection_id===connection.selected);
    if(!selected)return;
    commandBusy.current=true;
    const generation=syncGeneration.current;
    const identity=commandIdentity;
    setSync({busy:true,message:'',failure:false});
    try{
      if(commandScope.current!==identity){
        commandScope.current=identity;
        commandKey.current=null;
      }
      if(!commandKey.current){
        if(!window.crypto?.getRandomValues)throw new Error('CRYPTO_UNAVAILABLE');
        const bytes=new Uint8Array(16);
        window.crypto.getRandomValues(bytes);
        commandKey.current='hr21-calendar-'+Array.from(bytes,v=>v.toString(16).padStart(2,'0')).join('');
      }
      if(generation!==syncGeneration.current)return;
      const receipt=await queueHiringInterviewCalendarEvent(
        candidateId,interviewId,{
          expected_interview_revision:revision,
          connection_id:selected.connection_id,
          connection_revision:selected.revision,
        },tenantId,commandKey.current);
      if(generation!==syncGeneration.current)return;
      if(!receipt?.job_id || receipt.tenant_id!==tenantId
        || receipt.interview_id!==interviewId
        || receipt.interview_revision!==revision
        || !['QUEUED','IN_FLIGHT','PROVIDER_VERIFIED','UNCERTAIN'].includes(receipt.status)){
        throw new Error('CALENDAR_QUEUE_RECEIPT_INVALID');
      }
      const page=await getHiringInterviewCalendarEvents(candidateId,interviewId,tenantId);
      if(generation!==syncGeneration.current)return;
      if(!page.items.some(row=>row.job_id===receipt.job_id
        && row.interview_revision===revision
        && ['QUEUED','IN_FLIGHT','PROVIDER_VERIFIED','UNCERTAIN'].includes(row.status))){
        throw new Error('CALENDAR_QUEUE_READBACK_MISSING');
      }
      setState({status:'VERIFIED',items:page.items,hasMore:page.has_more});
      setSync({busy:false,failure:false,
        message:'Calendar synchronization recorded in EOS. The provider state is shown below; invitation delivery remains separate.'});
    }catch(error){
      if(generation!==syncGeneration.current)return;
      setSync({busy:false,failure:true,
        message:error?.response?.status===403
          ? 'EOS denied calendar synchronization for this capacity or interviewer.'
          : error?.response?.status===409
            ? 'The interview or calendar connection changed. Refresh both sources before retrying.'
            : 'Calendar synchronization could not be verified. Refresh the source before retrying; do not assume a provider event exists.'});
    }finally{
      if(generation===syncGeneration.current)commandBusy.current=false;
    }
  };

  useEffect(()=>{
    if(tenantId&&candidateId&&scopeKey&&/^IVS-[A-F0-9]{32}$/.test(interviewId||'')) {
      read();
    }
    return ()=>{fence.current+=1;};
  },[read,tenantId,candidateId,scopeKey,interviewId]);
  return <section aria-label="Calendar provider verification"
    style={{marginTop:10,border:'1px solid #c4d4e6',background:'#f8fbff',
      color:'#163654',borderRadius:9,padding:12,display:'grid',gap:8}}>
    <div style={{display:'flex',alignItems:'center',gap:8,justifyContent:'space-between',flexWrap:'wrap'}}>
      <strong style={{fontSize:13,color:'#163654'}}>Calendar synchronization</strong>
      <button type="button" onClick={read} disabled={state.status==='PENDING'}
        style={{background:'#fff',color:'#173c70',border:'1px solid #9eb4cd',
          borderRadius:7,padding:'7px 11px',minHeight:36,fontSize:12,fontWeight:750}}>
        {state.status==='PENDING'?'Verifying…':'Refresh calendar status'}
      </button>
    </div>
    {eligible && state.status==='VERIFIED'
      && !state.items.some(row=>row.interview_revision===revision) &&
      <div style={{borderTop:'1px solid #d5e2f1',paddingTop:9,display:'grid',gap:8}}>
        {connection.status==='PENDING' &&
          <p role="status" style={{fontSize:12,color:'#40536c'}}>
            Checking your authorized calendar connection…</p>}
        {connection.status==='DENIED' &&
          <p role="alert" style={{fontSize:12,color:'#991b1b'}}>
            EOS denied calendar connection access for this principal.</p>}
        {connection.status==='UNAVAILABLE' &&
          <p role="status" style={{fontSize:12,color:'#92400e'}}>
            Calendar connection source unavailable. No synchronization can be queued.</p>}
        {connection.status==='VERIFIED' && connection.items.length===0 &&
          <p role="status" style={{fontSize:12,color:'#40536c'}}>
            Connect your calendar in People Overview before synchronizing this interview.
            {' '}<a href="/people/overview" style={{color:'#1e40af',fontWeight:750}}>
              Open calendar connections</a>
          </p>}
        {connection.status==='VERIFIED' && connection.items.length>0 && <>
          <label style={{fontSize:12,color:'#163654',display:'grid',gap:5,maxWidth:360}}>
            Authorized calendar account
            <select value={connection.selected} disabled={sync.busy}
              onChange={event=>{
                commandKey.current=null;
                commandScope.current=commandIdentity;
                setConnection(v=>({...v,selected:event.target.value}));
              }} style={{minHeight:40,border:'1px solid #8ca6c4',
                borderRadius:8,background:'#fff',color:'#163654',padding:'8px 10px'}}>
              {connection.items.map(row=><option key={row.connection_id}
                value={row.connection_id}>
                {row.provider==='GOOGLE'?'Google Calendar':'Microsoft Outlook'} · {row.calendar_id}
              </option>)}
            </select>
          </label>
          <button type="button" disabled={sync.busy||!connection.selected}
            onClick={synchronize}
            style={{justifySelf:'start',minHeight:42,border:'2px solid #173c70',
              borderRadius:8,background:'#173c70',color:'#fff',
              padding:'9px 13px',fontSize:13,fontWeight:750}}>
            {sync.busy?'Verifying EOS calendar job…':'Synchronize interview calendar'}
          </button>
          {connection.hasMore &&
            <small style={{fontSize:12,color:'#52647d'}}>
              This is a bounded current-account page; additional connections are not shown.</small>}
        </>}
      </div>}
    {sync.message && <p role={sync.failure?'alert':'status'}
      style={{fontSize:12,lineHeight:1.5,color:sync.failure?'#991b1b':'#166534',
        fontWeight:750}}>{sync.message}</p>}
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
      No calendar provider event is recorded for this interview. The WILSY booking
      alone does not send invitations.</p>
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
    <small style={{fontSize:12,color:'#51647d'}}>
      Provider event verification does not establish candidate invitation delivery, RSVP or attendance.
    </small>
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrInterviewCalendarStatus.jsx
 * VERSION: v1.2.0-HR21-CONTEXT-FENCED-SYNC
 * AUTHORITY BOUNDARY: EOS independently verifies every calendar read.
 * TENANT POSTURE: Exact current scope and interview identity.
 * FAIL-CLOSED POSTURE: No provider event becomes invitation or RSVP proof.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
