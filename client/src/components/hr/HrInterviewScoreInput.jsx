/**
 * TITLE: WILSY OS Interview Round Scorecard Input
 * VERSION: v1.6.0-COMPACT-PLAN-LED-SCORECARD
 * CHANGELOG: v1.6.0-COMPACT-PLAN-LED-SCORECARD reduces static rubric bulk, discloses approved anchors on demand and tightens rating controls.
 * HISTORICAL CHANGELOG: v1.5.0-HR21-SCORECARD-CONTRAST enforces WCAG-oriented high-contrast text and controls on the native competency scorecard surface.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Operative five-point competency scoring tied to an authorized current interview.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewScoreInput.jsx
 * COLLABORATION / OWNERSHIP: Hiring candidate evidence modal, source-backed interview service.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.4.0-HR21-PLAN-DRIVEN-OBSERVATIONS renders frozen approved-plan criteria and captures reviewer-authored observations directly in EOS; no upload prerequisite.
 * HISTORICAL CHANGELOG: v1.3.1-HR20-UNSAVED-RATINGS-CLARITY distinguishes local 1–5 selections from a persisted EOS scorecard, with a live criteria-completion count.
 * HISTORICAL CHANGELOG: v1.3.0-HR20-GUIDED-REVIEWER-SCORING gives assigned interviewers labeled accessible 1–5 evidence ratings and color cues.
 * HISTORICAL CHANGELOG: v1.2.0-HR19-BOOKING-LOCKED-ROLE-RUBRIC displays only the independently approved assessment plan frozen to the exact interview at scheduling; rejects late rubric substitutions.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-FROZEN-ROLE-PLAN-REVIEWER-UX requires an independently approved role-specific plan and shows its exact questions, weight and observable 1/3/5 behaviour anchors for each score.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-SOURCE-ROUND-SCORING-INPUT adds source-bound interview selection,
 *   keyboard-operable 1–5 score controls and accessible status / score visualizations.
 * COMPLIANCE: AGENTS.md; POPIA Section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Captures job-related reviewer observations only; no candidate PII, simulated scores or reviewer grants.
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
const shade = n => n >= 4 ? '#166534' : n===3 ? '#854d0e' : '#991b1b';
const scoreLabels=['Below','Developing','Meets','Strong','Exceptional'];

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
  const [plans, setPlans] = useState([]);
  useEffect(() => {
    let active = true;
    setRead('PENDING');
    setSessions([]);
    setPlans([]);
    const id = candidate?.candidate_id;
    if (!tenantId || !id || !scopeKey || !principalId || candidate?.stage !== 'INTERVIEW') {
      setRead('DENIED');
      return () => { active = false; };
    }
    Promise.all([
      hrService.getHiringInterviewSessions(id, tenantId, {limit:100,offset:0}),
      hrService.getHiringInterviewPlans(candidate.requisition_id, tenantId),
    ]).then(([page, plans]) => {
        if (!active) return;
        setSessions(page.items.filter(row => row.candidate_revision === candidate.revision
          && row.status === 'IN_PROGRESS' && row.booking?.panel_principal_ids?.includes(principalId)));
        setPlans(plans.filter(plan => plan.status === 'APPROVED'
          && plan.requisition_id === candidate.requisition_id));
        setRead('VERIFIED');
      })
      .catch(error => {
        if (!active) return;
        setRead(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      });
    return () => {active = false;};
  }, [tenantId,candidate?.candidate_id,candidate?.requisition_id,candidate?.revision,candidate?.stage,principalId,scopeKey]);

  const current = sessions.find(row => row.interview_id === value.interview_id);
  const compatiblePlans = plans.filter(plan => current &&
    current.booking?.assessment_plan_id === plan.plan_id &&
    current.booking?.assessment_plan_fingerprint === plan.rubric_fingerprint &&
    current.booking?.competency_codes?.length === 4 &&
    plan.criteria.every(c => current.booking.competency_codes.includes(c.code)));
  const selectedPlan = compatiblePlans.find(plan=>plan.plan_id===value.plan_id);
  const choose = id => {
    const session = sessions.find(row => row.interview_id === id);
    onChange(previous => ({
      ...previous,
      interview_id: session?.interview_id || '',
      expected_interview_revision: session?.revision || 0,
      plan_id:'',
      scores:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
      observations:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
    }));
  };

  return <section aria-label="Interview scoring" data-wilsy-interview-scorecard="true" style={{
    gridColumn:'1 / -1',padding:'12px',background:'#f8fbff',border:'1px solid #b9cce1',
    borderRadius:10,display:'grid',gap:10,color:ink,
  }}>
    <style>{`
      [data-wilsy-interview-scorecard="true"] label,
      [data-wilsy-interview-scorecard="true"] label span,
      [data-wilsy-interview-scorecard="true"] label strong,
      [data-wilsy-interview-scorecard="true"] legend {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        opacity:1 !important;text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-scorecard="true"] input,
      [data-wilsy-interview-scorecard="true"] select,
      [data-wilsy-interview-scorecard="true"] textarea {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        background:#fff !important;border-color:#8fa8c2 !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-scorecard="true"] input[type="radio"] { accent-color:#173c70 !important; }
    `}</style>
    <div style={{display:'grid',gap:3}}>
      <strong style={{fontSize:16,color:ink}}>Interview assessment</strong>
      <span style={{fontSize:12,color:'#435b76'}}>Choose your assigned interview and rate each criterion from 1–5 using observed evidence. The approved anchors define 1, 3 and 5; use 2 and 4 for intermediate evidence. Scores alone never decide hiring.</span>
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
      {current&&<>
        <label style={{display:'grid',gap:5,fontSize:13,fontWeight:700,color:ink}}>
          Independently approved job assessment plan *
          <select required value={selectedPlan?.plan_id||''}
            style={{padding:10,border:'1px solid #9eb4cd',borderRadius:8,color:ink,background:'#fff'}}
            onChange={event=>onChange(previous=>({...previous,
              plan_id:event.target.value,
              scores:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
              observations:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
            }))}>
            <option value="">Choose approved role assessment plan</option>
            {compatiblePlans.map(plan=><option key={plan.plan_id} value={plan.plan_id}>
              Version {plan.plan_version} · {plan.plan_id}
            </option>)}
          </select>
        </label>
        {compatiblePlans.length===0&&<p role="status" style={{fontSize:12,fontWeight:700,color:'#9a6118'}}>
          No approved assessment plan matches this interview. An authorized HR Manager
          must prepare a job-related plan, and an independent HR Director must approve it.
        </p>}
      </>}
      {current&&selectedPlan&&<div style={{display:'grid',gap:14}}>
        <div role="status" aria-live="polite" style={{background:'#eff6ff',border:'1px solid #bfd5f0',borderRadius:8,padding:'8px 11px',color:'#173c70',fontSize:12}}>
          <strong>Unsaved ratings · {selectedPlan.criteria.filter(x=>/^[1-5]$/.test(String(value.scores?.[x.code]||'')) && String(value.observations?.[x.code]||'').trim().length>=20).length} of {selectedPlan.criteria.length} evidenced criteria</strong>
          <span> · Submit the full assessment and verify its EOS scorecard receipt before treating any score as recorded.</span>
        </div>
        <small style={{color:'#435b76'}}>Scores are recorded against {current.interview_id} (revision {current.revision}). Use job-related evidence; do not rate accent, appearance or other unrelated characteristics.</small>
        {selectedPlan.criteria.map((c)=>{
          const code=c.code;
          const label=code.replaceAll('_',' ');
          const title=c.title || c.label || label.charAt(0).toUpperCase()+label.slice(1);
          const n = Number(value.scores?.[code]||0);
          const observation=String(value.observations?.[code]||'');
          return <fieldset key={code} style={{margin:0,padding:'9px 10px',border:'1px solid #c5d5e7',
            borderRadius:8,background:'#fff',display:'grid',gap:7}}>
            <legend style={{fontSize:13,fontWeight:750,padding:'0 4px',color:ink}}>{title} *</legend>
            <div key={c.code} style={{display:'grid',gap:7}}>
              <strong style={{fontSize:12,color:ink}}>{c.question}</strong>
              <small style={{fontSize:11,color:'#52677d'}}>Approved weight: {c.weight_basis_points/100}%</small>
              <details style={{border:'1px solid #dbe5ef',borderRadius:7,padding:'5px 8px',background:'#f8fafc',fontSize:11,color:'#354c64'}}>
                <summary style={{cursor:'pointer',fontWeight:700,color:'#173c70',WebkitTextFillColor:'#173c70'}}>View approved rating anchors (1, 3 and 5)</summary>
                <div style={{display:'grid',gap:4,paddingTop:7}}>
                  {['1','3','5'].map(key=><span key={key} style={{display:'grid',gridTemplateColumns:'34px 1fr',gap:7,lineHeight:1.45}}>
                    <strong style={{color:shade(Number(key)),WebkitTextFillColor:shade(Number(key))}}>{key}/5</strong><span>{c.anchors[key]}</span>
                  </span>)}
                </div>
              </details>
            </div>
            <div role="radiogroup" aria-label={title+' rating'} style={{display:'flex',gap:7,flexWrap:'wrap'}}>
              {[1,2,3,4,5].map(v=><label key={v} style={{
                display:'inline-flex',alignItems:'center',justifyContent:'center',gap:5,
                minWidth:46,minHeight:42,padding:'5px 7px',borderRadius:8,cursor:'pointer',flexDirection:'column',
                border:'2px solid '+(n===v?shade(v):'#a6bbd4'),
                background:n===v?(v>=4?'#f0fdf4':v===3?'#fffbeb':'#fff1f2'):'#fff',color:ink,fontWeight:750,
              }}>
                <input type="radio" aria-label={String(v)} name={'hr-score-'+code} value={v} required
                  checked={n===v} onChange={()=>onChange(previous=>({
                    ...previous,scores:{...previous.scores,[code]:String(v)},
                  }))} style={{accentColor:'#224f88'}}/>
                <strong>{v}</strong><small style={{fontSize:10,fontWeight:500,color:'#435b76'}}>{scoreLabels[v-1]}</small>
              </label>)}
            </div>
            <div aria-hidden="true" style={{display:'flex',gap:4,height:5}}>
              {[1,2,3,4,5].map(v=><span key={v} style={{flex:1,
                background:v<=n?shade(n):'#dce5ef',borderRadius:3}}/>)}
            </div>
            <label style={{display:'grid',gap:5,fontSize:12,fontWeight:700,color:ink}}>Observed evidence supporting this rating *
              <textarea aria-label={'Observed evidence supporting '+title} required minLength={20} maxLength={2000} rows={2} value={observation}
                placeholder="Describe specific answers, examples or behaviours observed against this criterion."
                onChange={event=>onChange(previous=>({...previous,observations:{...previous.observations,[code]:event.target.value}}))}
                style={{width:'100%',padding:9,border:'1px solid #9eb4cd',borderRadius:7,color:ink,background:'#fff',fontWeight:400}}/>
              <small style={{fontWeight:400,color:'#52677d'}}>{observation.trim().length}/2000 characters · at least 20 required</small>
            </label>
            <small style={{color:'#435b76'}}>
              {n ? `${n} / 5 · ${n===1?'Not demonstrated':n===2?'Limited evidence':n===3?'Evidence demonstrated':n===4?'Strong evidence':'Consistently demonstrated'}`
                :'Choose a score based on the verified interview evidence.'}
            </small>
          </fieldset>;
        })}
        <p style={{fontSize:11,color:'#52677d'}}>Ratings use the separately approved role-specific questions and anchors. No overall score or automated hire recommendation is generated.</p>
      </div>}
    </>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewScoreInput.jsx
 * VERSION: v1.5.0-HR21-SCORECARD-CONTRAST
 * AUTHORITY BOUNDARY: No client-side panel grants or candidate decisions.
 * TENANT POSTURE: Scoped source interview and principal readback.
 * FAIL-CLOSED POSTURE: Denied, stale, or missing interview blocks scoring.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
