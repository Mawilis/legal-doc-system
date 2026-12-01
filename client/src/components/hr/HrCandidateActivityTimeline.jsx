/**
 * TITLE: WILSY OS HR20 Candidate Immutable Activity Timeline
 * VERSION: v1.0.0-HR20-EXACT-TENANT-LEDGER-TIMELINE
 * AUTHORITY: WILSY OS Platform Engineering
 * EPITOME: View one authorized application's immutable EOS candidate events, without disclosing encrypted applicant information.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrCandidateActivityTimeline.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, hrService.js and Python EOS hiring lifecycle event reader.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.0-HR20-EXACT-TENANT-LEDGER-TIMELINE mounts bounded, scoped, paginated source event history and exact read/error states.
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
  const [read,setRead]=useState({state:'PENDING',rows:[],total:0,hasMore:false,offset:0,scopeKey:null,candidateId:null});
  useEffect(()=>{
    let alive=true;
    if(!tenantId||!scopeKey||!candidateId){
      setRead({state:'DENIED',rows:[],total:0,hasMore:false,offset:0,scopeKey,candidateId});
      return ()=>{alive=false;};
    }
    const expectedScope=scopeKey, expectedCandidate=candidateId;
    setRead({state:'PENDING',rows:[],total:0,hasMore:false,offset,scopeKey:expectedScope,candidateId:expectedCandidate});
    (async()=>{
      try {
        const page=await hrService.getHiringCandidateActivity(expectedCandidate,tenantId,{limit:20,offset});
        if(!alive)return;
        setRead({state:'VERIFIED',rows:page.items,total:page.total,hasMore:page.hasMore,offset,
          scopeKey:expectedScope,candidateId:expectedCandidate});
      } catch(error) {
        if(!alive)return;
        const status=error?.response?.status||error?.status;
        setRead({state:status===401||status===403?'DENIED':'UNAVAILABLE',
          rows:[],total:0,hasMore:false,offset,scopeKey:expectedScope,candidateId:expectedCandidate});
      }
    })();
    return ()=>{alive=false;};
  },[tenantId,scopeKey,candidateId,revision,offset,refresh]);

  const current=read.scopeKey===scopeKey&&read.candidateId===candidateId;
  const state=current?read.state:'PENDING';
  return <section aria-label="Verified application activity" style={{gridColumn:'1 / -1',minWidth:0,
    background:'#fff',border:'1px solid #cad7e6',borderRadius:9,padding:'12px 14px',display:'grid',gap:10}}>
    <header style={{display:'flex',flexWrap:'wrap',gap:8,alignItems:'center',justifyContent:'space-between'}}>
      <div>
        <h3 style={{fontSize:14,fontWeight:800,color:INK,WebkitTextFillColor:INK}}>Application activity</h3>
        <p style={{fontSize:12,color:NEUTRAL,WebkitTextFillColor:NEUTRAL,marginTop:3}}>
          Immutable EOS candidate-stage events only. Messages and interview conversations are separate protected records.
        </p>
      </div>
      <button type="button" onClick={()=>setRefresh(v=>v+1)} disabled={state==='PENDING'}
        style={{padding:'8px 12px',minHeight:40,borderRadius:8,border:'1px solid #9fb4cb',
          background:'#fff',color:ACTION,WebkitTextFillColor:ACTION,fontWeight:750,fontSize:12}}>
        Refresh activity
      </button>
    </header>
    {state==='PENDING'&&<p role="status" style={{fontSize:13,color:AMBER,WebkitTextFillColor:AMBER}}>
      Verifying candidate activity…
    </p>}
    {state==='DENIED'&&<p role="alert" style={{fontSize:13,color:RED,WebkitTextFillColor:RED}}>
      Activity is not authorized in this capacity or session.
    </p>}
    {state==='UNAVAILABLE'&&<p role="alert" style={{fontSize:13,color:RED,WebkitTextFillColor:RED}}>
      The activity source is unavailable. Refresh activity to retry without changing the candidate record.
    </p>}
    {state==='VERIFIED'&&read.total===0&&<p role="status" style={{fontSize:13,color:NEUTRAL,WebkitTextFillColor:NEUTRAL}}>
      No candidate-stage events were returned by the authorized ledger.
    </p>}
    {state==='VERIFIED'&&read.rows.length>0&&<ol style={{margin:0,paddingLeft:20,display:'grid',gap:10}}>
      {read.rows.map(row=><li key={row.event_id} style={{padding:'0 0 8px 4px',borderBottom:'1px solid #e3eaf2'}}>
        <strong style={{color:INK,WebkitTextFillColor:INK,fontSize:13}}>{titleFor(row.action)}</strong>
        <div style={{display:'flex',flexWrap:'wrap',gap:8,fontSize:12,color:NEUTRAL,WebkitTextFillColor:NEUTRAL,marginTop:3}}>
          <span>{formatOccurredAt(row.occurred_at)}</span>
          <span>Revision {row.revision}</span>
          <span title={row.event_id}>EOS recorded event</span>
        </div>
      </li>)}
    </ol>}
    {state==='VERIFIED'&&read.total>0&&<footer style={{display:'flex',flexWrap:'wrap',gap:8,alignItems:'center',justifyContent:'space-between'}}>
      <span style={{fontSize:12,color:NEUTRAL,WebkitTextFillColor:NEUTRAL}}>
        {read.offset+1}–{read.offset+read.rows.length} of {read.total} verified events
      </span>
      <div style={{display:'flex',gap:8}}>
        <button type="button" disabled={offset===0} onClick={()=>setOffset(v=>Math.max(0,v-20))}
          style={{minHeight:40,padding:'8px 12px',border:'1px solid #9fb4cb',borderRadius:8,
            background:'#fff',color:ACTION,fontWeight:750,fontSize:12}}>Previous</button>
        <button type="button" disabled={!read.hasMore} onClick={()=>setOffset(v=>v+20)}
          style={{minHeight:40,padding:'8px 12px',border:'1px solid #9fb4cb',borderRadius:8,
            background:'#fff',color:ACTION,fontWeight:750,fontSize:12}}>Next</button>
      </div>
    </footer>}
  </section>;
}

/**
 * ARTIFACT: client/src/components/hr/HrCandidateActivityTimeline.jsx
 * VERSION: v1.0.0-HR20-EXACT-TENANT-LEDGER-TIMELINE
 * AUTHORITY BOUNDARY: Read-only authorized EOS event metadata, never new business state.
 * TENANT POSTURE: All reads bound to tenant, candidate and current scope; stale results withheld.
 * FAIL-CLOSED POSTURE: Denied/unavailable sources never display cached events as verified.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
