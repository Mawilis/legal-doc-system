/**
 * TITLE: WILSY OS Interview Round Scorecard Input
 * VERSION: v1.0.0-HR19-SOURCE-ROUND-SCORING-INPUT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Operative five-point competency scoring tied to an authorized current interview.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewScoreInput.jsx
 * COLLABORATION / OWNERSHIP: Hiring candidate evidence modal, source-backed interview service.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.0-HR19-SOURCE-ROUND-SCORING-INPUT adds source-bound interview selection,
 *   keyboard-operable 1–5 score controls and accessible status / score visualizations.
 * COMPLIANCE: AGENTS.md; POPIA Section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate PII or notes; no simulated scores or reviewer grants.
 * TENANT BOUNDARY: Current tenant/candidate/actor source read; no client-authorized scoring.
 * AUTHORITY BOUNDARY: Server validates interview, current reviewer and scorecard custody.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import React, {useEffect, useState} from 'react';
import * as hrService from '../../services/hrService';

const criteria = [
  ['role_competence','Role competence'],
  ['problem_solving','Problem solving'],
  ['communication','Communication'],
  ['professional_conduct','Professional conduct'],
];
const ink = '#142e4a';
const shade = n => n >= 4 ? '#137044' : n >= 3 ? '#23539a' : '#a45c18';

/**
 * @description Bind an interview assessment to an active session and render real score controls.
 * @param {{tenantId:string, candidate:object, principalId:string, value:object,
 * onChange:function, scopeKey:string}} props - Source and form state owned by HR.
 * @returns {React.ReactElement} Candidate-scoped verified score form section.
 */
export default function HrInterviewScoreInput({
  tenantId, candidate, principalId, value, onChange, scopeKey,
}) {
  const [read, setRead] = useState('PENDING');
  const [sessions, setSessions] = useState([]);
  useEffect(() => {
    let active = true;
    setRead('PENDING');
    setSessions([]);
    const id = candidate?.candidate_id;
    if (!tenantId || !id || !scopeKey || !principalId || candidate?.stage !== 'INTERVIEW') {
      setRead('DENIED');
      return () => { active = false; };
    }
    hrService.getHiringInterviewSessions(id, tenantId, {limit:100,offset:0})
      .then(page => {
        if (!active) return;
        setSessions(page.items.filter(row => row.candidate_revision === candidate.revision
          && row.status === 'IN_PROGRESS' && row.booking?.panel_principal_ids?.includes(principalId)));
        setRead('VERIFIED');
      })
      .catch(error => {
        if (!active) return;
        setRead(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      });
    return () => {active = false;};
  }, [tenantId,candidate?.candidate_id,candidate?.revision,candidate?.stage,principalId,scopeKey]);

  const current = sessions.find(row => row.interview_id === value.interview_id);
  const choose = id => {
    const session = sessions.find(row => row.interview_id === id);
    onChange(previous => ({
      ...previous,
      interview_id: session?.interview_id || '',
      expected_interview_revision: session?.revision || 0,
      scores:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
    }));
  };

  return <section aria-label="Interview scoring" style={{
    gridColumn:'1 / -1',padding:'16px',background:'#f8fbff',border:'1px solid #b9cce1',
    borderRadius:12,display:'grid',gap:14,color:ink,
  }}>
    <div style={{display:'grid',gap:3}}>
      <strong style={{fontSize:16,color:ink}}>Interview assessment</strong>
      <span style={{fontSize:12,color:'#435b76'}}>Choose your assigned interview, then score the four criteria. EOS saves each assessment with verified evidence. Scores alone never select a candidate.</span>
    </div>
    {read==='PENDING'&&<p role="status" style={{color:'#435b76'}}>Verifying your assigned interview…</p>}
    {['DENIED','UNAVAILABLE'].includes(read)&&<p role="alert" style={{color:'#9f2424',fontWeight:700}}>Interview source {read==='DENIED'?'access denied':'unavailable'}. Scoring is blocked.</p>}
    {read==='VERIFIED'&&<>
      <label style={{display:'grid',gap:6,fontSize:13,fontWeight:700,color:ink}}>
        Assigned interview *
        <select required style={{padding:'10px',border:'1px solid #9eb4cd',borderRadius:8,
          background:'#fff',color:ink,fontSize:13}} value={current?.interview_id||''}
          onChange={event=>choose(event.target.value)}>
          <option value="">Choose your active interview</option>
          {sessions.map(row=><option key={row.interview_id} value={row.interview_id}>
            {row.booking.interview_type} · {new Date(row.booking.starts_at).toLocaleString()} · Revision {row.revision}
          </option>)}
        </select>
      </label>
      {sessions.length===0&&<p role="status" style={{color:'#9a6118',fontSize:12,fontWeight:650}}>
        No active interview assigned to your current principal. Schedule an interview,
        confirm participation and start the session before recording a scorecard.
      </p>}
      {current&&<div style={{display:'grid',gap:14}}>
        <small style={{color:'#435b76'}}>Scores are recorded against {current.interview_id} (revision {current.revision}). Use job-related evidence; do not rate accent, appearance or other unrelated characteristics.</small>
        {criteria.map(([code,title])=>{
          const n = Number(value.scores?.[code]||0);
          return <fieldset key={code} style={{margin:0,padding:'12px',border:'1px solid #c5d5e7',
            borderRadius:10,background:'#fff',display:'grid',gap:9}}>
            <legend style={{fontSize:13,fontWeight:750,padding:'0 4px',color:ink}}>{title} *</legend>
            <div role="radiogroup" aria-label={title+' rating'} style={{display:'flex',gap:7,flexWrap:'wrap'}}>
              {[1,2,3,4,5].map(v=><label key={v} style={{
                display:'inline-flex',alignItems:'center',justifyContent:'center',gap:5,
                minWidth:50,minHeight:42,padding:'7px 10px',borderRadius:8,cursor:'pointer',
                border:'2px solid '+(n===v?shade(v):'#a6bbd4'),
                background:n===v?'#e7f0fc':'#fff',color:ink,fontWeight:750,
              }}>
                <input type="radio" name={'hr-score-'+code} value={v} required
                  checked={n===v} onChange={()=>onChange(previous=>({
                    ...previous,scores:{...previous.scores,[code]:String(v)},
                  }))} style={{accentColor:'#224f88'}}/>
                {v}
              </label>)}
            </div>
            <div aria-hidden="true" style={{display:'flex',gap:4,height:9}}>
              {[1,2,3,4,5].map(v=><span key={v} style={{flex:1,
                background:v<=n?shade(n):'#dce5ef',borderRadius:3}}/>)}
            </div>
            <small style={{color:'#435b76'}}>
              {n ? `${n} / 5 · ${n===1?'Not demonstrated':n===2?'Limited evidence':n===3?'Evidence demonstrated':n===4?'Strong evidence':'Consistently demonstrated'}`
                :'Choose a score based on the verified interview evidence.'}
            </small>
          </fieldset>;
        })}
        <p style={{fontSize:11,color:'#52677d'}}>Rating labels are descriptive aids, not an approved role-specific calibration policy. No overall score or automated hire recommendation is generated.</p>
      </div>}
    </>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewScoreInput.jsx
 * VERSION: v1.0.0-HR19-SOURCE-ROUND-SCORING-INPUT
 * AUTHORITY BOUNDARY: No client-side panel grants or candidate decisions.
 * TENANT POSTURE: Scoped source interview and principal readback.
 * FAIL-CLOSED POSTURE: Denied, stale, or missing interview blocks scoring.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
