/**
 * TITLE: WILSY OS Interviewer and Panel Recommendation Workflow
 * VERSION: v1.4.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * CHANGELOG: v1.4.0-COMPLETED-REVISION-EVIDENCE-CORRELATION resolves immutable panel scorecards and recommendations against the pre-completion revision accepted by the EOS completion gate, while retaining current-revision late evidence as a separate fallback.
 * CHANGELOG: v1.2.0-COMPLETED-EVIDENCE-RECONCILIATION restores the assigned reviewer's exact-revision recommendation action for legacy completed sessions with missing scorecard evidence; EOS remains the immutable audit/readback authority.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Display each assigned interviewer and exact-revision scorecard /
 *          recommendation state; allow only the authenticated reviewer to act.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewPanelRecommendations.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and hrService.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No reviewer can act for another reviewer.
 * TENANT BOUNDARY: Exact tenant, candidate, interview and revision.
 * AUTHORITY BOUNDARY: EOS authenticates own reviewer identity and verifies
 *                     assigned panel, current candidate and sealed scorecard.
 * FINANCIAL AUTHORITY BOUNDARY: No offer or compensation authority.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import * as hrService from '../../services/hrService';
import { findInterviewRecommendation,findInterviewScorecard,isInterviewEvidenceRevision } from './interviewScorecardEvidence.js';
import './HrInterviewPanelRecommendations.css';

const button={minHeight:40,padding:'8px 14px',border:'1px solid #12345a',
  borderRadius:7,backgroundColor:'#12345a',color:'#ffffff',WebkitTextFillColor:'#ffffff',
  fontSize:14,fontWeight:750,lineHeight:1.25,cursor:'pointer',opacity:1,
  appearance:'none',textShadow:'none'};
const field={minHeight:40,padding:'8px 10px',border:'1px solid #6b829d',
  borderRadius:7,backgroundColor:'#ffffff',color:'#173451',fontSize:14,
  WebkitTextFillColor:'#173451',fontWeight:600};
const recommendationAction={
  ADVANCE:'Advance candidate',
  HOLD:'Request further interview',
  DECLINE:'Do not advance',
};

/**
 * @description Source-backed single-interviewer or multi-reviewer evidence workflow.
 * @param {Object} props - Exact tenant, candidate, interview and sealed scorecards.
 * @returns {React.ReactElement} Panel evidence rows and own-review action only.
 */
export default function HrInterviewPanelRecommendations({
  tenantId,candidateId,principalId,scopeKey,interview,scorecards=[],
}) {
  const [recommendations,setRecommendations]=useState([]);
  const [names,setNames]=useState({});
  const [readState,setReadState]=useState('PENDING');
  const [nameState,setNameState]=useState('PENDING');
  const [choice,setChoice]=useState('ADVANCE');
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  const fence=useRef(0);
  const key=useRef(null);
  const panel=interview?.booking?.panel_principal_ids||[];
  const interviewId=interview?.interview_id;
  const revision=interview?.revision;
  const current=Boolean(tenantId&&candidateId&&principalId&&scopeKey
    &&interviewId&&Number.isSafeInteger(revision)&&revision>0
    &&Array.isArray(panel)&&panel.length>0&&new Set(panel).size===panel.length);

  const refresh=useCallback(async()=>{
    if(!current)return;
    const generation=fence.current;
    setReadState('PENDING');
    const source=await hrService.getHiringInterviewRecommendations(
      candidateId,interviewId,tenantId,
    );
    if(generation!==fence.current)return;
    setRecommendations(source.items);
    setReadState('VERIFIED');
  },[current,candidateId,interviewId,tenantId]);

  useEffect(()=>{
    const generation=++fence.current;
    setRecommendations([]);
    setNames({});
    setReadState('PENDING');
    setNameState('PENDING');
    setMessage('');
    key.current=null;
    if(!current)return ()=>{fence.current+=1;};
    Promise.resolve().then(()=>hrService.getHiringInterviewRecommendations(candidateId,interviewId,tenantId))
      .then(source=>{
        if(generation!==fence.current)return;
        setRecommendations(source.items);
        setReadState('VERIFIED');
      })
      .catch(error=>{
        if(generation!==fence.current)return;
        setReadState(error?.response?.status===403?'DENIED':'UNAVAILABLE');
      });
    // Names are disclosed only by the existing EOS-authorized directory.
    // Missing names never remove an assigned reviewer from the panel roster.
    Promise.resolve().then(()=>hrService.listHiringInterviewPanelOptions(candidateId,tenantId,principalId))
      .then(page=>{
        if(generation!==fence.current)return;
        const resolved={};
        for(const row of page.items||[]){
          if(panel.includes(row.principal_id)
            &&typeof row.first_name==='string'&&typeof row.last_name==='string'){
            resolved[row.principal_id]=row.first_name+' '+row.last_name;
          }
        }
        setNames(resolved);
        setNameState('VERIFIED');
      })
      .catch(()=>{
        if(generation===fence.current)setNameState('UNAVAILABLE');
      });
    return ()=>{fence.current+=1;};
  },[current,candidateId,interviewId,tenantId,principalId,scopeKey,revision]);

  const ownRecommendation=findInterviewRecommendation(recommendations,{
    tenantId,candidateId,interview,reviewerPrincipalId:principalId,
  });
  const ownScorecard=findInterviewScorecard(scorecards,{
    tenantId,candidateId,interview,reviewerPrincipalId:principalId,
    scorecardId:ownRecommendation?.scorecard_id,
    scorecardFingerprint:ownRecommendation?.scorecard_fingerprint,
  });
  const canRecommend=readState==='VERIFIED'
    &&['IN_PROGRESS','COMPLETED'].includes(interview?.status)
    &&panel.includes(principalId)&&Boolean(ownScorecard)&&!ownRecommendation
    &&(interview.status!=='COMPLETED'||ownScorecard.interview_revision===revision);

  const submit=async()=>{
    if(!canRecommend||busy)return;
    const generation=fence.current;
    setBusy(true);setMessage('');
    try{
      if(!key.current)key.current=crypto.randomUUID();
      const receipt=await hrService.recordHiringInterviewRecommendation(
        candidateId,interviewId,{
          scorecard_id:ownScorecard.scorecard_id,
          recommendation:choice,
          reason_code:'INDEPENDENT_ASSESSMENT_REVIEWED',
        },tenantId,key.current,
      );
      const source=await hrService.getHiringInterviewRecommendations(
        candidateId,interviewId,tenantId,
      );
      if(generation!==fence.current)return;
      const stored=source.items.find(row=>
        row.reviewer_principal_id===principalId
        &&row.interview_revision===ownScorecard.interview_revision
        &&row.scorecard_id===ownScorecard.scorecard_id
        &&row.scorecard_fingerprint===ownScorecard.fingerprint
        &&row.recommendation===choice
        &&row.fingerprint===receipt?.fingerprint);
      if(!stored)throw new Error('Your recommendation was not verified by EOS readback.');
      setRecommendations(source.items);
      setReadState('VERIFIED');
      setMessage('Your independent recommendation is recorded and verified.');
      key.current=null;
    }catch(error){
      if(generation===fence.current)setMessage(
        error?.response?.data?.detail||error?.message
        ||'Recommendation was not verified. Refresh the panel source before retrying.',
      );
    }finally{
      if(generation===fence.current)setBusy(false);
    }
  };

  if(!current)return null;
  const rows=panel.map((reviewer,index)=>{
    const recommendation=findInterviewRecommendation(recommendations,{
      tenantId,candidateId,interview,reviewerPrincipalId:reviewer,
    });
    const scorecard=findInterviewScorecard(scorecards,{
      tenantId,candidateId,interview,reviewerPrincipalId:reviewer,
      scorecardId:recommendation?.scorecard_id,
      scorecardFingerprint:recommendation?.scorecard_fingerprint,
    });
    return {reviewer,index,scorecard,recommendation};
  });
  const singleReviewer=panel.length===1;
  const complete=readState==='VERIFIED'&&rows.every(row=>row.scorecard&&row.recommendation
    &&row.recommendation.scorecard_id===row.scorecard.scorecard_id
    &&row.recommendation.scorecard_fingerprint===row.scorecard.fingerprint
    &&row.recommendation.interview_revision===row.scorecard.interview_revision
    &&isInterviewEvidenceRevision(interview,row.recommendation.interview_revision));
  // Completed legacy records may enter a narrowly scoped evidence-reconciliation
  // path. EOS records each late write against this exact immutable revision.
  const completedEvidenceException=readState==='VERIFIED'
    &&interview.status==='COMPLETED'&&!complete;
  const workflowLabel=singleReviewer
    ?'Assigned interviewer evidence':'Assigned panel recommendations';
  const heading=singleReviewer
    ?'Interviewer assessment and recommendation'
    :'Panel assessments and recommendations';
  const outstandingLabel=interview.status==='COMPLETED'
    ?'Interview completed · reviewer evidence outstanding'
    :singleReviewer?'Your assessment and recommendation outstanding'
      :'Panel action outstanding';
  const tone=readState==='VERIFIED'&&complete
    ?{background:'#effaf2',border:'#15803d',color:'#14532d'}
    :{background:'#fffbeb',border:'#a16207',color:'#713f12'};
  return <section aria-label={workflowLabel}
    data-testid="interview-panel-recommendation-workflow"
    style={{marginTop:12,padding:12,border:'1px solid #cbd5e1',borderRadius:9,
      background:'#fff',color:'#173451',display:'grid',gap:10}}>
    <div style={{display:'flex',justifyContent:'space-between',gap:10,flexWrap:'wrap'}}>
      <strong style={{fontSize:14}}>{heading}</strong>
      <span role="status" data-testid="panel-overall-status" style={{fontSize:12,fontWeight:750,
        padding:'4px 8px',borderRadius:6,border:'1px solid',
        backgroundColor:readState==='VERIFIED'?(complete?'#ecfdf5':'#fff7ed'):'#fef2f2',
        borderColor:readState==='VERIFIED'?(complete?'#10b981':'#fdba74'):'#fca5a5',
        color:readState==='VERIFIED'?(complete?'#047857':'#9a3412'):'#991b1b'}}>
        {readState==='PENDING'?'Checking EOS '+(singleReviewer?'interviewer':'panel')+' evidence…'
          :readState==='DENIED'?'Access denied'
          :readState==='UNAVAILABLE'?(singleReviewer?'Interviewer evidence unavailable':'Panel evidence unavailable')
          :complete?(singleReviewer?'Interviewer assessment verified':'All assigned reviewers verified')
          :completedEvidenceException?'Interview completed · reviewer evidence outstanding':outstandingLabel}
      </span>
    </div>
    {readState==='VERIFIED'&&rows.map(({reviewer,index,scorecard,recommendation})=>{
      const recommendationMatches=Boolean(scorecard&&recommendation
        &&recommendation.scorecard_id===scorecard.scorecard_id
        &&recommendation.scorecard_fingerprint===scorecard.fingerprint
        &&recommendation.interview_revision===scorecard.interview_revision
        &&isInterviewEvidenceRevision(interview,recommendation.interview_revision));
      const own=reviewer===principalId;
      const rowTone=recommendationMatches
        ?{color:'#047857',backgroundColor:'#ecfdf5',borderColor:'#10b981'}
        :own&&scorecard&&canRecommend
          ?{color:'#1d4ed8',backgroundColor:'#eff6ff',borderColor:'#93c5fd'}
          :scorecard
            ?{color:'#9a3412',backgroundColor:'#fff7ed',borderColor:'#fdba74'}
            :{color:'#991b1b',backgroundColor:'#fef2f2',borderColor:'#fca5a5'};
      return <div key={reviewer} data-testid={'panel-reviewer-'+index}
        style={{padding:'9px 10px',border:'1px solid #d7e1eb',borderRadius:8,
          display:'grid',gap:5}}>
        <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
          <strong style={{fontSize:13}}>{names[reviewer]||'Assigned reviewer '+(index+1)}
            {own?' · You':''}</strong>
          <span data-testid={'panel-reviewer-status-'+index} style={{fontSize:12,fontWeight:750,
            color:rowTone.color,backgroundColor:rowTone.backgroundColor,
            border:'1px solid '+rowTone.borderColor,borderRadius:6,padding:'3px 7px'}}> 
            {recommendationMatches?'Recommendation verified'
              :recommendation?'Recommendation does not match current scorecard'
              :own&&scorecard&&canRecommend?'Your recommendation ready to submit'
              :singleReviewer?'Your recommendation outstanding':'Recommendation outstanding'}
          </span>
        </div>
        <div style={{fontSize:12,color:'#425b73'}}>
          Verified scorecard: {scorecard?'Yes · '+scorecard.scorecard_id:'Not verified for this interview revision'}
        </div>
        {recommendationMatches&&<div data-testid={'panel-recommendation-value-'+index} style={{fontSize:12,color:recommendation.recommendation==='ADVANCE'?'#047857':recommendation.recommendation==='HOLD'?'#9a3412':'#991b1b',fontWeight:700}}>
          Independent recommendation: {recommendation.recommendation}
        </div>}
        {own&&!recommendationMatches&&['IN_PROGRESS','COMPLETED'].includes(interview.status)&&
          <div style={{display:'grid',gap:7,marginTop:3}}>
            {!scorecard&&<p style={{fontSize:12,color:'#92400e',margin:0}}>
              Complete and save your own approved assessment before submitting a recommendation.
            </p>}
            {scorecard&&readState==='VERIFIED'&&<div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
              <label style={{fontSize:12,fontWeight:650}}>Your recommendation
                <select aria-label="Your independent recommendation" value={choice}
                  onChange={event=>{setChoice(event.target.value);key.current=null;}}
                  disabled={busy} style={{...field,display:'block',marginTop:4}}>
                  <option value="ADVANCE">Advance</option>
                  <option value="HOLD">Hold</option>
                  <option value="DECLINE">Decline</option>
                </select>
              </label>
              <button type="button" data-testid="panel-recommendation-submit" className="hr-panel-primary-action" style={button} disabled={!canRecommend||busy}
                onClick={()=>void submit()}>
                {busy?'Submitting…':recommendationAction[choice]||'Submit recommendation'}
              </button>
            </div>}
          </div>}
      </div>;
    })}
    {completedEvidenceException&&<div role="status" data-testid="completed-interview-evidence-exception"
      style={{padding:'9px 10px',border:'1px solid #fdba74',borderRadius:7,
        background:'#fff7ed',color:'#9a3412',fontSize:12}}>
      The interview session is complete; {singleReviewer?'your assessment and recommendation remain':'reviewer assessments and recommendations remain'} outstanding for this exact revision. Only the assigned reviewer can add missing evidence. EOS records late submissions separately without rewriting the completed session.
    </div>}
    {readState==='PENDING'&&<p role="status" style={{fontSize:12}}>Loading assigned {singleReviewer?'interviewer':'panel members'} and their EOS evidence.</p>}
    {readState==='DENIED'&&<p role="alert" style={{fontSize:12,color:'#991b1b'}}>EOS denied access to assigned interviewer recommendation records. No recommendation status is inferred.</p>}
    {readState==='UNAVAILABLE'&&<p role="alert" style={{fontSize:12,color:'#991b1b'}}>The EOS recommendation source could not be verified. Refresh before taking action.</p>}
    {nameState==='UNAVAILABLE'&&<p style={{fontSize:11,color:'#526780'}}>Some assigned reviewer names could not be resolved from the authorized directory; their panel entries remain visible and no identity is guessed.</p>}
    {message&&<p role="status" style={{fontSize:12,color:message.includes('verified')?'#166534':'#991b1b'}}>{message}</p>}
    <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
      <span style={{fontSize:11,color:'#526780'}}>{singleReviewer
        ?'The assigned interviewer submits from their own authenticated identity. No delegated submission is permitted.'
        :'Each reviewer must submit from their own authenticated panel identity. You cannot submit for another reviewer.'}</span>
      <button type="button" className="hr-panel-refresh-action" style={{...button,background:'#fff',color:'#173c70',WebkitTextFillColor:'#173c70'}}
        disabled={readState==='PENDING'} onClick={()=>void refresh().catch(()=>{
          setReadState('UNAVAILABLE');setMessage((singleReviewer?'Interviewer':'Panel')+' evidence refresh failed.');
        })}>Refresh {singleReviewer?'interviewer':'panel'} evidence</button>
    </div>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewPanelRecommendations.jsx
 * VERSION: v1.4.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * AUTHORITY BOUNDARY: Own-principal recommendation command only; EOS owns all writes.
 * TENANT POSTURE: Exact tenant/candidate/interview/revision evidence.
 * FAIL-CLOSED POSTURE: Missing scorecard or recommendation readback remains outstanding.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
