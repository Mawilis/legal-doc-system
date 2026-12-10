/**
 * TITLE: WILSY OS Interview Calendar Connection Enrollment
 * VERSION: v1.2.0-GOOGLE-FIRST-CALENDAR-ENROLLMENT
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Operator-managed Google/Microsoft calendar consent with browser PKCE,
 *   independently authenticated EOS token custody and own-principal readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCalendarConnectionEnrollment.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard overview, hrService OAuth and Python EOS.
 * CERTIFICATION / UPDATE DATE: 2026-12-10
 * CHANGELOG: v1.2.0-GOOGLE-FIRST-CALENDAR-ENROLLMENT prioritizes Google consent, defers Microsoft enrollment and preserves existing connection management and callback validation.
 * HISTORICAL CHANGELOG: v1.1.0-CALENDAR-CONFIGURATION-ERROR-SEMANTICS distinguishes configuration and source failures from neutral headings and verified connections using explicit semantic foregrounds.
 * HISTORICAL CHANGELOG: v1.0.0-HR21-GOVERNED-BROWSER-CALENDAR-ENROLLMENT provides session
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
  if(code==='CALENDAR_CONNECTION_NOT_CONFIGURED')
    return 'Calendar connection storage is not configured in EOS. Administrator: provision the calendar KMS key and Mongo connection.';
  if(code==='CALENDAR_OAUTH_CLIENT_NOT_CONFIGURED')
    return 'Calendar OAuth credentials are missing. Administrator: configure the selected provider client ID and secret.';
  if(code==='CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED')
    return 'Calendar OAuth callback is not configured. Administrator: register the exact HTTPS redirect URI.';
  if(code==='CALENDAR_KMS_UNAVAILABLE')
    return 'Calendar credential encryption is unavailable. Administrator: verify KMS access.';
  if(typeof code==='string' && code.includes('NOT_CONFIGURED'))
    return 'Calendar provider configuration is incomplete. Administrator action required.';
  if(error?.response?.status>=500)
    return 'Calendar connection could not be verified. No provider consent or synchronization is claimed.';
  return 'Calendar authorization could not be confirmed. Restart consent using your current WILSY session.';
};

/**
 * @description Render self-managed provider consent for one current EOS principal.
 *   This module receives identity only from the existing authenticated shell.
 */
export default function HrCalendarConnectionEnrollment({tenantId,principalId}) {
  const [view,setView]=useState({status:'PENDING',items:[],message:''});
  const fence=useRef(0);
  const busy=useRef(false);
  const allowed=Boolean(tenantId&&principalId);

  const reload=useCallback(async()=>{
    const generation=++fence.current;
    setView(v=>({...v,status:'PENDING'}));
    try{
      const page=await listHiringCalendarConnections(tenantId,principalId);
      if(generation===fence.current)
        setView(v=>({...v,status:'VERIFIED',items:page.items}));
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
    if(!isCallback){reload();return ()=>{fence.current+=1;};}
    const state=query.get('state')||'';
    const code=query.get('code')||'';
    const denied=query.get('error')||'';
    // OAuth codes must not linger in URL, copied links or navigation history.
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
      setView({status:'UNAVAILABLE',items:[],
        message:'Calendar callback did not match your active WILSY session. No connection was recorded.'});
      return ()=>{fence.current+=1;};
    }
    if(denied || !code){
      setView({status:'UNAVAILABLE',items:[],
        message:'Calendar consent was declined or incomplete. No connection was recorded.'});
      return ()=>{fence.current+=1;};
    }
    let cancelled=false;
    setView(v=>({...v,status:'PENDING',message:'Verifying provider consent…'}));
    completeHiringCalendarAuthorization(
      pending.provider,state,code,pending.verifier,tenantId,principalId,
    ).then(()=>{
      if(cancelled)return;
      setView(v=>({...v,message:'Calendar connection recorded and verified by EOS.'}));
      return reload();
    }).catch(error=>{
      if(cancelled)return;
      setView({status:'UNAVAILABLE',items:[],message:errorText(error)});
    });
    return ()=>{cancelled=true;fence.current+=1;};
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
  const googleConnected=view.status==='VERIFIED'&&active.some(row=>row.provider==='GOOGLE');
  const family=['DENIED','UNAVAILABLE'].includes(view.status)?'danger':locked?'progress':view.status==='VERIFIED'?'success':'neutral';
  const tone={danger:'var(--wilsy-status-danger-text,#991b1b)',progress:'var(--wilsy-status-progress-text,#6b21a8)',success:'var(--wilsy-status-success-text,#166534)',neutral:'var(--wilsy-status-neutral-text,#334155)'}[family];
  return <section aria-label="Interview calendar connections"
    style={{background:'#f8fbff',border:'1px solid #bdcfe4',borderRadius:10,
      padding:'10px 12px',display:'grid',gap:8,marginBottom:6,color:'#163654'}}>
    <div style={{display:'flex',alignItems:'center',gap:10,flexWrap:'wrap',
      justifyContent:'space-between'}}>
      <div style={{display:'grid',gap:3}}>
        <span data-wilsy-status-family="neutral" style={{fontSize:13,fontWeight:750,color:'var(--wilsy-status-neutral-text,#334155)'}}>Interview calendars</span>
        <span style={{fontSize:12,color:secondary}}>
          Authorize your calendar for interview availability and event synchronization.
        </span>
      </div>
      <button type="button" onClick={reload} disabled={locked} style={button}>
        {locked?'Verifying…':'Refresh connections'}
      </button>
    </div>
    <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
      {!googleConnected&&<button type="button" className="wilsyInterviewScheduleAction" data-wilsy-calendar-primary="true"
        style={{...button,display:'inline-flex',alignItems:'center',gap:10,minHeight:44,
          background:'#174078',color:'#fff',WebkitTextFillColor:'#fff',padding:'10px 16px'}}
        disabled={locked} onClick={()=>connect('GOOGLE')}>
        <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
          <rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4M17 3v4M3 10h18M8 15l3 3 5-5"/>
        </svg>
        {view.status==='WORKING'?'Opening Google consent…':'Connect Google Calendar'}
      </button>}
      <span data-wilsy-status-family="neutral" style={{fontSize:12,alignSelf:'center'}}>Microsoft Outlook · Future release</span>
    </div>
    {view.status==='VERIFIED' && active.length===0 &&
      <p role="status" data-wilsy-status-family="attention" style={{fontSize:12,color:'var(--wilsy-status-attention-text,#92400e)'}}>
        No active calendar connection verified for this principal.</p>}
    {active.map(row=><div key={row.connection_id}
      style={{display:'flex',alignItems:'center',flexWrap:'wrap',gap:8}}>
      <span data-wilsy-status-family="success" style={{fontSize:12,fontWeight:750,color:'var(--wilsy-status-success-text,#166534)'}}>
        {row.provider==='GOOGLE'?'Google Calendar':'Microsoft Outlook'} · Connected
      </span>
      <button type="button" disabled={locked} style={button}
        onClick={()=>revoke(row)}>Disconnect</button>
    </div>)}
    {view.message && <p role={family==='danger'?'alert':'status'} data-wilsy-status-family={family}
      style={{color:tone,WebkitTextFillColor:tone,
        fontSize:12,lineHeight:1.5,fontWeight:650}}>{view.message}</p>}
    <small style={{fontSize:12,color:secondary}}>
      Calendar consent and event verification are separate.
    </small>
  </section>;
}
/* ARTIFACT: client/src/components/hr/HrCalendarConnectionEnrollment.jsx
 * VERSION: v1.2.0-GOOGLE-FIRST-CALENDAR-ENROLLMENT
 * AUTHORITY BOUNDARY: Authenticated Python EOS has final enrollment authority.
 * TENANT POSTURE: Exact shell principal and tenant callback binding.
 * FAIL-CLOSED POSTURE: Missing state, PKCE, source or credentials never connect.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
