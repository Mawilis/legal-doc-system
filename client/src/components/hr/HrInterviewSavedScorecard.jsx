/**
 * TITLE: WILSY OS Saved Interview Scorecard Viewer
 * VERSION: v1.1.0-EXACT-IMMUTABLE-SCORECARD-READBACK
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewSavedScorecard.jsx
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace and immutable round-scorecard transport.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
 * CHANGELOG: v1.1.0-EXACT-IMMUTABLE-SCORECARD-READBACK fetches the exact sealed scorecard from EOS before displaying the four approved rubric ratings and original observations.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA Section 19.
 * SECURITY / PRIVACY POSTURE: Candidate-scoped immutable assessment evidence; no edits, exports or cross-tenant reads.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Render the authenticated reviewer's immutable scorecard as read-only evidence.
 * TENANT BOUNDARY: Exact tenant, candidate, interview, reviewer and revision.
 * AUTHORITY BOUNDARY: Read-only. No scorecard writes or hiring decisions.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 * FAIL-CLOSED: Do not render partial or mismatched rubric/evidence.
 */
import React,{useEffect,useState} from 'react';
import * as hrService from '../../services/hrService';

const ink='#17324f';
const panel={border:'1px solid #cbd7e4',borderRadius:9,background:'#fff',padding:12};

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
      ||scorecard?.interview_revision!==interview?.revision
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
        &&card?.interview_revision===interview.revision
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
          &&card.observations[item.code].length>=20));
      if(!exact||!match){setState('UNAVAILABLE');setError('The exact approved assessment plan or sealed saved evidence could not be verified.');return;}
      setSavedCard(card);setPlan(match);setState('VERIFIED');
    }).catch(err=>{
      if(!active)return;
      setState(err?.response?.status===403?'DENIED':'UNAVAILABLE');
      setError('The approved assessment plan or sealed scorecard is unavailable. Saved evidence has not been altered.');
    });
    return ()=>{active=false;};
  },[open,tenantId,candidateId,requisitionId,principalId,scopeKey,
    interview?.interview_id,interview?.revision,scorecard?.scorecard_id,
    scorecard?.tenant_id,scorecard?.candidate_id,scorecard?.interview_id,
    scorecard?.interview_revision,scorecard?.reviewer_principal_id]);

  const date=savedCard?.created_at?new Date(savedCard.created_at):null;
  const validDate=date&&!Number.isNaN(date.getTime());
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
      {savedCard&&<div style={{display:'flex',gap:14,flexWrap:'wrap',fontSize:11,color:'#52677d'}}>
        <span>Interview revision {savedCard.interview_revision}</span>
        <span>Assessment plan {savedCard.plan_id} · v{savedCard.plan_version}</span>
        {validDate&&<span>Saved {date.toLocaleString()}</span>}
      </div>}
      {state==='PENDING'&&<p role="status" style={{margin:0,fontSize:13}}>Loading the sealed scorecard and exact approved assessment rubric…</p>}
      {['DENIED','UNAVAILABLE'].includes(state)&&<p role="alert" style={{margin:0,fontSize:13,color:'#a12626'}}>{error}</p>}
      {state==='VERIFIED'&&plan.criteria.map((criterion,index)=>{
        const rating=savedCard.scores[criterion.code];
        const observation=savedCard.observations[criterion.code];
        return <article key={criterion.code} style={{border:'1px solid #d7e0ea',borderRadius:8,padding:12,display:'grid',gap:8}}>
          <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:8}}>
            <strong style={{fontSize:13}}>{index+1}. {criterion.code.replaceAll('_',' ')}</strong>
            <span style={{flex:'0 0 auto',padding:'5px 9px',borderRadius:18,
              background:'#edf4fc',border:'1px solid #b9cce2',color:'#173c70',
              fontSize:12,fontWeight:850}}>{rating} / 5</span>
          </div>
          <div style={{fontSize:12,lineHeight:1.55}}><strong>Assessment question</strong><p style={{margin:'3px 0 0'}}>{criterion.question}</p></div>
          <div style={{fontSize:12,lineHeight:1.55}}><strong>Observed evidence</strong><p style={{margin:'3px 0 0',whiteSpace:'pre-wrap'}}>{observation}</p></div>
          <div style={{fontSize:11,color:'#52677d'}}>Approved weight · {(criterion.weight_basis_points/100).toFixed(2)}%</div>
        </article>;
      })}
      <p style={{margin:0,fontSize:11,lineHeight:1.5,color:'#52677d'}}>
        This is the sealed assessment as recorded by EOS. Viewing it does not reopen scoring or change the immutable record.
      </p>
    </div>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewSavedScorecard.jsx
 * VERSION: v1.1.0-EXACT-IMMUTABLE-SCORECARD-READBACK
 * AUTHORITY BOUNDARY: Read-only exact scorecard and approved plan.
 * TENANT POSTURE: Exact tenant/candidate/reviewer/interview revision.
 * FAIL-CLOSED POSTURE: Missing, mismatched or unsealed evidence is never rendered.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT */
