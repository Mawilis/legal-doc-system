/**
 * TITLE: WILSY OS HR20 Candidate Immutable Activity Timeline
 * VERSION: v1.1.0-HR20-COMPACT-ACTIVITY-DIAGNOSTICS
 * AUTHORITY: WILSY OS Platform Engineering
 * EPITOME: View one authorized application's immutable EOS candidate events, without disclosing encrypted applicant information.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCandidateActivityTimeline.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, hrService.js and Python EOS hiring lifecycle event reader.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.1.0-HR20-COMPACT-ACTIVITY-DIAGNOSTICS gives compact on-demand activity rows and actionable status-specific diagnostics without retries that mutate records.
 * HISTORICAL CHANGELOG: v1.0.0-HR20-EXACT-TENANT-LEDGER-TIMELINE mounts bounded, scoped, paginated source event history and exact read/error states.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Never requests or displays names, contact, decrypted PII, event snapshots or unverified chats.
 * TENANT BOUNDARY: Authenticated exact-tenant source and candidate IDs; stale reads discarded on scope change.
 * AUTHORITY BOUNDARY: Read-only projection. EOS owns IAM, event issuance, stage transitions and approvals.
 * FINANCIAL AUTHORITY BOUNDARY: No financial operations; Kennel EOS exclusively owns execution.
 */
import React, { useEffect, useState } from 'react';
import hrService from '../../services/hrService';

const INK='#173451';
const NEUTRAL='#405a76';
const RED='#991b1b';
const AMBER='#92400e';
const ACTION='#173c70';

const formatOccurredAt = (value) => {
  if (typeof value !== 'string') return 'Time not available';
  const date=new Date(value);
  return Number.isNaN(date.getTime()) ? 'Time not available'
    : date.toLocaleString(undefined,{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'});
};

const titleFor = (action) => {
  const names={
    CANDIDATE_CREATED:'Application registered',
    CANDIDATE_SCREENING:'Screening recorded',
    CANDIDATE_INTERVIEW:'Moved to interview',
    CANDIDATE_REFERENCE_CHECK:'Reference check recorded',
    CANDIDATE_SELECTED:'Selection recorded',
    CANDIDATE_DECLINED:'Application declined',
    CANDIDATE_WITHDRAWN:'Application withdrawn',
  };
  return names[action] || 'Recorded candidate event';
};

/**
 * @description Display immutable candidate-stage events from authenticated EOS readback.
 * @param {{tenantId:string,scopeKey:string,candidate:object}} props - Current authorized candidate identity and scope.
 * @returns {JSX.Element} Accessible read-only event timeline with bounded pagination.
 */
export default function HrCandidateActivityTimeline({tenantId,scopeKey,candidate}) {
  const candidateId=candidate?.candidate_id;
  const revision=candidate?.revision;
  const [offset,setOffset]=useState(0);
  const [refresh,setRefresh]=useState(0);
  const [expanded,setExpanded]=useState(false);
  const [read,setRead]=useState({state:'IDLE',rows:[],total:0,hasMore:false,offset:0,scopeKey:null,candidateId:null,diagnostic:null});
  useEffect(()=>{
    let alive=true;
    if(!expanded)return ()=>{alive=false;};
    if(!tenantId||!scopeKey||!candidateId){
      setRead({state:'DENIED',rows:[],total:0,hasMore:false,offset:0,scopeKey,candidateId,diagnostic:null});
      return ()=>{alive=false;};
    }
    const expectedScope=scopeKey, expectedCandidate=candidateId;
    setRead({state:'PENDING',rows:[],total:0,hasMore:false,offset,scopeKey:expectedScope,candidateId:expectedCandidate,diagnostic:null});
    (async()=>{
      try {
        const page=await hrService.getHiringCandidateActivity(expectedCandidate,tenantId,{limit:20,offset});
        if(!alive)return;
        setRead({state:'VERIFIED',rows:page.items,total:page.total,hasMore:page.hasMore,offset,
          scopeKey:expectedScope,candidateId:expectedCandidate,diagnostic:null});
      } catch(error) {
        if(!alive)return;
        const status=Number(error?.response?.status||error?.status||0);
        const code=String(error?.response?.data?.detail||error?.code||'').slice(0,100);
        const diagnostic=status===404?'ROUTE_MISSING'
          :status===401||status===403?'ACCESS_DENIED'
          :status===502||code==='HR_CANDIDATE_ACTIVITY_SOURCE_INVALID'?'INVALID_SOURCE'
          :status===503?'SERVICE_UNAVAILABLE':'NETWORK_OR_RUNTIME';
        setRead({state:diagnostic==='ACCESS_DENIED'?'DENIED':'UNAVAILABLE',
          rows:[],total:0,hasMore:false,offset,scopeKey:expectedScope,candidateId:expectedCandidate,
          diagnostic});
      }
    })();
    return ()=>{alive=false;};
  },[tenantId,scopeKey,candidateId,revision,offset,refresh,expanded]);

  const current=read.scopeKey===scopeKey&&read.candidateId===candidateId;
  const state=!expanded?'IDLE':current?read.state:'PENDING';
  const message=read.diagnostic==='ROUTE_MISSING'
    ? 'Activity service is not available in the running EOS version. Restart the existing backend after synchronizing its source.'
    :read.diagnostic==='INVALID_SOURCE'
      ? 'Activity was returned in an unexpected format. The record was not changed.'
      :read.diagnostic==='SERVICE_UNAVAILABLE'
        ? 'The activity service cannot read its records right now.'
        : 'Activity could not be loaded. Check the current network request.';
  return <section aria-label="Application activity" style={{gridColumn:'1 / -1',minWidth:0,
    background:'#fff',borderTop:'1px solid #d6e1ec',padding:'7px 0',display:'grid',gap:8}}>
    <div style={{display:'flex',alignItems:'center',gap:8,justifyContent:'space-between',flexWrap:'wrap'}}>
      <strong style={{fontSize:13,fontWeight:750,color:INK,WebkitTextFillColor:INK}}>Activity history</strong>
      <div style={{display:'flex',gap:7,flexWrap:'wrap'}}>
        {expanded && <button type="button" onClick={()=>setRefresh(v=>v+1)} disabled={state==='PENDING'}
          style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid #a9bed5',
            background:'#fff',color:ACTION,WebkitTextFillColor:ACTION,fontSize:12,fontWeight:700}}>Refresh</button>}
        <button type="button" aria-expanded={expanded} onClick={()=>setExpanded(value=>!value)}
          style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid #a9bed5',
            background:'#fff',color:ACTION,WebkitTextFillColor:ACTION,fontSize:12,fontWeight:750}}>
          {expanded?'Hide history':'View history'}
        </button>
      </div>
    </div>
    {expanded && <>
      {state==='PENDING'&&<p role="status" style={{fontSize:12,color:AMBER,WebkitTextFillColor:AMBER}}>Loading activity…</p>}
      {state==='DENIED'&&<p role="alert" style={{fontSize:12,color:RED,WebkitTextFillColor:RED}}>
        This session is not permitted to view activity.
      </p>}
      {state==='UNAVAILABLE'&&<p role="alert" style={{fontSize:12,color:RED,WebkitTextFillColor:RED}}>
        {message}
      </p>}
      {state==='VERIFIED'&&read.total===0&&<p role="status" style={{fontSize:12,color:NEUTRAL,WebkitTextFillColor:NEUTRAL}}>
        No stage changes recorded.
      </p>}
      {state==='VERIFIED'&&read.rows.length>0&&<ol style={{margin:0,padding:'0 0 0 20px',display:'grid',gap:6}}>
        {read.rows.map(row=><li key={row.event_id} style={{padding:'4px 0 6px',borderBottom:'1px solid #e3eaf2'}}>
          <div style={{display:'flex',alignItems:'baseline',flexWrap:'wrap',gap:9}}>
            <strong style={{fontSize:12,color:INK,WebkitTextFillColor:INK}}>{titleFor(row.action)}</strong>
            <time style={{fontSize:12,color:NEUTRAL,WebkitTextFillColor:NEUTRAL}}>{formatOccurredAt(row.occurred_at)}</time>
          </div>
        </li>)}
      </ol>}
      {state==='VERIFIED'&&read.total>0&&<footer style={{display:'flex',alignItems:'center',gap:9,flexWrap:'wrap',fontSize:12,color:NEUTRAL}}>
        <span>{read.offset+1}–{read.offset+read.rows.length} of {read.total}</span>
        <button type="button" disabled={offset===0} onClick={()=>setOffset(value=>Math.max(0,value-20))}
          style={{minHeight:34,padding:'5px 10px',border:'1px solid #a9bed5',borderRadius:7,background:'#fff',color:ACTION}}>Previous</button>
        <button type="button" disabled={!read.hasMore} onClick={()=>setOffset(value=>value+20)}
          style={{minHeight:34,padding:'5px 10px',border:'1px solid #a9bed5',borderRadius:7,background:'#fff',color:ACTION}}>Next</button>
      </footer>}
    </>}
  </section>;
}

/**
 * ARTIFACT: client/src/components/hr/HrCandidateActivityTimeline.jsx
 * VERSION: v1.1.0-HR20-COMPACT-ACTIVITY-DIAGNOSTICS
 * AUTHORITY BOUNDARY: Read-only authorized EOS event metadata, never new business state.
 * TENANT POSTURE: All reads bound to tenant, candidate and current scope; stale results withheld.
 * FAIL-CLOSED POSTURE: Denied/unavailable sources never display cached events as verified.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
