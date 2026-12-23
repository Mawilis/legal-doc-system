/**
 * TITLE: WILSY OS Interview Round Scorecard Input
 * VERSION: v1.14.0-COMPLETED-EVIDENCE-RECONCILIATION
 * CHANGELOG: v1.13.0-ROUND-SCORECARD-READBACK-GUARD loads the immutable round-scorecard register and suppresses a new blank assessment when this reviewer already has a verified scorecard for the exact interview revision.
 * HISTORICAL CHANGELOG: v1.12.0-CANDIDATE-HOVER-EVIDENCE-STATUS gives verification states semantic accessible colours, enforces per-element text fill on the navy progress panel, separates anchor score chips from descriptive evidence, and keeps required markers inline with their labels.
 * CHANGELOG: v1.9.0-ROLE-AGNOSTIC-INTERVIEW-CRAFT supports tenant-defined role rubrics of any approved criterion count; adds segmented progress, visible anchors, rating feedback, evidence emphasis, gold completion states and softer daily-use language without changing the EOS submission contract.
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
const shade = n => n===1 ? '#64748b' : n===2 ? '#47647f' : n===3 ? '#173c70' : '#9a6b18';
const ratingTone = n => ({1:{bg:'#eef1f4',border:'#9aa8b6',ink:'#465565',glow:'rgba(100,116,139,.16)'},2:{bg:'#edf3f7',border:'#7891a8',ink:'#35536e',glow:'rgba(71,100,127,.16)'},3:{bg:'#eaf1fb',border:'#315b91',ink:'#173c70',glow:'rgba(23,60,112,.18)'},4:{bg:'#fbf4e6',border:'#b78b3c',ink:'#795516',glow:'rgba(183,139,60,.18)'},5:{bg:'#fff4d8',border:'#c49a36',ink:'#76520b',glow:'rgba(196,154,54,.24)'}}[n]);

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
  const [roundScorecards, setRoundScorecards] = useState([]);
  useEffect(() => {
    let active = true;
    setRead('PENDING');
    setSessions([]);
    setPlans([]);
    setRoundScorecards([]);
    const id = candidate?.candidate_id;
    if (!tenantId || !id || !scopeKey || !principalId || candidate?.stage !== 'INTERVIEW') {
      setRead('DENIED');
      return () => { active = false; };
    }
    Promise.all([
      hrService.getHiringInterviewSessions(id, tenantId, {limit:100,offset:0}),
      hrService.getHiringInterviewPlans(candidate.requisition_id, tenantId),
      hrService.getHiringInterviewRoundScorecards(id, tenantId, {limit:100,offset:0}),
    ]).then(([page, plans, scorecardPage]) => {
        if (!active) return;
        setSessions(page.items.filter(row => row.candidate_revision === candidate.revision
          && (row.status === 'IN_PROGRESS'
            || (row.status === 'COMPLETED' && !scorecardPage.items.some(scorecard =>
              scorecard.tenant_id === tenantId
              && scorecard.candidate_id === id
              && scorecard.interview_id === row.interview_id
              && scorecard.interview_revision === row.revision
              && scorecard.reviewer_principal_id === principalId
              && /^IRS-[A-F0-9]{32}$/.test(scorecard.scorecard_id || '')
              && /^[a-f0-9]{128}$/.test(scorecard.fingerprint || ''))))
          && row.booking?.panel_principal_ids?.includes(principalId)));
        setPlans(plans.filter(plan => plan.status === 'APPROVED'
          && plan.requisition_id === candidate.requisition_id));
        setRoundScorecards(scorecardPage.items);
        setRead('VERIFIED');
      })
      .catch(error => {
        if (!active) return;
        setRead(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      });
    return () => {active = false;};
  }, [tenantId,candidate?.candidate_id,candidate?.requisition_id,candidate?.revision,candidate?.stage,principalId,scopeKey]);

  const current = sessions.find(row => row.interview_id === value.interview_id);
  const existingScorecard = current && roundScorecards.find(row =>
    row.tenant_id === tenantId && row.candidate_id === candidate?.candidate_id
    && row.interview_id === current.interview_id
    && row.interview_revision === current.revision
    && row.reviewer_principal_id === principalId
    && /^IRS-[A-F0-9]{32}$/.test(row.scorecard_id || '')
    && /^[a-f0-9]{128}$/.test(row.fingerprint || ''));
  const compatiblePlans = plans.filter(plan => current &&
    current.booking?.assessment_plan_id === plan.plan_id &&
    current.booking?.assessment_plan_fingerprint === plan.rubric_fingerprint &&
    current.booking?.competency_codes?.length === plan.criteria.length &&
    plan.criteria.every(c => current.booking.competency_codes.includes(c.code)));
  const selectedPlan = compatiblePlans.find(plan=>plan.plan_id===value.plan_id);
  const choose = id => {
    const session = sessions.find(row => row.interview_id === id);
    onChange(previous => ({
      ...previous,
      interview_id: session?.interview_id || '',
      expected_interview_revision: session?.revision || 0,
      plan_id:'',
      scores:{},
      observations:{},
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
      [data-wilsy-interview-scorecard="true"] :is(h1,h2,h3,h4,p,label,legend,strong,small,span,summary,div):not([data-score-foreground]):not(.wilsy-score-status):not(.wilsy-required-marker) {
        color:#17324f !important;
        -webkit-text-fill-color:#17324f !important;
        text-transform:none !important;
        letter-spacing:normal !important;
        opacity:1 !important;
        text-shadow:none !important;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-status[data-status="verified"] { color:#17613b !important;-webkit-text-fill-color:#17613b !important; }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-status[data-status="pending"] { color:#8a4b08 !important;-webkit-text-fill-color:#8a4b08 !important; }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-status[data-status="denied"],
      [data-wilsy-interview-scorecard="true"] .wilsy-score-status[data-status="unavailable"] { color:#a12626 !important;-webkit-text-fill-color:#a12626 !important; }
      [data-wilsy-interview-scorecard="true"] .wilsy-required-marker { color:#b42318 !important;-webkit-text-fill-color:#b42318 !important;font-weight:850 !important; }
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] .wilsy-progress-title { color:#fff !important;-webkit-text-fill-color:#fff !important; }
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] .wilsy-progress-detail { color:#e4edf7 !important;-webkit-text-fill-color:#e4edf7 !important; }
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] .wilsy-progress-percent { color:#f2cf78 !important;-webkit-text-fill-color:#f2cf78 !important; }
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] .wilsy-progress-message { color:#f8df9b !important;-webkit-text-fill-color:#f8df9b !important; }
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] .wilsy-progress-context { color:#e4edf7 !important;-webkit-text-fill-color:#e4edf7 !important; }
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
      [data-wilsy-interview-scorecard="true"] [aria-label="Assessment progress"] * {
        -webkit-text-fill-color:currentColor !important;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-anchor-row {
        display:grid;grid-template-columns:48px minmax(0,1fr);gap:10px;align-items:stretch;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-anchor-score {
        display:flex;align-items:center;justify-content:center;border-radius:7px;
        background:#e8eef6;color:#173c70 !important;font-weight:850;
        border:1px solid #c6d3e2;padding:7px 3px;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-anchor-description {
        display:flex;align-items:center;padding:8px 10px;border-left:3px solid #b58a36;
        border-radius:0 7px 7px 0;background:#fff;color:#263f59 !important;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-required-label {
        display:inline-flex;align-items:baseline;gap:4px;white-space:nowrap;
      }
      [data-wilsy-interview-scorecard="true"] .wilsy-score-choice { transition:background .16s,border-color .16s,box-shadow .16s,transform .16s; }
      [data-wilsy-interview-scorecard="true"] .wilsy-evidence-prompt { animation:wilsyEvidenceNudge .35s ease-out 1; }
      @keyframes wilsyEvidenceNudge { 0%{box-shadow:0 0 0 0 rgba(196,154,54,0)} 55%{box-shadow:0 0 0 4px rgba(196,154,54,.18)} 100%{box-shadow:0 0 0 0 rgba(196,154,54,0)} }
      @media(prefers-reduced-motion:reduce) { [data-wilsy-interview-scorecard="true"] * { animation:none !important;transition:none !important; } }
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
        <span role="status" className="wilsy-score-status" data-status={read==='VERIFIED'?'verified':read==='DENIED'?'denied':read==='PENDING'?'pending':'unavailable'} style={{
          display:'inline-flex',alignItems:'center',gap:6,padding:'6px 10px',borderRadius:20,
          border:'1px solid '+(read==='VERIFIED'?'#86c5a0':read==='DENIED'?'#e2a8a8':'#c6d3e2'),
          background:read==='VERIFIED'?'#e8f6ed':read==='DENIED'?'#fff0f0':'#edf3f9',
          fontSize:11,fontWeight:800,
          color:read==='VERIFIED'?'#17613b':read==='DENIED'?'#9b2929':'#24496f',
          WebkitTextFillColor:read==='VERIFIED'?'#17613b':read==='DENIED'?'#9b2929':'#24496f'
        }}>
          <span aria-hidden="true" style={{width:7,height:7,borderRadius:9,background:read==='VERIFIED'?'#23834d':read==='DENIED'?'#bd3838':'#58718d'}}/>
          {read==='VERIFIED'?'Verified':read==='PENDING'?'Checking…':read==='DENIED'?'Access denied':'Source unavailable'}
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
            <span className="wilsy-required-label">Assigned interview <span className="wilsy-required-marker" aria-hidden="true">*</span></span>
            <select aria-label="Assigned interview *" required value={current?.interview_id||''} onChange={event=>choose(event.target.value)}
              style={{width:'100%',minHeight:42,padding:'9px 11px',fontSize:13}}>
              <option value="">Choose your assigned interview</option>
              {sessions.map(row=><option key={row.interview_id} value={row.interview_id}>
                {row.booking.interview_type} · {new Date(row.booking.starts_at).toLocaleString()} · Revision {row.revision}
              </option>)}
            </select>
            <small style={{fontSize:11,fontWeight:450,color:'#5a6e83'}}>Your assigned interviews appear here.</small>
          </label>
          {current&&<label style={{display:'grid',gap:6,fontSize:12,fontWeight:750,color:ink}}>
            <span className="wilsy-required-label">Approved role assessment plan <span className="wilsy-required-marker" aria-hidden="true">*</span></span>
            <select required value={selectedPlan?.plan_id||''}
              onChange={event=>onChange(previous=>({...previous,plan_id:event.target.value,
                scores:{},
                observations:{},
              }))} style={{width:'100%',minHeight:42,padding:'9px 11px',fontSize:13}}>
              <option value="">Choose approved role assessment plan</option>
              {compatiblePlans.map(plan=><option key={plan.plan_id} value={plan.plan_id}>
                Version {plan.plan_version} · {plan.plan_id}
              </option>)}
            </select>
            <small style={{fontSize:11,fontWeight:450,color:'#5a6e83'}}>Locked to this interview.</small>
          </label>}
        </div>

        {current?.status==='COMPLETED'&&<p role="status" data-testid="completed-interview-assessment-reconciliation"
         style={{margin:0,padding:11,border:'1px solid #fdba74',borderRadius:8,
           background:'#fff7ed',color:'#9a3412',fontSize:12,lineHeight:1.5}}>
         This interview is already marked Completed. You are recording the missing assessment against its original revision. EOS preserves the completion record and audits this late evidence separately.
       </p>}
       {current?.status==='COMPLETED'&&<p role="status" data-testid="completed-interview-assessment-reconciliation"
          style={{margin:0,padding:11,border:'1px solid #fdba74',borderRadius:8,
            background:'#fff7ed',color:'#9a3412',fontSize:12,lineHeight:1.5}}>
          This interview is already marked Completed. You are recording the missing assessment against its original revision. EOS preserves the completion record and audits this late evidence separately.
        </p>}
        {sessions.length===0&&<p role="status" style={{margin:0,padding:12,border:'1px solid #e6cf9d',borderRadius:8,background:'#fffaf0',color:'#815313',fontSize:12,fontWeight:650}}>
          No active interview assigned to your current principal. Confirm participation and start the interview before recording a scorecard.
        </p>}
        {current&&compatiblePlans.length===0&&<p role="status" style={{margin:0,padding:12,border:'1px solid #e6cf9d',borderRadius:8,background:'#fffaf0',color:'#815313',fontSize:12,fontWeight:650}}>
          No approved assessment plan matches this interview. An authorized HR Manager must prepare a job-related plan, and an independent HR Director must approve it.
        </p>}

        {current&&existingScorecard&&<div role="status" data-testid="scorecard-already-recorded" style={{padding:12,border:'1px solid #86c5a0',borderRadius:8,background:'#e8f6ed',color:'#17613b',fontSize:13,lineHeight:1.5}}>
          <strong style={{display:'block'}}>Your assessment is already recorded</strong>
          <span>EOS readback verified · {existingScorecard.scorecard_id}. This interview revision cannot be scored again by the same reviewer.</span>
        </div>}
        {current&&selectedPlan&&!existingScorecard&&<div style={{display:'grid',gap:16}}>
          <section aria-label="Assessment progress" style={{padding:'15px 16px',border:'1px solid #d6c18a',borderRadius:12,background:'linear-gradient(115deg,#102846,#173b63 72%,#23476b)',display:'grid',gap:11,boxShadow:'0 5px 18px rgba(16,40,70,.12)'}}>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:10,flexWrap:'wrap'}}>
              <div style={{display:'grid',gap:3}}><strong className="wilsy-progress-title" data-score-foreground style={{fontSize:15,color:'#fff',WebkitTextFillColor:'#fff'}}>Your assessment</strong><span className="wilsy-progress-detail" data-score-foreground style={{fontSize:12,color:'#e4edf7',WebkitTextFillColor:'#e4edf7'}}>Unsaved ratings · {evidencedCount} of {totalCriteria} evidenced criteria</span></div>
              <strong className="wilsy-progress-percent" data-score-foreground style={{fontSize:22,color:'#f2cf78',WebkitTextFillColor:'#f2cf78',fontVariantNumeric:'tabular-nums'}}>{completionPercent}%</strong>
            </div>
            <div role="progressbar" aria-label="Evidenced criteria completion" aria-valuemin={0} aria-valuemax={totalCriteria} aria-valuenow={evidencedCount} style={{display:'grid',gridTemplateColumns:'repeat('+Math.max(totalCriteria,1)+',minmax(0,1fr))',gap:5,height:9}}>
              {selectedPlan.criteria.map(item=>{const complete=/^[1-5]$/.test(String(value.scores?.[item.code]||''))&&String(value.observations?.[item.code]||'').trim().length>=20;return <span key={item.code} aria-label={(item.title||item.label||item.code)+(complete?' complete':' incomplete')} style={{display:'block',borderRadius:8,background:complete?'#e9c66d':'rgba(255,255,255,.2)',boxShadow:complete?'0 0 10px rgba(233,198,109,.4)':'none',transition:'background .2s,box-shadow .2s'}}/>;})}
            </div>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:8,flexWrap:'wrap'}}>
              <span className="wilsy-progress-message" data-score-foreground style={{fontSize:12,fontWeight:700,color:evidencedCount===totalCriteria?'#f8df9b':'#e4edf7',WebkitTextFillColor:evidencedCount===totalCriteria?'#f8df9b':'#e4edf7'}}>{evidencedCount===totalCriteria?'Scorecard ready to record':'Keep going — each completed criterion moves you forward'}</span>
              <span className="wilsy-progress-context" data-score-foreground title={'Candidate: '+(candidate.full_name||candidate.display_name||candidate.name||[candidate.first_name,candidate.last_name].filter(Boolean).join(' ')||'Candidate')+' · Interview ID: '+current.interview_id} aria-label={'Candidate '+(candidate.full_name||candidate.display_name||candidate.name||[candidate.first_name,candidate.last_name].filter(Boolean).join(' ')||'Candidate')+'; full interview ID '+current.interview_id} style={{fontSize:11,color:'#c4d2e1',WebkitTextFillColor:'#c4d2e1',cursor:'help',textDecoration:'underline',textDecorationStyle:'dotted',textUnderlineOffset:3}}>Interview · {current.interview_id.slice(0,12)}…</span>
            </div>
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
                    <strong style={{fontSize:14,color:'#142e4a'}}><span className="wilsy-required-label">{title} <span className="wilsy-required-marker" aria-hidden="true">*</span></span></strong>
                    <span style={{fontSize:11,color:'#52677d'}}>Approved weight · {criterion.weight_basis_points/100}%</span>
                  </div>
                </div>
                <span role="status" data-evidence-state={evidenceReady?'evidenced':'required'} style={{flex:'0 0 auto',fontSize:11,fontWeight:800,color:evidenceReady?'#17613b':'#475569',WebkitTextFillColor:evidenceReady?'#17613b':'#475569',background:evidenceReady?'#e7f4eb':'#eef2f6',border:evidenceReady?'1px solid #9bc9a9':'1px solid #cbd5e1',padding:'6px 9px',borderRadius:20,transition:'background .2s,color .2s,border-color .2s'}}>{evidenceReady?'✓ Evidenced':'Evidence required'}</span>
              </div>
              <div style={{padding:'13px 15px',display:'grid',gap:12}}>
                <div style={{display:'grid',gap:5}}>
                  <span style={{fontSize:11,fontWeight:750,color:'#52677d'}}>ASSESSMENT QUESTION</span>
                  <p style={{margin:0,fontSize:13,lineHeight:1.55,color:'#233d58'}}>{criterion.question}</p>
                </div>
                <div style={{padding:'11px 12px',border:'1px solid #d9e2ec',borderRadius:9,background:'#f8fafc',display:'grid',gap:8}}>
                  <strong style={{fontSize:11,color:'#24496f'}}>APPROVED BEHAVIOURAL ANCHORS</strong>
                  {['1','3','5'].map(key=><div key={key} className="wilsy-anchor-row" style={{fontSize:12,lineHeight:1.5}}>
                    <strong className="wilsy-anchor-score">{key} / 5</strong>
                    <span className="wilsy-anchor-description">{criterion.anchors[key]}</span>
                  </div>)}
                  {score>0&&<div aria-live="polite" style={{padding:'8px 10px',borderRadius:7,background:ratingTone(score).bg,border:'1px solid '+ratingTone(score).border,color:ratingTone(score).ink,fontSize:12,fontWeight:700}}>{score===1||score===3||score===5?criterion.anchors[String(score)]:'Your rating of '+score+' sits between the approved '+(score===2?'1 and 3':'3 and 5')+' anchors. Use your judgement against the evidence above.'}</div>}
                </div>

                <div style={{display:'grid',gap:7}}>
                  <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline',gap:8,flexWrap:'wrap'}}>
                    <strong style={{fontSize:12,color:'#17324f'}}><span className="wilsy-required-label">Your rating <span className="wilsy-required-marker" aria-hidden="true">*</span></span></strong>
                    <span style={{fontSize:11,color:'#52677d'}}>Choose the rating that best matches the evidence</span>
                  </div>
                  <div className="wilsy-score-grid" role="radiogroup" aria-label={title+' rating'}
                    style={{display:'grid',gridTemplateColumns:'repeat(5,minmax(0,1fr))',gap:7}}>
                    {[1,2,3,4,5].map(number=><label key={number} className={'wilsy-score-choice'+(score===number?' is-selected':'')} data-rating={number} style={score===number?{background:ratingTone(number).bg,borderColor:ratingTone(number).border,boxShadow:'0 0 0 2px '+ratingTone(number).glow+', inset 0 0 0 1px '+ratingTone(number).border,transform:'translateY(-2px)'}:{}}>
                      <input type="radio" aria-label={String(number)} name={'hr-score-'+code} value={number}
                        required checked={score===number}
                        onChange={()=>onChange(previous=>({...previous,scores:{...previous.scores,[code]:String(number)}}))}/>
                      <span style={{fontSize:19,fontWeight:900,color:ratingTone(number).ink,lineHeight:1.1}}>{number}</span>
                      <span style={{fontSize:10,fontWeight:700,color:score===number?'#173c70':'#52677d',textAlign:'center',lineHeight:1.2}}>
                        {number===1?'Below':number===2?'Emerging':number===3?'Meets':number===4?'Strong':'Exceptional'}
                      </span>
                    </label>)}
                  </div>
                  <div aria-live="polite" style={{minHeight:18,fontSize:12,fontWeight:750,color:score?ratingTone(score).ink:'#52677d'}}>{score?score+' / 5 · '+({1:'Not demonstrated',2:'Limited evidence',3:'Evidence demonstrated',4:'Strong evidence',5:'Consistently demonstrated'}[score]):'Choose the rating that best matches the evidence.'}</div>
                </div>

                <label className={score&&!evidenceReady?'wilsy-evidence-prompt':''} style={{display:'grid',gap:6,fontSize:12,fontWeight:750,color:'#17324f',padding:score?'12px':'0',border:score?'1px solid #d6b75f':'1px solid transparent',borderRadius:10,background:score?'#fffaf0':'transparent',transition:'background .2s,border-color .2s'}}>
                  <span className="wilsy-required-label">Observed evidence supporting this rating <span className="wilsy-required-marker" aria-hidden="true">*</span></span>
                  <span style={{fontSize:11,fontWeight:450,color:'#52677d'}}>Capture specific answers, actions, examples and outcomes. Avoid impressions unrelated to the role.</span>
                  <textarea aria-label={'Observed evidence supporting '+title} required minLength={20} maxLength={2000} rows={4}
                    value={observation} placeholder="What did the candidate actually say or do? Quote or describe the specific evidence."
                    onChange={event=>onChange(previous=>({...previous,observations:{...previous.observations,[code]:event.target.value}}))}/>
                  <span style={{display:'flex',justifyContent:'space-between',gap:8,fontSize:11,fontWeight:450,color:observation.trim().length>=20?'#17613b':'#52677d'}}>
                    <span>{observation.trim().length>=20?'Evidence captured':'Add a little more detail (20 characters minimum)'}</span>
                    <span style={{fontVariantNumeric:'tabular-nums'}}>{observation.length} / 2000</span>
                  </span>
                </label>
              </div>
            </fieldset>;
          })}

          <div style={{padding:'11px 13px',border:'1px solid #d6e0eb',borderRadius:9,background:'#f8fafc',fontSize:11,lineHeight:1.5,color:'#52677d'}}>
            Use the approved role criteria consistently. Scores alone never decide hiring; your assessment informs a separate governed decision.
          </div>
        </div>}
      </>}
    </div>
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewScoreInput.jsx
 * VERSION: v1.13.0-ROUND-SCORECARD-READBACK-GUARD
 * CHANGELOG: v1.13.0-ROUND-SCORECARD-READBACK-GUARD loads immutable scorecard readback before offering a new assessment.
 * CHANGELOG: v1.9.0-ROLE-AGNOSTIC-INTERVIEW-CRAFT supports tenant-defined role rubrics of any approved criterion count; adds segmented progress, visible anchors, rating feedback, evidence emphasis, gold completion states and softer daily-use language without changing the EOS submission contract.
 * AUTHORITY BOUNDARY: No client-side panel grants or candidate decisions.
 * TENANT POSTURE: Scoped source interview and principal readback.
 * FAIL-CLOSED POSTURE: Denied, stale, or missing interview blocks scoring.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
