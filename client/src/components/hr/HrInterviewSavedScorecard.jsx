/**
 * TITLE: WILSY OS Saved Interview Scorecard — Governed Decision Support
 * VERSION: v1.4.0-STATUS-COLOURED-SCORE-CHART
 * CHANGELOG: v1.4.0-STATUS-COLOURED-SCORE-CHART maps score bars, rating badges and the weighted total to accessible score-status colours; strong ratings render green while immutable EOS evidence remains read-only.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewSavedScorecard.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and immutable round-scorecard transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * CHANGELOG: v1.3.0-COMPLETED-REVISION-EVIDENCE-CORRELATION accepts the immediately preceding IN_PROGRESS scorecard revision after the terminal completion transition increments the session revision; the sealed record remains read-only.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA Section 19.
 * SECURITY / PRIVACY POSTURE: Candidate-scoped immutable assessment evidence; no edits, exports or cross-tenant reads.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Render exact sealed scorecard evidence as governed decision support.
 * TENANT BOUNDARY: Exact tenant, candidate, interview, reviewer and revision.
 * AUTHORITY BOUNDARY: Read-only. No scorecard writes or hiring decisions.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 * FAIL-CLOSED: Do not render partial or mismatched rubric/evidence.
 */
import React,{useEffect,useState} from 'react';
import * as hrService from '../../services/hrService';
import { isInterviewEvidenceRevision } from './interviewScorecardEvidence.js';

const ink='#17324f';
const scoreTone=rating=>rating>=4?'#16a34a':rating===3?'#d97706':rating===2?'#ea580c':'#dc2626';
const panel={border:'1px solid #cbd7e4',borderRadius:9,background:'#fff',padding:12};
const titleFor=criterion=>criterion.title||criterion.code.replaceAll('_',' ').replace(/\b\w/g,char=>char.toUpperCase());
const evidenceQuality=value=>{
  const text=String(value||'').trim();
  const action=/\b(led|built|designed|implemented|resolved|analysed|analyzed|tested|measured|reduced|improved|delivered|coordinated|identified|compared|prioritised|prioritized|validated|created|negotiated|presented|explained|managed|reviewed|deployed|recovered|established)\b/i.test(text);
  const outcome=/\b(result|outcome|impact|because|therefore|which led|reduced|increased|improved|delivered|measured|from \w+ to|\d+%|\d+\s+(users|days|weeks|months|systems|teams))\b/i.test(text);
  if(text.length<55)return {label:'Thin · needs strengthening',tone:'#9a3412',detail:'The recorded note is brief. Consider capturing the action taken and its observable result in future interviews.'};
  if(action&&outcome)return {label:'Specific & behavioural',tone:'#166534',detail:'The note includes an action and an outcome signal. This is a text-based coaching cue, not a judgement of evidence truth.'};
  return {label:'Somewhat general',tone:'#475569',detail:'The note contains some context but could be more explicit about the reviewer-observed action or outcome.'};
};
const anchorFor=(criterion,rating)=>{
  const anchors=criterion.anchors||{};
  const exact=anchors[String(rating)]??anchors[rating];
  if(typeof exact==='string'&&exact.trim())return {kind:'exact',text:exact};
  const lower=Object.keys(anchors).map(Number).filter(value=>Number.isInteger(value)&&value<rating).sort((a,b)=>b-a)[0];
  const upper=Object.keys(anchors).map(Number).filter(value=>Number.isInteger(value)&&value>rating).sort((a,b)=>a-b)[0];
  return {kind:'between',lower:lower?{rating:lower,text:anchors[String(lower)]}:null,
    upper:upper?{rating:upper,text:anchors[String(upper)]}:null};
};

export default function HrInterviewSavedScorecard({
  tenantId,candidateId,requisitionId,principalId,interview,scorecard,scopeKey,
}) {
  const [open,setOpen]=useState(false);
  const [state,setState]=useState('IDLE');
  const [plan,setPlan]=useState(null);
  const [savedCard,setSavedCard]=useState(null);
  const [error,setError]=useState('');
  useEffect(()=>{
    let active=true;
    if(!open)return ()=>{active=false;};
    setState('PENDING');setPlan(null);setSavedCard(null);setError('');
    if(!tenantId||!candidateId||!requisitionId||!principalId||!scopeKey
      ||scorecard?.tenant_id!==tenantId||scorecard?.candidate_id!==candidateId
      ||scorecard?.interview_id!==interview?.interview_id
      ||!isInterviewEvidenceRevision(interview,scorecard?.interview_revision)
      ||scorecard?.reviewer_principal_id!==principalId
      ||!/^IRS-[A-F0-9]{32}$/.test(scorecard?.scorecard_id||'')){
      setState('UNAVAILABLE');setError('Saved scorecard identity could not be verified for this interview.');
      return ()=>{active=false;};
    }
    Promise.all([
      hrService.getHiringInterviewRoundScorecard(candidateId,scorecard.scorecard_id,tenantId),
      hrService.getHiringInterviewPlans(requisitionId,tenantId),
    ]).then(([card,rows])=>{
      if(!active)return;
      const exact=card?.tenant_id===tenantId&&card?.candidate_id===candidateId
        &&card?.requisition_id===requisitionId
        &&card?.interview_id===interview.interview_id
        &&card?.interview_revision===scorecard.interview_revision
        &&isInterviewEvidenceRevision(interview,card?.interview_revision)
        &&card?.reviewer_principal_id===principalId
        &&card?.scorecard_id===scorecard.scorecard_id
        &&/^[a-f0-9]{128}$/.test(card?.fingerprint||'')
        &&/^IAP-[A-F0-9]{32}$/.test(card?.plan_id||'')
        &&Number.isSafeInteger(card?.plan_version)
        &&/^[a-f0-9]{128}$/.test(card?.plan_fingerprint||'')
        &&card?.schema==='wilsy.hr.interview_round_scorecard.v3'
        &&card?.version==='v1.2.0-HR21-STRUCTURED-OBSERVATION-LEDGER'
        &&Object.keys(card?.scores||{}).length===4
        &&Object.keys(card?.observations||{}).length===4;
      const match=rows.find(row=>row.tenant_id===tenantId
        &&row.requisition_id===requisitionId&&row.plan_id===card?.plan_id
        &&row.plan_version===card?.plan_version
        &&row.rubric_fingerprint===card?.plan_fingerprint
        &&row.status==='APPROVED'
        &&Array.isArray(row.criteria)&&row.criteria.length===4
        &&row.criteria.every(item=>Number.isInteger(card?.scores?.[item.code])
          &&card.scores[item.code]>=1&&card.scores[item.code]<=5
          &&typeof card.observations?.[item.code]==='string'
          &&card.observations[item.code].length>=20
          &&Number.isInteger(item.weight_basis_points)&&item.weight_basis_points>=0));
      if(!exact||!match){setState('UNAVAILABLE');setError('The exact approved assessment plan or sealed saved evidence could not be verified.');return;}
      const totalWeight=match.criteria.reduce((sum,item)=>sum+item.weight_basis_points,0);
      if(totalWeight!==10000){setState('UNAVAILABLE');setError('Approved rubric weights do not total 100%. The summary cannot be calculated safely.');return;}
      setSavedCard(card);setPlan(match);setState('VERIFIED');
    }).catch(err=>{
      if(!active)return;
      setState(err?.response?.status===403?'DENIED':'UNAVAILABLE');
      setError('The approved assessment plan or sealed scorecard is unavailable. Saved evidence has not been altered.');
    });
    return ()=>{active=false;};
  },[open,tenantId,candidateId,requisitionId,principalId,scopeKey,
    interview?.interview_id,interview?.revision,interview?.status,scorecard?.scorecard_id,
    scorecard?.tenant_id,scorecard?.candidate_id,scorecard?.interview_id,
    scorecard?.interview_revision,scorecard?.reviewer_principal_id]);

  const date=savedCard?.created_at?new Date(savedCard.created_at):null;
  const validDate=date&&!Number.isNaN(date.getTime());
  const weightedScore=state==='VERIFIED'
    ?plan.criteria.reduce((sum,item)=>sum+savedCard.scores[item.code]*item.weight_basis_points,0)/10000
    :null;
  const strongest=state==='VERIFIED'
    ?plan.criteria.filter(item=>savedCard.scores[item.code]===Math.max(...plan.criteria.map(row=>savedCard.scores[row.code])))
    :[];
  const overallText=weightedScore===null?'':weightedScore>=4.5
    ?'Strong evidence across the approved criteria. Highest signals: '+strongest.map(titleFor).join(' and ')+'.'
    :weightedScore>=3.5
      ?'Positive evidence across the approved criteria. Review the criterion-level observations and anchors before making a decision.'
      :weightedScore>=2.5
        ?'Mixed evidence across the approved criteria. Use the criterion-level observations to identify areas requiring further assessment.'
        :'The recorded ratings indicate material gaps against the approved criteria. Review the evidence and rubric anchors before deciding next steps.';
  return <section data-testid="saved-interview-scorecard-viewer" style={{marginTop:8}}>
    <button type="button" aria-expanded={open} onClick={()=>setOpen(value=>!value)}
      style={{minHeight:36,padding:'7px 12px',border:'1px solid #315b91',
        borderRadius:8,background:'#fff',color:'#173c70',fontSize:12,
        fontWeight:800,cursor:'pointer'}}>
      {open?'Hide saved scorecard':'View saved scorecard'}
    </button>
    {open&&<div style={{...panel,marginTop:8,display:'grid',gap:12,color:ink}}>
      <header style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
        <div><strong style={{fontSize:15}}>Saved interview scorecard</strong>
          <p style={{margin:'4px 0 0',fontSize:12,color:'#52677d'}}>
            Read-only EOS evidence · {scorecard.scorecard_id}
          </p></div>
        <span role="status" style={{fontSize:11,fontWeight:800,color:state==='VERIFIED'?'#17613b':state==='DENIED'||state==='UNAVAILABLE'?'#a12626':'#8a4b08'}}>
          {state==='VERIFIED'?'Verified':state==='PENDING'?'Verifying…':state==='DENIED'?'Access denied':state==='UNAVAILABLE'?'Unavailable':'Not opened'}
        </span>
      </header>
      {savedCard&&<div data-testid="scorecard-immutable-receipt" style={{display:'grid',gap:5,
        padding:'9px 11px',border:'1px solid #b7d7c2',borderRadius:8,background:'#f4fbf6'}}>
        <div style={{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}}>
          <span style={{fontSize:11,fontWeight:850,color:'#166534'}}>Verified · Immutable</span>
          <span style={{fontSize:11,color:'#52677d'}}>EOS scorecard receipt</span>
        </div>
        <div style={{display:'flex',gap:14,flexWrap:'wrap',fontSize:11,color:'#40566d'}}>
          <span>Recorded by {savedCard.reviewer_principal_id}</span>
          {validDate&&<span>{date.toLocaleString()}</span>}
          <span>Interview revision {savedCard.interview_revision}</span>
        </div>
        <span style={{fontSize:10,color:'#52677d',overflowWrap:'anywhere'}}>Receipt ID · {savedCard.scorecard_id}</span>
      </div>}
      {savedCard&&<div style={{display:'flex',gap:14,flexWrap:'wrap',fontSize:11,color:'#52677d'}}>
        <span>Assessment plan {savedCard.plan_id} · v{savedCard.plan_version}</span>
      </div>}
      {state==='PENDING'&&<p role="status" style={{margin:0,fontSize:13}}>Loading the sealed scorecard and exact approved assessment rubric…</p>}
      {['DENIED','UNAVAILABLE'].includes(state)&&<p role="alert" style={{margin:0,fontSize:13,color:'#a12626'}}>{error}</p>}
      {state==='VERIFIED'&&<>
        <section aria-label="Weighted score summary" data-testid="scorecard-score-summary"
          style={{padding:13,border:'1px solid #cbd7e4',borderRadius:9,background:'#f6f9fd',display:'grid',gap:10}}>
          <div style={{display:'flex',alignItems:'baseline',gap:8,flexWrap:'wrap'}}>
            <span style={{fontSize:12,fontWeight:750,color:'#40566d'}}>Overall weighted score</span>
            <strong style={{fontSize:27,lineHeight:1.1,color:weightedScore>=4?'#15803d':weightedScore>=3?'#b45309':'#b91c1c'}}>{weightedScore.toFixed(2)} <span style={{fontSize:15,fontWeight:650,color:'#52677d'}}>/ 5.00</span></strong>
          </div>
          <p style={{margin:0,fontSize:12,lineHeight:1.5,color:'#334e68'}}>{overallText}</p>
          <div style={{display:'grid',gap:8}}>
            {plan.criteria.map(item=>{
              const rating=savedCard.scores[item.code];
              return <div key={item.code} style={{display:'grid',gridTemplateColumns:'minmax(105px,1fr) minmax(80px,2fr) auto',gap:8,alignItems:'center'}}>
                <span style={{fontSize:11,color:'#334e68'}}>{titleFor(item)}</span>
                <div role="img" aria-label={titleFor(item)+' '+rating+' out of 5'}
                  style={{height:7,background:'#dbe5ef',borderRadius:8,overflow:'hidden'}}>
                  <div style={{width:(rating*20)+'%',height:'100%',background:scoreTone(rating),borderRadius:8}}/>
                </div>
                <strong style={{fontSize:11,color:ink}}>{rating}/5</strong>
              </div>;
            })}
          </div>
          <p style={{margin:0,fontSize:10,color:'#64748b'}}>Calculated from the approved rubric weights recorded in EOS. Descriptive summary only; not an automated hiring decision.</p>
        </section>
        {plan.criteria.map((criterion,index)=>{
          const rating=savedCard.scores[criterion.code];
          const observation=savedCard.observations[criterion.code];
          const quality=evidenceQuality(observation);
          const anchor=anchorFor(criterion,rating);
          const longEvidence=observation.length>180;
          const highest=rating===5;
          return <article key={criterion.code} style={{
            border:'1px solid #d7e0ea',borderLeft:highest?'3px solid #16a34a':'1px solid #d7e0ea',
            borderRadius:8,padding:12,display:'grid',gap:9,
          }}>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:8,flexWrap:'wrap'}}>
              <strong style={{fontSize:14}}>{index+1}. {titleFor(criterion)}</strong>
              <span style={{flex:'0 0 auto',padding:'5px 9px',borderRadius:18,
                background:rating>=4?'#dcfce7':rating===3?'#fef3c7':'#fee2e2',border:'1px solid '+(rating>=4?'#86efac':rating===3?'#fcd34d':'#fecaca'),color:scoreTone(rating),
                fontSize:12,fontWeight:850}}>{rating} / 5</span>
            </div>
            <div style={{fontSize:12,lineHeight:1.55}}><strong>Assessment question</strong><p style={{margin:'3px 0 0'}}>{criterion.question}</p></div>
            <div style={{padding:10,borderRadius:7,background:'#f7f9fc',border:'1px solid #e1e8f0',display:'grid',gap:6}}>
              <div style={{display:'flex',justifyContent:'space-between',gap:8,alignItems:'center',flexWrap:'wrap'}}>
                <strong style={{fontSize:12}}>Observed evidence</strong>
                <span style={{fontSize:10,fontWeight:750,color:quality.tone}}>{quality.label}</span>
              </div>
              {longEvidence
                ?<details><summary style={{fontSize:11,color:'#315b91',fontWeight:750,cursor:'pointer'}}>Show evidence</summary>
                  <p style={{margin:'7px 0 0',fontSize:12,lineHeight:1.55,whiteSpace:'pre-wrap'}}>{observation}</p></details>
                :<p style={{margin:0,fontSize:12,lineHeight:1.55,whiteSpace:'pre-wrap'}}>{observation}</p>}
              <p style={{margin:0,fontSize:10,lineHeight:1.45,color:'#64748b'}}>{quality.detail}</p>
            </div>
            <div style={{fontSize:11,color:'#52677d'}}>Approved weight · {(criterion.weight_basis_points/100).toFixed(2)}%</div>
            <details style={{borderTop:'1px solid #e2e8f0',paddingTop:8}}>
              <summary style={{fontSize:11,fontWeight:750,color:'#315b91',cursor:'pointer'}}>Compare with approved rating anchors</summary>
              <div style={{display:'grid',gap:7,marginTop:8,fontSize:11,lineHeight:1.5}}>
                {anchor.kind==='exact'
                  ?<div><strong>Your rating: {rating}/5 · Official anchor</strong><p style={{margin:'3px 0 0'}}>{anchor.text}</p></div>
                  :<><p style={{margin:0,color:'#52677d'}}>The approved rubric does not define a separate anchor for {rating}/5. Your rating falls between these published anchors:</p>
                    {anchor.lower&&<div><strong>{anchor.lower.rating}/5 anchor</strong><p style={{margin:'3px 0 0'}}>{anchor.lower.text}</p></div>}
                    {anchor.upper&&<div><strong>{anchor.upper.rating}/5 anchor</strong><p style={{margin:'3px 0 0'}}>{anchor.upper.text}</p></div>}
                  </>}
              </div>
            </details>
          </article>;
        })}
        <footer style={{padding:'10px 12px',borderTop:'1px solid #d7e0ea',display:'grid',gap:5}}>
          <strong style={{fontSize:12}}>Next step · governed hiring review</strong>
          <p style={{margin:0,fontSize:11,lineHeight:1.5,color:'#52677d'}}>
            Use this immutable assessment as one input to the independent panel recommendation and authorised hiring decision. The scorecard itself does not shortlist, request another interview, compare candidates or create an offer.
          </p>
        </footer>
      </>}
      <p style={{margin:0,fontSize:11,lineHeight:1.5,color:'#52677d'}}>
        This is the sealed assessment as recorded by EOS. Evidence-quality labels are text heuristics to support interviewer reflection; they do not verify the truth of an observation or alter the saved rating.
      </p>
    </div>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewSavedScorecard.jsx
 * VERSION: v1.3.0-COMPLETED-REVISION-EVIDENCE-CORRELATION
 * AUTHORITY BOUNDARY: Read-only exact scorecard and approved plan.
 * TENANT POSTURE: Exact tenant/candidate/reviewer/interview revision.
 * FAIL-CLOSED POSTURE: Missing, mismatched or unsealed evidence is never rendered.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT */
// END OF WILSY OS SOVEREIGN ARTIFACT
