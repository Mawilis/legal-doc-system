/**
 * TITLE: WILSY OS Independent Interview Panel Recommendation
 * VERSION: v1.0.0-EXACT-SCORECARD-RECOMMENDATION
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Let the authenticated assigned reviewer submit one independent,
 *          immutable recommendation against their own exact-revision scorecard.
 * TENANT BOUNDARY: Exact tenant, candidate, interview and revision.
 * AUTHORITY BOUNDARY: EOS authenticates the actor and validates panel membership.
 * FAIL-CLOSED: No proxy recommendation, scorecard reuse, inferred consensus or completion.
 */
import React, {useEffect, useRef, useState} from 'react';
import * as hrService from '../../services/hrService';

const control = {
  minHeight:38, padding:'7px 10px', border:'1px solid #9fb4ca',
  borderRadius:8, background:'#fff', color:'#17324f', fontSize:13,
  fontWeight:600, width:'100%', boxSizing:'border-box',
};

export default function HrInterviewPanelRecommendation({
  tenantId, candidateId, principalId, scopeKey, interview, scorecard,
}) {
  const [items,setItems]=useState([]);
  const [readState,setReadState]=useState('PENDING');
  const [choice,setChoice]=useState('ADVANCE');
  const [reason,setReason]=useState('');
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  const generation=useRef(0);
  const commandKey=useRef(null);
  const assigned=Boolean(tenantId&&candidateId&&principalId&&scopeKey
    &&interview?.status==='IN_PROGRESS'
    &&interview?.booking?.panel_principal_ids?.includes(principalId)
    &&scorecard?.tenant_id===tenantId
    &&scorecard?.candidate_id===candidateId
    &&scorecard?.interview_id===interview?.interview_id
    &&scorecard?.interview_revision===interview?.revision
    &&scorecard?.reviewer_principal_id===principalId
    &&/^IRS-[A-F0-9]{32}$/.test(scorecard?.scorecard_id||'')
    &&/^[a-f0-9]{128}$/.test(scorecard?.fingerprint||''));

  const refresh=async()=>{
    if(!assigned)return;
    const current=++generation.current;
    setReadState('PENDING');setMessage('');
    const source=await hrService.getHiringInterviewRecommendations(
      candidateId,interview.interview_id,tenantId);
    if(current!==generation.current)return;
    if(!Array.isArray(source.items)
      ||source.items.some(row=>row.interview_revision!==interview.revision
        ||row.candidate_revision!==interview.candidate_revision
        ||!interview.booking.panel_principal_ids.includes(row.reviewer_principal_id))){
      setItems([]);setReadState('UNAVAILABLE');
      setMessage('Recommendation evidence does not match the current interview revision. Refresh the interview source.');
      return;
    }
    setItems(source.items);setReadState('VERIFIED');
  };

  useEffect(()=>{
    const current=++generation.current;
    setItems([]);setReadState('PENDING');setMessage('');
    commandKey.current=null;
    if(assigned){
      hrService.getHiringInterviewRecommendations(candidateId,interview.interview_id,tenantId)
        .then(source=>{
          if(current!==generation.current)return;
          if(!Array.isArray(source.items)
            ||source.items.some(row=>row.interview_revision!==interview.revision
              ||row.candidate_revision!==interview.candidate_revision
              ||!interview.booking.panel_principal_ids.includes(row.reviewer_principal_id))){
            setReadState('UNAVAILABLE');
            setMessage('Recommendation evidence does not match the current interview revision.');
            return;
          }
          setItems(source.items);setReadState('VERIFIED');
        }).catch(error=>{
          if(current!==generation.current)return;
          setReadState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
          setMessage('EOS recommendation evidence is unavailable. No recommendation was submitted.');
        });
    }
    return()=>{generation.current+=1;};
  },[assigned,tenantId,candidateId,principalId,scopeKey,interview?.interview_id,
    interview?.revision,interview?.candidate_revision,scorecard?.scorecard_id]);

  if(!assigned)return null;
  const own=items.find(row=>row.reviewer_principal_id===principalId
    &&row.scorecard_id===scorecard.scorecard_id
    &&row.scorecard_fingerprint===scorecard.fingerprint
    &&row.interview_revision===interview.revision
    &&row.candidate_revision===interview.candidate_revision);
  const submit=async()=>{
    if(busy||readState!=='VERIFIED'||own||!reason.trim()||reason.trim().length>120)return;
    const current=generation.current;
    setBusy(true);setMessage('');
    try{
      if(!commandKey.current)commandKey.current=crypto.randomUUID();
      const body={scorecard_id:scorecard.scorecard_id,recommendation:choice,
        reason_code:reason.trim()};
      const receipt=await hrService.recordHiringInterviewRecommendation(
        candidateId,interview.interview_id,body,tenantId,commandKey.current);
      if(current!==generation.current)return;
      const source=await hrService.getHiringInterviewRecommendations(
        candidateId,interview.interview_id,tenantId);
      if(current!==generation.current)return;
      const stored=source.items.find(row=>row.tenant_id===tenantId
        &&row.candidate_id===candidateId&&row.interview_id===interview.interview_id
        &&row.interview_revision===interview.revision
        &&row.candidate_revision===interview.candidate_revision
        &&row.reviewer_principal_id===principalId
        &&row.scorecard_id===scorecard.scorecard_id
        &&row.scorecard_fingerprint===scorecard.fingerprint
        &&row.recommendation===choice&&row.reason_code===reason.trim()
        &&row.fingerprint===receipt?.fingerprint);
      if(!stored)throw new Error('EOS recommendation readback did not match the submitted reviewer, scorecard and interview revision.');
      setItems(source.items);setReadState('VERIFIED');
      setMessage('Your independent recommendation is recorded and verified in EOS.');
      commandKey.current=null;
    }catch(error){
      if(current===generation.current){
        setMessage(error?.response?.data?.detail||error?.message
          ||'Recommendation was not verified. Review the current EOS source before retrying.');
        if(error?.response?.status===409)commandKey.current=null;
      }
    }finally{if(current===generation.current)setBusy(false);}
  };

  const tone=readState==='DENIED'||readState==='UNAVAILABLE'
    ?{bg:'#fef2f2',border:'#b91c1c',ink:'#991b1b'}
    :own?{bg:'#ecfdf3',border:'#15803d',ink:'#14532d'}
      :{bg:'#fffbeb',border:'#a16207',ink:'#713f12'};
  return <section aria-label="My independent panel recommendation"
    data-testid="interview-panel-recommendation"
    data-wilsy-panel-recommendation={own?'verified':readState.toLowerCase()}
    style={{marginTop:8,padding:12,border:'1px solid '+tone.border,
      borderRadius:9,background:tone.bg,color:tone.ink,display:'grid',gap:8}}>
    <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
      <strong style={{color:tone.ink}}>My independent recommendation</strong>
      <span role="status" style={{fontSize:12,fontWeight:700,color:tone.ink}}>
        {readState==='PENDING'?'Checking EOS…':readState==='DENIED'?'Access denied'
          :readState==='UNAVAILABLE'?'Source unavailable':own?'Verified in EOS':'Your response required'}
      </span>
    </div>
    {own?<p style={{margin:0,fontSize:13,lineHeight:1.5}}>
      Your {own.recommendation} recommendation is recorded against scorecard {own.scorecard_id}.
      This is your individual assessment, not the panel’s collective outcome.
    </p>:readState==='VERIFIED'&&<div style={{display:'grid',gap:8}}>
      <label style={{fontSize:12,fontWeight:700}}>Your recommendation
        <select aria-label="Your recommendation" value={choice} onChange={e=>setChoice(e.target.value)} style={control}>
          <option value="ADVANCE">Advance</option><option value="HOLD">Hold</option>
          <option value="DECLINE">Decline</option>
        </select>
      </label>
      <label style={{fontSize:12,fontWeight:700}}>Reason supporting your recommendation
        <textarea aria-label="Reason supporting your recommendation" value={reason}
          maxLength={120} rows={2} onChange={e=>{setReason(e.target.value);commandKey.current=null;}}
          placeholder="Enter a concise, evidence-based reason (maximum 120 characters)."
          style={{...control,minHeight:64,resize:'vertical'}}/>
      </label>
      <button type="button" disabled={busy||!reason.trim()||reason.trim().length>120}
        onClick={()=>void submit()} style={{...control,width:'fit-content',
          minWidth:190,background:'#173c70',color:'#fff',borderColor:'#173c70',
          fontWeight:800,cursor:busy?'wait':'pointer'}}>
        {busy?'Submitting…':'Submit my recommendation'}
      </button>
    </div>}
    {message&&<p role="status" style={{margin:0,fontSize:12,color:tone.ink}}>{message}</p>}
    {readState!=='PENDING'&&<button type="button" onClick={()=>void refresh().catch(()=>{
      setReadState('UNAVAILABLE');setMessage('Could not refresh EOS recommendation evidence.');
    })} disabled={busy} style={{...control,width:'fit-content',minHeight:32,fontSize:12}}>
      Refresh recommendation status
    </button>}
    <p style={{margin:0,fontSize:11,lineHeight:1.45,color:tone.ink}}>
      Only your signed-in assigned panel identity can submit this immutable recommendation.
      Every other panel member must submit their own recommendation separately.
    </p>
  </section>;
}
