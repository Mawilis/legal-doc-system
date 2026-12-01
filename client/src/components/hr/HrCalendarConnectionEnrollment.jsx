/**
 * TITLE: WILSY OS Interview Calendar Connection Enrollment
 * VERSION: v1.3.0-HR21-HEADER-CALENDAR-UTILITY
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Operator-managed Google/Microsoft calendar consent with browser PKCE,
 *   independently authenticated EOS token custody and own-principal readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCalendarConnectionEnrollment.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard overview, hrService OAuth and Python EOS.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.3.0-HR21-HEADER-CALENDAR-UTILITY replaces the oversized enrollment slab with an inline status control and on-demand Google/Microsoft connection and management menu; preserves exact EOS consent and error evidence.\n * HISTORICAL CHANGELOG: v1.2.0-HR21-COMPACT-SEMANTIC-CONSENT removes the repeated long consent disclaimer, shows short actionable status copy and preserves distinct denied/pending/verified semantics.\n * HISTORICAL CHANGELOG: v1.1.0-HR21-RESTART-SAFE-PKCE-CALLBACK completes a single OAuth code exchange across React StrictMode effect restarts, rejects incorrect callback routes and displays actionable configuration denial.\n * HISTORICAL CHANGELOG: v1.0.0-HR21-GOVERNED-BROWSER-CALENDAR-ENROLLMENT provides session
 *   bound PKCE redirect and callback, source verified connections and revocation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Access/refresh tokens never enter browser; the
 *   PKCE verifier is tab-scoped and removed immediately on OAuth callback.
 * TENANT BOUNDARY: Callback only resumes exact authenticated tenant/principal.
 * AUTHORITY BOUNDARY: Browser never grants IAM or asserts provider sync.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {
  beginHiringCalendarAuthorization,completeHiringCalendarAuthorization,
  listHiringCalendarConnections,revokeHiringCalendarConnection,
} from '../../services/hrService';

const storageKey='wilsy.hr21.calendar.oauth.pkce.v1';
const button={border:'1px solid #244c7c',background:'#fff',color:'#173b6b',
  borderRadius:8,fontSize:12,fontWeight:750,minHeight:40,padding:'9px 13px'};
const secondary='#40536c';
const randomVerifier=()=>{
  if(!window.crypto?.getRandomValues||!window.crypto?.subtle) {
    throw new Error('Secure browser cryptography unavailable');
  }
  const bytes=new Uint8Array(64);
  window.crypto.getRandomValues(bytes);
  const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  return Array.from(bytes,v=>alphabet[v%alphabet.length]).join('');
};
const s256=async verifier=>{
  const digest=await window.crypto.subtle.digest(
    'SHA-256',new TextEncoder().encode(verifier));
  return btoa(String.fromCharCode(...new Uint8Array(digest)))
    .replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
};
const errorText=error=>{
  const code=error?.response?.data?.detail;
  if(error?.response?.status===403)return 'EOS denied calendar enrollment for this capacity.';
  if(code==='HR_CALENDAR_OAUTH_REDIRECT_MISMATCH')
    return 'Calendar callback does not return to this People Overview. Configure the provider and EOS HTTPS redirect to the exact /people/overview route on this domain.';
  if(typeof code==='string' && code.includes('NOT_CONFIGURED'))
    return 'Calendar provider enrollment is not configured in EOS. Provider credentials and the HTTPS callback must be provisioned.';
  if(error?.response?.status>=500)
    return 'Calendar connection could not be verified. No provider consent or synchronization is claimed.';
  return 'Connection not verified. Check EOS authorization and restart provider consent.';
};

/**
 * @description Render self-managed provider consent for one current EOS principal.
 *   This module receives identity only from the existing authenticated shell.
 */
export default function HrCalendarConnectionEnrollment({tenantId,principalId}) {
  const [view,setView]=useState({status:'PENDING',items:[],message:''});
  const [expanded,setExpanded]=useState(false);
  const fence=useRef(0);
  const busy=useRef(false);
  const callbackAttempt=useRef(null);
  const allowed=Boolean(tenantId&&principalId);

  const reload=useCallback(async()=>{
    const generation=++fence.current;
    setView(v=>({...v,status:'PENDING'}));
    try{
      const page=await listHiringCalendarConnections(tenantId,principalId);
      if(generation===fence.current)
        setView({status:'VERIFIED',items:page.items,message:''});
    }catch(error){
      if(generation===fence.current)
        setView({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',
          items:[],message:errorText(error)});
    }
  },[tenantId,principalId]);

  useEffect(()=>{
    if(!allowed){
      setView({status:'BLOCKED',items:[],message:''});
      return undefined;
    }
    const query=new URLSearchParams(window.location.search);
    const isCallback=query.has('state')&&(query.has('code')||query.has('error'));
    if(isCallback){
      const state=query.get('state')||'';
      const code=query.get('code')||'';
      const denied=query.get('error')||'';
      // Remove provider authorization codes before any navigation or display.
      const sanitized=new URL(window.location.href);
      for(const key of ['code','state','error','error_description','scope'])
        sanitized.searchParams.delete(key);
      window.history.replaceState(window.history.state,'',
        sanitized.pathname+sanitized.search+sanitized.hash);
      let pending=null;
      try{pending=JSON.parse(sessionStorage.getItem(storageKey)||'null');}
      catch{pending=null;}
      sessionStorage.removeItem(storageKey);
      if(!pending || pending.tenantId!==tenantId || pending.principalId!==principalId
        || pending.state!==state || !['GOOGLE','MICROSOFT'].includes(pending.provider)
        || !/^[A-Za-z0-9._~-]{43,128}$/.test(pending.verifier||'')){
        callbackAttempt.current=null;
        setView({status:'UNAVAILABLE',items:[],
          message:'Calendar callback did not match your active WILSY session. No connection was recorded.'});
        return ()=>{fence.current+=1;};
      }
      if(denied || !code){
        callbackAttempt.current=null;
        setView({status:'UNAVAILABLE',items:[],
          message:'Calendar consent was declined or incomplete. No connection was recorded.'});
        return ()=>{fence.current+=1;};
      }
      // Cache exactly one exchange promise. React StrictMode tears down and
      // replays effects; a second effect must observe the original promise,
      // never submit the consumed authorization code a second time.
      callbackAttempt.current={
        tenantId,principalId,
        promise:completeHiringCalendarAuthorization(
          pending.provider,state,code,pending.verifier,tenantId,principalId),
      };
    }
    const attempt=callbackAttempt.current;
    if(attempt && attempt.tenantId===tenantId && attempt.principalId===principalId){
      let cancelled=false;
      setView(v=>({...v,status:'PENDING',message:'Verifying provider consent…'}));
      attempt.promise.then(()=>{
        if(cancelled)return;
        callbackAttempt.current=null;
        setView(v=>({...v,message:'Calendar connection recorded and verified by EOS.'}));
        return reload();
      }).catch(error=>{
        if(cancelled)return;
        callbackAttempt.current=null;
        setView({status:'UNAVAILABLE',items:[],message:errorText(error)});
      });
      return ()=>{cancelled=true;fence.current+=1;};
    }
    callbackAttempt.current=null;
    reload();
    return ()=>{fence.current+=1;};
  },[tenantId,principalId,allowed,reload]);

  const connect=async provider=>{
    if(busy.current||!allowed)return;
    busy.current=true;
    setView(v=>({...v,status:'WORKING',message:'Opening authorized provider consent…'}));
    try{
      const verifier=randomVerifier();
      const challenge=await s256(verifier);
      const started=await beginHiringCalendarAuthorization(provider,challenge,tenantId);
      sessionStorage.setItem(storageKey,JSON.stringify({
        tenantId,principalId,provider,state:started.state,verifier,
      }));
      window.location.assign(started.authorization_url);
    }catch(error){
      sessionStorage.removeItem(storageKey);
      setView(v=>({...v,status:'UNAVAILABLE',message:errorText(error)}));
      busy.current=false;
    }
  };

  const revoke=async row=>{
    if(busy.current)return;
    busy.current=true;
    setView(v=>({...v,status:'WORKING',message:'Revoking calendar authorization…'}));
    try{
      await revokeHiringCalendarConnection(
        row.connection_id,row.revision,tenantId,principalId);
      busy.current=false;
      await reload();
    }catch(error){
      busy.current=false;
      setView(v=>({...v,status:'UNAVAILABLE',message:errorText(error)}));
    }
  };
  if(!allowed)return null;
  const locked=['PENDING','WORKING'].includes(view.status);
  const active=view.items.filter(row=>row.status==='ACTIVE');
  const blocked=['DENIED','UNAVAILABLE'].includes(view.status);
  const status=locked?'Checking…'
    : blocked?'Connection not verified'
    : active.length===0?'Not connected'
    : active.length===1
      ? (active[0].provider==='GOOGLE'?'Google connected':'Outlook connected')
      : active.length+' calendars connected';
  const statusColor=blocked?'#991b1b':active.length>0?'#166534':'#475569';
  return <section aria-label="Interview calendar connections"
    style={{position:'relative',minWidth:0,color:'#17324d',fontSize:12}}>
    <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
      <strong style={{fontSize:12,color:'#17324d',fontWeight:750,
        textTransform:'none',letterSpacing:'normal'}}>Calendar</strong>
      <span role="status" style={{display:'inline-flex',alignItems:'center',
        border:'1px solid '+(blocked?'#fecaca':active.length?'#bbf7d0':'#cbd5e1'),
        background:blocked?'#fff7f7':active.length?'#f0fdf4':'#f8fafc',
        color:statusColor,WebkitTextFillColor:statusColor,
        padding:'4px 8px',borderRadius:6,fontWeight:650,lineHeight:1.25,
        textTransform:'none',letterSpacing:'normal'}}>{status}</span>
      <button type="button" aria-expanded={expanded}
        aria-controls="interview-calendar-connection-options"
        onClick={()=>setExpanded(open=>!open)}
        style={{...button,minHeight:32,padding:'5px 10px',
          fontWeight:650,borderColor:'#9db1ca'}}>
        {expanded?'Close':active.length?'Manage':'Connect'} <span aria-hidden="true">▾</span>
      </button>
    </div>
    {blocked && <div role="alert" style={{marginTop:6,color:'#991b1b',
      WebkitTextFillColor:'#991b1b',fontSize:12,fontWeight:650,
      lineHeight:1.4,textTransform:'none',letterSpacing:'normal'}}>
      Calendar unavailable. <button type="button"
        onClick={()=>{setExpanded(true);reload();}}
        disabled={locked} style={{border:0,background:'transparent',
          color:'#17436f',WebkitTextFillColor:'#17436f',
          textDecoration:'underline',fontWeight:700,cursor:'pointer'}}>
          Retry
        </button>
    </div>}
    {expanded && <div id="interview-calendar-connection-options"
      role="group" aria-label="Manage interview calendars"
      style={{position:'absolute',top:'calc(100% + 7px)',right:0,zIndex:30,
        width:'min(340px,calc(100vw - 48px))',padding:12,
        background:'#ffffff',border:'1px solid #b7c8dc',borderRadius:10,
        boxShadow:'0 12px 32px rgba(15,35,61,.15)',
        display:'grid',gap:9}}>
      <strong style={{color:'#17324d',fontSize:13}}>Calendar connections</strong>
      <div style={{display:'grid',gap:6}}>
        <button type="button" style={{...button,textAlign:'left'}}
          disabled={locked} onClick={()=>connect('GOOGLE')}>
          Connect Google Calendar
        </button>
        <button type="button" style={{...button,textAlign:'left'}}
          disabled={locked} onClick={()=>connect('MICROSOFT')}>
          Connect Microsoft Outlook
        </button>
      </div>
      {active.map(row=><div key={row.connection_id}
        style={{display:'flex',gap:8,alignItems:'center',justifyContent:'space-between'}}>
        <strong style={{fontSize:12,color:'#166534',WebkitTextFillColor:'#166534'}}>
          {row.provider==='GOOGLE'?'Google Calendar':'Microsoft Outlook'} · Connected
        </strong>
        <button type="button" disabled={locked}
          onClick={()=>revoke(row)}
          style={{...button,minHeight:32,padding:'5px 9px'}}>Disconnect</button>
      </div>)}
      {view.status==='VERIFIED' && active.length===0 &&
        <p role="status" style={{margin:0,color:secondary,fontSize:12}}>
          No active calendar connection verified for this principal.</p>}
      {view.message && <p role={blocked?'alert':'status'}
        style={{margin:0,color:blocked?'#991b1b':'#475569',
          WebkitTextFillColor:blocked?'#991b1b':'#475569',
          fontSize:12,lineHeight:1.4,textTransform:'none',
          letterSpacing:'normal'}}>{view.message}</p>}
      <button type="button" onClick={reload} disabled={locked}
        style={{...button,minHeight:32,justifySelf:'start',padding:'5px 9px'}}>
        Refresh connections
      </button>
      <small style={{color:'#475569',lineHeight:1.4,
        textTransform:'none',letterSpacing:'normal'}}>
        Interview invitations and candidate responses are verified separately.
      </small>
    </div>}
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrCalendarConnectionEnrollment.jsx
 * VERSION: v1.3.0-HR21-HEADER-CALENDAR-UTILITY
 * AUTHORITY BOUNDARY: Authenticated Python EOS has final enrollment authority.
 * TENANT POSTURE: Exact shell principal and tenant callback binding.
 * FAIL-CLOSED POSTURE: Missing state, PKCE, source or credentials never connect.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
