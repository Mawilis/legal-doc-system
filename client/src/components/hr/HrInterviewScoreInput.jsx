/**
 * TITLE: WILSY OS Interview Round Scorecard Input
 * VERSION: v1.8.0-SCORECARD-THEME-CONTRAST-ISOLATION
 * CHANGELOG: v1.8.0-SCORECARD-THEME-CONTRAST-ISOLATION opts the scorecard into the shared light operating-surface contract and explicitly neutralizes authenticated night-shell gold, uppercase, tracking and heading overrides across all assessment text; preserves semantic status colors and score selection.
 * CHANGELOG: v1.7.0-ENTERPRISE-ASSESSMENT-WORKSPACE restructures the assigned interview scorecard into a responsive competency workspace with anchored rating choices, evidence completion, accessible progress and explicit source/plan context; preserves frozen approved rubric and EOS submission contract.
 * CHANGELOG: v1.6.0-COMPACT-PLAN-LED-SCORECARD reduces static rubric bulk, discloses approved anchors on demand and tightens rating controls.
 * HISTORICAL CHANGELOG: v1.5.0-HR21-SCORECARD-CONTRAST enforces WCAG-oriented high-contrast text and controls on the native competency scorecard surface.
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Operative five-point competency scoring tied to an authorized current interview.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewScoreInput.jsx
 * COLLABORATION / OWNERSHIP: Hiring candidate evidence modal, source-backed interview service.
 * CERTIFICATION / UPDATE DATE: 2026-12-23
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

const ink = '#142e4a';
const shade = n => n >= 4 ? '#166534' : n===3 ? '#854d0e' : '#991b1b';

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

  const evidencedCount = selectedPlan?.criteria.filter(item =>
    /^[1-5]$/.test(String(value.scores?.[item.code] || '')) &&
    String(value.observations?.[item.code] || '').trim().length >= 20
  ).length || 0;
  const totalCriteria = selectedPlan?.criteria.length || 0;
  const completionPercent = totalCriteria ? Math.round(evidencedCount / totalCriteria * 100) : 0;

  return <section aria-label="Interview scoring" data-wilsy-surface="light" data-wilsy-interview-scorecard="true" style={{
    gridColumn:'1 / -1',padding:0,background:'#fff',border:'1px solid #c8d5e3',
    borderRadius:12,display:'grid',gap:0,color:ink,overflow:'hidden',
  }}>
    <style>{`
      /* Explicit light-surface contract defeats the authenticated night-shell gold/uppercase rules. */
      [data-wilsy-interview-scorecard="true"],
      [data-wilsy-interview-scorecard="true"] :is(h1,h2,h3,h4,p,label,legend,strong,small,span,summary,div) {
        color:#17324f !important;
        -webkit-text-fill-color:#17324f !important;
        text-transform:none !important;
        letter-spacing:normal !important;
        opacity:1 !important;
        text-shadow:none !important;
      }
      [data-wilsy-interview-scorecard="true"] :is(h3,h4) {
        line-height:1.3 !important;
      }
      [data-wilsy-interview-scorecard="true"] :is(small,label) {
        font-size:12px !important;
        line-height:1.5 !important;
        font-weight:650 !important;
      }
      [data-wilsy-interview-scorecard="true"] :is(input,select,textarea,button) {
        color:#17324f !important;
        -webkit-text-fill-color:#17324f !important;
        text-transform:none !important;
        letter-spacing:normal !important;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice:has(input:checked) :is(span) {
        color:#173c70 !important;
        -webkit-text-fill-color:#173c70 !important;
      }
      [data-wilsy-interview-scorecard="true"] [data-score-tone="muted"] {
        color:#52677d !important;
        -webkit-text-fill-color:#52677d !important;
      }
      [data-wilsy-interview-scorecard="true"] label,
      [data-wilsy-interview-scorecard="true"] label span,
      [data-wilsy-interview-scorecard="true"] label strong,
      [data-wilsy-interview-scorecard="true"] legend {
        color:#17324f !important;-webkit-text-fill-color:#17324f !important;
      }
      [data-wilsy-interview-scorecard="true"] input:not([type="radio"]),
      [data-wilsy-interview-scorecard="true"] select,
      [data-wilsy-interview-scorecard="true"] textarea {
        color:#17324f !important;-webkit-text-fill-color:#17324f !important;
        background:#fff !important;border:1px solid #9aafc5 !important;
        border-radius:8px !important;box-shadow:none !important;
        font:inherit !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-scorecard="true"] textarea { min-height:104px;line-height:1.5;padding:11px 12px !important; }
      [data-wilsy-interview-scorecard="true"] input[type="radio"] {
        position:absolute !important;width:1px !important;height:1px !important;
        padding:0 !important;margin:-1px !important;overflow:hidden !important;
        clip:rect(0,0,0,0) !important;white-space:nowrap !important;border:0 !important;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice {
        min-height:66px;display:flex;flex-direction:column;align-items:center;justify-content:center;
        gap:3px;padding:8px 5px;border:1px solid #a9bacd;border-radius:9px;
        background:#fff;cursor:pointer;transition:background .12s,border-color .12s;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice:has(input:checked) {
        border:2px solid #173c70;background:#edf4fc;box-shadow:inset 0 0 0 1px #173c70;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice:has(input:focus-visible) {
        outline:3px solid #2563eb;outline-offset:3px;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice:hover { border-color:#315f91;background:#f5f8fc; }
      [data-wilsy-interview-scorecard="true"] :is(select,textarea):focus-visible {
        outline:3px solid #2563eb !important;outline-offset:2px !important;
      }
      [data-wilsy-interview-scorecard="true"] details summary { cursor:pointer; }
      @media(max-width:640px) {
        [data-wilsy-interview-scorecard="true"] .wilsy-score-choice { min-height:58px; }
        [data-wilsy-interview-scorecard="true"] .wilsy-score-grid { grid-template-columns:repeat(5,minmax(0,1fr)) !important; }
      }
    `}</style>

    <header style={{padding:'18px 20px',background:'#f4f7fb',borderBottom:'1px solid #d6e0eb',display:'grid',gap:7}}>
      <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:12,flexWrap:'wrap'}}>
        <div style={{display:'grid',gap:3}}>
          <span style={{fontSize:11,fontWeight:800,color:'#526b86',letterSpacing:'.06em'}}>INTERVIEW EVALUATION</span>
          <h3 style={{margin:0,fontSize:19,fontWeight:800,lineHeight:1.25,color:'#142e4a'}}>Structured assessment</h3>
        </div>
        <span style={{padding:'5px 9px',border:'1px solid #b9c9da',borderRadius:20,
          background:'#fff',fontSize:11,fontWeight:750,color:'#24496f'}}>
          {read==='VERIFIED'?'Source verified':read==='PENDING'?'Verifying source…':read==='DENIED'?'Access denied':'Source unavailable'}
        </span>
      </div>
      <p style={{margin:0,fontSize:13,lineHeight:1.5,color:'#435b76'}}>
        Assess only the approved role criteria. Record observable evidence before selecting a rating.
        Your assessment remains independent; it does not make the hiring decision.
      </p>
    </header>

    <div style={{padding:'16px 20px',display:'grid',gap:14}}>
      {read==='PENDING'&&<p role="status" style={{margin:0,color:'#435b76'}}>Verifying your assigned interview and approved assessment plan…</p>}
      {['DENIED','UNAVAILABLE'].includes(read)&&<div role="alert" style={{padding:12,border:'1px solid #e2a8a8',borderRadius:8,background:'#fff4f4',color:'#8f2424',fontWeight:700}}>
        Interview source {read==='DENIED'?'access denied':'unavailable'}. Scoring is blocked until the authorized source can be verified.
      </div>}
      {read==='VERIFIED'&&<>
        <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(240px,1fr))',gap:12}}>
          <label style={{display:'grid',gap:6,fontSize:12,fontWeight:750,color:ink}}>
            Assigned interview <span style={{color:'#a12626'}}>*</span>
            <select required value={current?.interview_id||''} onChange={event=>choose(event.target.value)}
              style={{width:'100%',minHeight:42,padding:'9px 11px',fontSize:13}}>
              <option value="">Choose your active interview</option>
              {sessions.map(row=><option key={row.interview_id} value={row.interview_id}>
                {row.booking.interview_type} · {new Date(row.booking.starts_at).toLocaleString()} · Revision {row.revision}
              </option>)}
            </select>
            <small style={{fontSize:11,fontWeight:450,color:'#5a6e83'}}>Only current interviews assigned to your authenticated principal are available.</small>
          </label>
          {current&&<label style={{display:'grid',gap:6,fontSize:12,fontWeight:750,color:ink}}>
            Approved role assessment plan <span style={{color:'#a12626'}}>*</span>
            <select required value={selectedPlan?.plan_id||''}
              onChange={event=>onChange(previous=>({...previous,plan_id:event.target.value,
                scores:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
                observations:{role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
              }))} style={{width:'100%',minHeight:42,padding:'9px 11px',fontSize:13}}>
              <option value="">Choose approved role assessment plan</option>
              {compatiblePlans.map(plan=><option key={plan.plan_id} value={plan.plan_id}>
                Version {plan.plan_version} · {plan.plan_id}
              </option>)}
            </select>
            <small style={{fontSize:11,fontWeight:450,color:'#5a6e83'}}>Frozen to this interview at booking; substitutions are not permitted.</small>
          </label>}
        </div>

        {sessions.length===0&&<p role="status" style={{margin:0,padding:12,border:'1px solid #e6cf9d',borderRadius:8,background:'#fffaf0',color:'#815313',fontSize:12,fontWeight:650}}>
          No active interview is assigned to your current principal. Confirm participation and start the interview before recording a scorecard.
        </p>}
        {current&&compatiblePlans.length===0&&<p role="status" style={{margin:0,padding:12,border:'1px solid #e6cf9d',borderRadius:8,background:'#fffaf0',color:'#815313',fontSize:12,fontWeight:650}}>
          No approved assessment plan matches this interview. An authorized HR Manager must prepare a job-related plan, and an independent HR Director must approve it.
        </p>}

        {current&&selectedPlan&&<div style={{display:'grid',gap:16}}>
          <section aria-label="Assessment progress" style={{padding:13,border:'1px solid #c8d8e8',borderRadius:10,background:'#f5f8fc',display:'grid',gap:9}}>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:10,flexWrap:'wrap'}}>
              <div style={{display:'grid',gap:2}}>
                <strong style={{fontSize:13,color:'#17324f'}}>Assessment progress</strong>
                <span style={{fontSize:11,color:'#52677d'}}>Unsaved ratings · {evidencedCount} of {totalCriteria} evidenced criteria</span>
              </div>
              <strong style={{fontSize:17,color:'#173c70',fontVariantNumeric:'tabular-nums'}}>{completionPercent}%</strong>
            </div>
            <div role="progressbar" aria-label="Evidenced criteria completion" aria-valuemin={0} aria-valuemax={totalCriteria} aria-valuenow={evidencedCount}
              style={{height:7,background:'#dce5ef',borderRadius:8,overflow:'hidden'}}>
              <div style={{width:completionPercent+'%',height:'100%',background:'#24568b',borderRadius:8,transition:'width .15s'}}/>
            </div>
            <div style={{display:'flex',gap:12,flexWrap:'wrap',fontSize:11,color:'#52677d'}}>
              <span><strong style={{color:'#17324f'}}>Interview</strong> · {current.interview_id} · Revision {current.revision}</span>
              <span><strong style={{color:'#17324f'}}>Plan</strong> · Version {selectedPlan.plan_version}</span>
            </div>
            <p style={{margin:0,fontSize:11,lineHeight:1.45,color:'#52677d'}}>
              Submit the complete assessment and verify its immutable EOS receipt before treating any rating as recorded.
            </p>
          </section>

          <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:10,flexWrap:'wrap'}}>
            <div style={{display:'grid',gap:2}}>
              <h4 style={{margin:0,fontSize:15,fontWeight:800,color:'#142e4a'}}>Competency evaluation</h4>
              <span style={{fontSize:11,color:'#52677d'}}>Criteria and weights are taken from the independently approved plan.</span>
            </div>
            <span style={{fontSize:11,fontWeight:700,color:'#435b76'}}>5-point anchored scale</span>
          </div>

          {selectedPlan.criteria.map((criterion,index)=>{
            const code=criterion.code;
            const label=code.replaceAll('_',' ');
            const title=criterion.title||criterion.label||label.charAt(0).toUpperCase()+label.slice(1);
            const score=Number(value.scores?.[code]||0);
            const observation=String(value.observations?.[code]||'');
            const evidenceReady=score>=1&&score<=5&&observation.trim().length>=20;
            const anchorLabels={1:'Below',2:'Between 1 and 3',3:'Developing / meets',4:'Between 3 and 5',5:'Exceptional'};
            const ratingMeaning={1:'Not demonstrated',2:'Limited evidence',3:'Evidence demonstrated',4:'Strong evidence',5:'Consistently demonstrated'};
            return <fieldset key={code} style={{margin:0,minWidth:0,padding:0,border:'1px solid #cbd7e4',
              borderRadius:11,background:'#fff',overflow:'hidden'}}>
              <legend style={{position:'absolute',width:1,height:1,padding:0,margin:-1,overflow:'hidden',clip:'rect(0,0,0,0)',whiteSpace:'nowrap',border:0}}>{title}</legend>
              <div style={{padding:'13px 15px',borderBottom:'1px solid #e1e8f0',display:'flex',alignItems:'flex-start',justifyContent:'space-between',gap:12}}>
                <div style={{display:'flex',alignItems:'flex-start',gap:10,minWidth:0}}>
                  <span style={{display:'inline-flex',alignItems:'center',justifyContent:'center',flex:'0 0 28px',height:28,borderRadius:8,background:'#eaf0f7',color:'#24496f',fontSize:12,fontWeight:800}}>{index+1}</span>
                  <div style={{display:'grid',gap:4,minWidth:0}}>
                    <strong style={{fontSize:14,color:'#142e4a'}}>{title} <span style={{color:'#a12626'}}>*</span></strong>
                    <span style={{fontSize:11,color:'#52677d'}}>Approved weight · {criterion.weight_basis_points/100}%</span>
                  </div>
                </div>
                <span style={{flex:'0 0 auto',fontSize:11,fontWeight:750,color:evidenceReady?'#17613b':'#64748b'}}>
                  {evidenceReady?'Evidence captured':'Needs evidence'}
                </span>
              </div>
              <div style={{padding:'13px 15px',display:'grid',gap:12}}>
                <div style={{display:'grid',gap:5}}>
                  <span style={{fontSize:11,fontWeight:750,color:'#52677d'}}>ASSESSMENT QUESTION</span>
                  <p style={{margin:0,fontSize:13,lineHeight:1.55,color:'#233d58'}}>{criterion.question}</p>
                </div>
                <details style={{padding:'9px 11px',border:'1px solid #d9e2ec',borderRadius:8,background:'#f8fafc',fontSize:12,color:'#354c64'}}>
                  <summary style={{fontWeight:750,color:'#24496f'}}>View approved rating anchors · 1, 3 and 5</summary>
                  <div style={{display:'grid',gap:8,paddingTop:10}}>
                    {['1','3','5'].map(key=><div key={key} style={{display:'grid',gridTemplateColumns:'44px 1fr',gap:9,lineHeight:1.5}}>
                      <strong style={{color:shade(Number(key))}}>{key} / 5</strong>
                      <span style={{color:'#354c64'}}>{criterion.anchors[key]}</span>
                    </div>)}
                  </div>
                  <p style={{margin:'8px 0 0',fontSize:11,color:'#52677d'}}>Ratings 2 and 4 represent evidence between the adjacent approved anchors.</p>
                </details>

                <div style={{display:'grid',gap:7}}>
                  <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline',gap:8,flexWrap:'wrap'}}>
                    <strong style={{fontSize:12,color:'#17324f'}}>Your evidence-based rating <span style={{color:'#a12626'}}>*</span></strong>
                    <span style={{fontSize:11,color:'#52677d'}}>Select one rating</span>
                  </div>
                  <div className="wilsy-score-grid" role="radiogroup" aria-label={title+' rating'}
                    style={{display:'grid',gridTemplateColumns:'repeat(5,minmax(0,1fr))',gap:7}}>
                    {[1,2,3,4,5].map(number=><label key={number} className="wilsy-score-choice">
                      <input type="radio" aria-label={String(number)} name={'hr-score-'+code} value={number}
                        required checked={score===number}
                        onChange={()=>onChange(previous=>({...previous,scores:{...previous.scores,[code]:String(number)}}))}/>
                      <span style={{fontSize:17,fontWeight:850,color:score===number?'#173c70':'#233d58',lineHeight:1.1}}>{number}</span>
                      <span style={{fontSize:10,fontWeight:700,color:score===number?'#173c70':'#52677d',textAlign:'center',lineHeight:1.2}}>
                        {number===1?'Below':number===2?'Developing':number===3?'Meets':number===4?'Strong':'Exceptional'}
                      </span>
                    </label>)}
                  </div>
                  <div aria-live="polite" style={{minHeight:18,fontSize:12,fontWeight:750,color:score?shade(score):'#52677d'}}>
                    {score?score+' / 5 · '+ratingMeaning[score]:'Choose a score based on the verified interview evidence.'}
                  </div>
                </div>

                <label style={{display:'grid',gap:6,fontSize:12,fontWeight:750,color:'#17324f'}}>
                  Observed evidence supporting this rating <span style={{color:'#a12626'}}>*</span>
                  <span style={{fontSize:11,fontWeight:450,color:'#52677d'}}>Capture specific answers, actions, examples and outcomes. Avoid impressions unrelated to the role.</span>
                  <textarea aria-label={'Observed evidence supporting '+title} required minLength={20} maxLength={2000} rows={4}
                    value={observation} placeholder="What did the candidate actually say or do? Record the evidence that supports the selected anchor."
                    onChange={event=>onChange(previous=>({...previous,observations:{...previous.observations,[code]:event.target.value}}))}/>
                  <span style={{display:'flex',justifyContent:'space-between',gap:8,fontSize:11,fontWeight:450,color:observation.trim().length>=20?'#17613b':'#52677d'}}>
                    <span>{observation.trim().length>=20?'Minimum evidence length met':'At least 20 characters required'}</span>
                    <span style={{fontVariantNumeric:'tabular-nums'}}>{observation.length} / 2000</span>
                  </span>
                </label>
              </div>
            </fieldset>;
          })}

          <div style={{padding:'11px 13px',border:'1px solid #d6e0eb',borderRadius:9,background:'#f8fafc',fontSize:11,lineHeight:1.5,color:'#52677d'}}>
            Ratings are tied to the frozen approved role-specific questions and anchors. WILSY OS does not generate an overall score or automated hire recommendation here. Independent recommendations and selection remain separate governed decisions.
          </div>
        </div>}
      </>}
    </div>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewScoreInput.jsx
 * VERSION: v1.8.0-SCORECARD-THEME-CONTRAST-ISOLATION
 * AUTHORITY BOUNDARY: No client-side panel grants or candidate decisions.
 * TENANT POSTURE: Scoped source interview and principal readback.
 * FAIL-CLOSED POSTURE: Denied, stale, or missing interview blocks scoring.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
