/**
 * TITLE: WILSY OS Interview Reviewer and Independent Selection Workspace
 * VERSION: v1.13.0-SCORECARD-ACTION-PROP-BINDING
 * CHANGELOG: v1.13.0-SCORECARD-ACTION-PROP-BINDING accepts the wired scorecard
 * command callback so the actual editor action renders and removes inherited
 * pale-gold criterion helper text from the interactive entry surface.
 * CHANGELOG: v1.12.0-ACTUAL-SCORECARD-ENTRY makes the canonical scorecard
 * editor the first reviewer action and hides recommendation selection until a
 * verified scorecard exists, correcting the reversed select-before-score flow.
 * CHANGELOG: v1.11.0-INTERVIEW-REVIEW-WORKBENCH expands the reviewer surface
 * to the available content width, replaces inherited gold field styling with
 * explicit readable semantic text, and makes scorecard completion the primary
 * task without changing EOS commands or readback boundaries.
 * CHANGELOG: v1.10.0-CONFIRMED-SESSION-EXECUTION-HANDOFF keeps the exact-session operations handoff available after internal confirmation, so authorized operators can start the interview when it actually begins; confirmation is not treated as attendance or completion.
 * CHANGELOG: v1.9.0-SCHEDULED-SESSION-OPERATIONS-HANDOFF exposes a navigation-only operations action for a current, revision-verified scheduled session and passes its exact interview ID; attendance and selection remain separate.
 * CHANGELOG: v1.8.0-INTERVIEW-NEXT-ACTION-SIMPLIFICATION makes current-applicant interview setup the primary recovery action, moves revision/source identifiers into a collapsed audit disclosure, and simplifies round selection labels without changing EOS commands or historical evidence.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Enable candidate-level source-backed panel recommendations and
 *          separately authorized selection decisions without auto-hiring.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewDecisionWorkspace.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard, exact-tenant hrService and EOS
 *                           interview evidence/decision router.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.5.0-HR19-SEMANTIC-CONTRAST-ENFORCEMENT scopes CSS-important foreground and WebKit fill to the reusable review title, source-read evidence state, session explanation, action/status, and technical evidence; keeps verified readback informational, scheduled follow-up pending, and prevents legacy People gold/white overrides.
 * HISTORICAL CHANGELOG: v1.4.0-HR19-EXPLAINED-EVIDENCE-REVIEW introduced candidate-independent selector context and source-owned next-action explanation.
 * CHANGELOG: v1.5.0-HR19-SEMANTIC-CONTRAST-ENFORCEMENT makes the current session selector accessible, summarizes source-backed session readiness and action ownership, and explains the difference between scorecard evidence, recommendations, and selection.
 * CHANGELOG: v1.5.0-HR19-SEMANTIC-CONTRAST-ENFORCEMENT prevents reviewer from submitting legacy or prior-round scorecards as new recommendations; historic scores remain read-only charts.\n * HISTORICAL CHANGELOG: v1.2.0-HR19-APPROVED-ROUND-SCORING-CANDIDATE-CHARTS joins protected historical and approved-plan per-interview scorecard evidence, displaying source-verified candidate reviewer charts and round-specific selection.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-CANDIDATE-SOURCE-VERIFIED-RATING-BARS renders restrained, accessible 1–5 reviewer-linked source score bars on the real candidate record; no inferred average or hiring decision.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-SCORECARD-SELECTION-OPERATIONS adds compact
 *            stage-aware reviewer and checker tasks with immutable proof readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Opaque candidate/scorecard references only;
 *                            no names, applicant contact or narrative notes.
 * TENANT BOUNDARY: Tenant/principal/session/candidate changes invalidate reads.
 * AUTHORITY BOUNDARY: EOS grants every review and checker command independently.
 *                     A decision is not a candidate transition or funded offer.
 * FINANCIAL AUTHORITY BOUNDARY: No compensation, payment or settlement action.
 */
import React, {useEffect, useRef, useState} from 'react';
import * as hrService from '../../services/hrService';

const ink = '#143654';
const neutral = '#526780';
const base = {
  border:'1px solid #adc2d8', borderRadius:8, background:'#fff',
  color:ink, padding:'9px 11px', fontSize:13, minHeight:40,
};
const action = {...base,fontWeight:750,cursor:'pointer'};
const sessionLabel = {fontSize:13,fontWeight:750,color:'#143654',WebkitTextFillColor:'#143654',display:'grid',gap:6};
const sessionPicker = {...base,width:'100%',maxWidth:680,color:'#143654',WebkitTextFillColor:'#143654',backgroundColor:'#ffffff'};
const choices = {
  ADVANCE:'Advance candidate',
  HOLD:'Further assessment',
  DECLINE:'Do not advance',
};
const tones = {
  verified:{color:'#166534',background:'#dcfce7'},
  pending:{color:'#92400e',background:'#fef3c7'},
  denied:{color:'#991b1b',background:'#fee2e2'},
  neutral:{color:ink,background:'#e2e8f0'},
};
const scoped = (row, tenantId, candidateId, interviewId) =>
  row?.tenant_id === tenantId && row?.candidate_id === candidateId
  && row?.interview_id === interviewId;

/**
 * @description Present sourced reviewer tasks during INTERVIEW and an independent
 * HR Director checker decision during REFERENCE_CHECK, without IAM shortcuts.
 * @param {Object} props - Current authenticated tenant, principal, candidate and capacity; onRecordScorecard opens the canonical governed scorecard editor; optional onContinueOperations receives the selected interview ID and opens its exact scoped operations workspace without changing business state.
 * @returns {React.ReactElement | null} Evidence-backed task-first controls.
 */
export default function HrInterviewDecisionWorkspace({
  tenantId, principalId, scopeKey, candidate, capacity, onContinueOperations, onRecordScorecard,
}) {
  const candidateId = candidate?.candidate_id;
  const eligible = Boolean(tenantId && principalId && scopeKey && candidateId
    && ['INTERVIEW','REFERENCE_CHECK'].includes(candidate?.stage));
  const [expanded, setExpanded] = useState(false);
  const [sessions, setSessions] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [reviews, setReviews] = useState([]);
  const [scorecards, setScorecards] = useState([]);
  const [selection, setSelection] = useState(null);
  const [state, setState] = useState('NOT_CHECKED');
  const [detail, setDetail] = useState('');
  const [busy, setBusy] = useState(false);
  const [scorecardId, setScorecardId] = useState('');
  const [recommendation, setRecommendation] = useState('ADVANCE');
  const [reviewReason, setReviewReason] = useState('ROLE_COMPETENCIES_ASSESSED');
  const [checkerChoice, setCheckerChoice] = useState('APPROVE');
  const [checkerReason, setCheckerReason] = useState('PANEL_EVIDENCE_REVIEWED');
  const fence = useRef(0);
  const commandKey = useRef(null);

  useEffect(() => {
    fence.current += 1;
    setExpanded(false);
    setSessions([]);
    setSelectedId('');
    setReviews([]);
    setScorecards([]);
    setSelection(null);
    setState('NOT_CHECKED');
    setDetail('');
    commandKey.current = null;
    return () => { fence.current += 1; };
  }, [tenantId, principalId, scopeKey, candidateId, candidate?.revision, candidate?.stage]);

  const selected = sessions.find(row => row.interview_id === selectedId);
  const revisionEvidenceAvailable = Number.isSafeInteger(candidate?.revision)
    && Number.isSafeInteger(selected?.candidate_revision);
  const revisionEvidenceUnavailable = Boolean(selected && !revisionEvidenceAvailable);
  const revisionMismatch = Boolean(selected && revisionEvidenceAvailable
    && selected.candidate_revision !== candidate.revision);
  const isReviewer = revisionEvidenceAvailable && !revisionMismatch
    && candidate?.stage === 'INTERVIEW' && selected?.status === 'IN_PROGRESS'
    && selected?.booking?.panel_principal_ids?.includes(principalId);
  const isChecker = revisionEvidenceAvailable && !revisionMismatch
    && candidate?.stage === 'REFERENCE_CHECK'
    && capacity === 'tenant_hr_director' && selected?.status === 'COMPLETED';
  const currentReviewerRecommendation = reviews.find(row =>
    row.reviewer_principal_id === principalId);
  const disagreements = new Set(reviews.map(row => row.recommendation)).size > 1;
  const panelCount = selected?.booking?.panel_principal_ids?.length || 0;
  const completedReviews = reviews.length;
  const evidenceComplete = panelCount > 0 && completedReviews === panelCount;
  const sessionStatus = selected?.status || 'UNKNOWN';
  const nextWork = revisionMismatch
    ? 'Start a new interview for the current applicant. The earlier interview and its evidence will remain unchanged.'
    : revisionEvidenceUnavailable
      ? 'The source revisions could not be compared. Refresh source evidence; reviewer and selection actions remain unavailable until both revisions are verified.'
    : selection
    ? 'An independent selection is recorded. Candidate stage, reference checks, offers and admission remain separate governed actions.'
    : sessionStatus === 'SCHEDULED'
      ? 'This session is booked, but booking alone does not prove attendance. Verify the actual arrangements, then start the interview when it begins through interview operations.'
      : sessionStatus === 'CONFIRMED'
        ? 'The arrangements are internally confirmed. Open interview operations and start the interview only when it actually begins; then record the panel scorecards and recommendations.'
        : sessionStatus === 'IN_PROGRESS'
        ? isReviewer ? 'Complete your approved scorecard and record your independent recommendation.' : 'The interview is in progress. Assigned panel members must record their approved scorecards and recommendations.'
        : sessionStatus === 'COMPLETED'
          ? evidenceComplete ? 'Panel recommendations are present. The separately authorized HR Director must record the selection decision.' : 'Interview completed, but panel recommendation evidence is still incomplete. Selection must remain blocked.'
          : 'This interview is not in a decision-ready state. Review its source status and available interview operations.';

  const load = async (interviewId = '') => {
    if (!eligible) return;
    const generation = fence.current;
    setState('PENDING');
    setDetail('');
    try {
      const page = await hrService.getHiringInterviewSessions(
        candidateId, tenantId, {limit:100, offset:0},
      );
      if (generation !== fence.current) return;
      setSessions(page.items);
      const nextId = interviewId || selectedId || page.items[0]?.interview_id || '';
      setSelectedId(nextId);
      if (!nextId) {
        setReviews([]);
        setScorecards([]);
        setSelection(null);
        setState('VERIFIED');
        return;
      }
      const source = page.items.find(row=>row.interview_id===nextId);
      if (!source) throw new Error('Interview not part of the current candidate source.');
      const requests = [
        hrService.getHiringInterviewRecommendations(candidateId, nextId, tenantId),
        hrService.getHiringInterviewScorecards(candidateId, tenantId,
          {limit:100,offset:0}),
        hrService.getHiringInterviewRoundScorecards(candidateId, tenantId,
          {limit:100,offset:0}),
      ];
      const results = await Promise.all(requests);
      if (generation !== fence.current) return;
      setReviews(results[0].items);
      setScorecards([...results[1].items,...results[2].items]);
      let prior = null;
      if (source.status === 'COMPLETED') {
        try {
          prior = await hrService.getHiringInterviewSelection(
            candidateId, nextId, tenantId,
          );
        } catch (error) {
          if (error?.response?.status !== 404) throw error;
        }
      }
      if (generation !== fence.current) return;
      setSelection(prior);
      setState('VERIFIED');
    } catch (error) {
      if (generation !== fence.current) return;
      const denied = error?.response?.status === 403;
      setState(denied?'DENIED':'UNAVAILABLE');
      setDetail(denied?'EOS denied access to interview decision evidence.'
        :'Interview decision evidence could not be verified.');
      setReviews([]);
      setScorecards([]);
      setSelection(null);
    }
  };

  const submitRecommendation = async event => {
    event.preventDefault();
    if (!isReviewer || busy || !scorecardId || state!=='VERIFIED') return;
    const generation = fence.current;
    setBusy(true);
    setDetail('');
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const created = await hrService.recordHiringInterviewRecommendation(
        candidateId, selected.interview_id, {
          scorecard_id:scorecardId, recommendation, reason_code:reviewReason,
        }, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      const list = await hrService.getHiringInterviewRecommendations(
        candidateId, selected.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      const stored = list.items.find(row => row.recommendation_id === created?.recommendation_id
        && row.fingerprint === created?.fingerprint
        && row.reviewer_principal_id === principalId);
      if (!stored || !scoped(stored,tenantId,candidateId,selected.interview_id))
        throw new Error('Reviewer recommendation readback did not verify.');
      setReviews(list.items);
      commandKey.current = null;
      setDetail('Reviewer recommendation verified by immutable EOS evidence.');
    } catch (error) {
      if (generation === fence.current) setDetail(
        error?.response?.data?.detail || error?.message || 'Recommendation not verified.',
      );
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  const submitSelection = async event => {
    event.preventDefault();
    if (!isChecker || busy || state!=='VERIFIED' || selection) return;
    const generation = fence.current;
    setBusy(true);
    setDetail('');
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const receipt = await hrService.decideHiringInterviewSelection(
        candidateId, selected.interview_id, {
          expected_candidate_revision:candidate.revision,
          decision:checkerChoice, reason_code:checkerReason,
        }, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      const stored = await hrService.getHiringInterviewSelection(
        candidateId, selected.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      if (!scoped(stored,tenantId,candidateId,selected.interview_id)
        || stored.decision_id !== receipt?.decision_id
        || stored.fingerprint !== receipt?.fingerprint
        || stored.candidate_revision !== candidate.revision)
        throw new Error('Independent selection decision readback did not verify.');
      setSelection(stored);
      commandKey.current = null;
      setDetail('Independent selection persisted in EOS. Candidate-stage advancement is a separate action.');
    } catch (error) {
      if (generation === fence.current) setDetail(
        error?.response?.data?.detail || error?.message || 'Selection not verified.',
      );
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  if (!eligible) return null;
  const stageColor = state==='VERIFIED' ? tones.neutral
    : state==='DENIED'||state==='UNAVAILABLE' ? tones.denied : tones.pending;
  const scored = scorecards.filter(row =>
    /^IRS-[A-F0-9]{32}$/.test(row.scorecard_id || '')
    && row.interview_id === selectedId
    && row.interview_revision === selected?.revision
    && row.reviewer_principal_id === principalId
    && row.candidate_revision === candidate.revision
    && /^[a-f0-9]{128}$/.test(row.fingerprint || ''));

  return <section aria-label="Interview reviewer and selection decisions"
    data-wilsy-interview-review="true"
    style={{gridColumn:'1 / -1',width:'100%',minWidth:0,boxSizing:'border-box',
      display:'grid',gap:16,padding:'20px 22px',
      background:'#f8fbff',border:'1px solid #b9cce1',borderRadius:14,
      boxShadow:'0 8px 24px rgba(20,54,84,0.08)'}}>
    <style>{`
      [data-wilsy-interview-review="true"] [data-review-heading="true"],
      [data-wilsy-interview-review="true"] [data-review-selection-title="true"],
      [data-wilsy-interview-review="true"] [data-review-session-heading="true"] {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        opacity:1 !important;text-shadow:none !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-description="true"],
      [data-wilsy-interview-review="true"] [data-review-help="true"],
      [data-wilsy-interview-review="true"] [data-review-technical="true"] {
        color:#334155 !important;-webkit-text-fill-color:#334155 !important;
        opacity:1 !important;text-shadow:none !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-source-state="VERIFIED"] {
        color:#173c70 !important;-webkit-text-fill-color:#173c70 !important;
        background:#e8f0ff !important;border-left:4px solid #2563eb !important;
      }
      [data-wilsy-interview-review="true"] [data-review-source-state="PENDING"],
      [data-wilsy-interview-review="true"] [data-review-source-state="NOT_CHECKED"] {
        color:#854d0e !important;-webkit-text-fill-color:#854d0e !important;
        background:#fffbeb !important;border-left:4px solid #d97706 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-source-state="DENIED"],
      [data-wilsy-interview-review="true"] [data-review-source-state="UNAVAILABLE"] {
        color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;
        background:#fff1f2 !important;border-left:4px solid #be123c !important;
      }
      [data-wilsy-interview-review="true"] [data-review-next-action="true"] {
        color:#854d0e !important;-webkit-text-fill-color:#854d0e !important;
        background:#fffbeb !important;border-left:4px solid #d97706 !important;
        border-radius:5px;padding:9px 11px;line-height:1.55 !important;
        opacity:1 !important;text-shadow:none !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-next-action="true"] strong {
        color:inherit !important;-webkit-text-fill-color:inherit !important;
      }
      [data-wilsy-interview-review="true"] [data-review-session-label="true"] {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        opacity:1 !important;text-shadow:none !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-session-picker="true"] {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        background:#fff !important;text-transform:none !important;
        letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] {
        width:100% !important;min-width:0 !important;box-sizing:border-box !important;
        display:grid !important;gap:16px !important;padding:18px !important;
        background:#ffffff !important;border:1px solid #9fb8d2 !important;
        border-radius:12px !important;box-shadow:0 4px 14px rgba(20,54,84,0.06) !important;
      }
      [data-wilsy-interview-review="true"] {
        grid-column:1 / -1 !important;align-self:stretch !important;
        width:100% !important;min-width:0 !important;box-sizing:border-box !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] label {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        opacity:1 !important;text-transform:none !important;letter-spacing:normal !important;
        font-size:13px !important;font-weight:750 !important;line-height:1.35 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] select {
        width:100% !important;min-height:48px !important;box-sizing:border-box !important;
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        background:#ffffff !important;border:2px solid #8eabc8 !important;
        border-radius:8px !important;font-size:15px !important;font-weight:650 !important;
        text-transform:none !important;letter-spacing:normal !important;opacity:1 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] button {
        width:100% !important;min-height:50px !important;box-sizing:border-box !important;
        color:#ffffff !important;-webkit-text-fill-color:#ffffff !important;
        background:#123f73 !important;border:2px solid #123f73 !important;
        border-radius:8px !important;font-size:15px !important;font-weight:800 !important;
        text-transform:none !important;letter-spacing:normal !important;opacity:1 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] button:disabled {
        color:#334155 !important;-webkit-text-fill-color:#334155 !important;
        background:#dbe5ef !important;border-color:#9fb2c8 !important;opacity:1 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] button:focus-visible,
      [data-wilsy-interview-review="true"] [data-review-scorecard-panel="true"] select:focus-visible {
        outline:3px solid #f59e0b !important;outline-offset:3px !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-launch="true"] {
        display:grid !important;gap:14px !important;padding:20px !important;
        background:#eef5ff !important;border:2px solid #8fb1d5 !important;
        border-radius:12px !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-launch="true"] button {
        width:100% !important;min-height:56px !important;box-sizing:border-box !important;
        color:#ffffff !important;-webkit-text-fill-color:#ffffff !important;
        background:#0f4c8a !important;border:2px solid #0f4c8a !important;
        border-radius:9px !important;font-size:16px !important;font-weight:850 !important;
        text-transform:none !important;letter-spacing:normal !important;opacity:1 !important;
      }
      [data-wilsy-interview-review="true"] [data-review-scorecard-launch="true"] small {
        color:#334155 !important;-webkit-text-fill-color:#334155 !important;
        opacity:1 !important;text-transform:none !important;letter-spacing:normal !important;
      }
      @media (min-width: 900px) {
        [data-wilsy-interview-review="true"] [data-review-scorecard-fields="true"] {
          grid-template-columns:minmax(0,1.25fr) minmax(0,1fr) minmax(0,1fr) !important;
          align-items:end !important;
        }
        [data-wilsy-interview-review="true"] [data-review-scorecard-submit="true"] {
          grid-column:1 / -1 !important;
        }
      }
    `}</style>
    <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',
      gap:10,flexWrap:'wrap'}}>
      <div>
        <p data-review-description="true" style={{fontSize:11,fontWeight:800,letterSpacing:'.08em',textTransform:'uppercase',color:'#526780',margin:'0 0 4px'}}>INTERVIEW EVIDENCE WORKBENCH</p>
        <h3 data-review-heading="true" style={{fontSize:20,fontWeight:850,color:ink,margin:0}}>Interview review and selection</h3>
        <p data-review-description="true" style={{fontSize:13,color:neutral,margin:'5px 0 0'}}>Complete your evidence first. Recommendations and final selection remain independently governed.</p>
      </div>
      <div style={{display:'flex',gap:8,flexWrap:'wrap',alignItems:'center'}}>
        <button type="button" style={action} disabled={busy}
          onClick={()=>{setExpanded(v=>!v);if(!expanded)void load();}}>
          {expanded?'Close review':'Open review'}
        </button>
      </div>
    </div>
    {expanded && <>
      <p role={state==='DENIED'||state==='UNAVAILABLE'?'alert':'status'}
        data-review-source-state={state}
        style={{fontSize:12,borderRadius:7,padding:'7px 9px',color:stageColor.color,
          background:stageColor.background}}>
        {state==='PENDING'?'Loading interview records…'
          :state==='VERIFIED'?'Interview records loaded. Attendance, assessment and hiring decisions are checked separately.'
          :state==='DENIED'?'You do not have access to these interview records.'
          :state==='UNAVAILABLE'?'Interview records could not be loaded. Try again later.':'Interview records have not been checked.'}
      </p>
      {detail && <p role="status" style={{fontSize:12,color:ink}}>{detail}</p>}
      {state==='VERIFIED'&&sessions.length===0&&
        <p style={{fontSize:12,color:neutral}}>No interview records for this candidate.</p>}
      {state==='VERIFIED'&&sessions.length>0&&<>
        <label data-review-session-label="true" style={sessionLabel}>Interview round
          <select data-review-session-picker="true" style={sessionPicker} value={selectedId}
            aria-describedby="wilsy-interview-session-help"
            onChange={event=>{commandKey.current=null;void load(event.target.value);}}>
            {sessions.map((row,index)=><option key={row.interview_id} value={row.interview_id}>
              {index+1}. {({TECHNICAL:'Technical assessment',STRUCTURED:'Structured interview',PANEL:'Panel interview'}[row.booking?.interview_type]||'Interview')} · {String(row.status||'Unknown').replaceAll('_',' ')} · {row.booking?.starts_at||row.booking?.scheduled_start_at||row.booking?.start_at||'Date not verified'}
            </option>)}
          </select>
        </label>
        <p id="wilsy-interview-session-help" data-review-help="true" style={{fontSize:12,color:neutral,margin:0}}>
          Choose the round you want to review. Opening a round does not change its booking, attendance or decision.
        </p>
        <section aria-label="Selected interview evidence and next action" style={{display:'grid',gap:7,padding:'11px 12px',border:'1px solid #bdcfe0',background:'#fff',borderRadius:8}}>
          <strong data-review-selection-title="true" style={{fontSize:13,color:ink}}>Selected interview · {sessionStatus.replaceAll('_',' ')}</strong>
          {revisionMismatch ? <div role="alert" data-review-revision-mismatch="true"
            style={{display:'grid',gap:8,padding:'10px 11px',border:'1px solid #d8a34b',
              borderLeft:'4px solid #b7791f',borderRadius:8,background:'#fffaf0'}}>
            <strong style={{fontSize:14,color:'#713f12',WebkitTextFillColor:'#713f12'}}>
              A new interview is needed for this applicant
            </strong>
            <p style={{margin:0,fontSize:13,lineHeight:1.45,color:'#713f12',WebkitTextFillColor:'#713f12'}}>
              The earlier interview belongs to an older version of the applicant record. Keep it and all its evidence unchanged; create a separate interview for the current record.
            </p>
            {typeof onContinueOperations === 'function' && <button type="button"
              data-testid="continue-interview-operations"
              style={{...action,justifySelf:'start',background:'#173c70',color:'#fff',
                WebkitTextFillColor:'#fff',minHeight:44,padding:'10px 16px'}}
              onClick={()=>onContinueOperations(selected.interview_id)}>
              Continue interview operations
            </button>}
          </div> : <>
            {revisionEvidenceUnavailable && <p role="alert" data-review-revision-evidence="unavailable"
              style={{margin:0,padding:'9px 11px',borderLeft:'4px solid #b7791f',
                background:'#fffaf0',color:'#713f12',fontSize:12,lineHeight:1.5}}>
              Applicant and interview source revisions are not both available as verified integers. Refresh source evidence before reviewing or recording recommendations or selection. No new interview will be created automatically.
            </p>}
            <span style={{fontSize:12,color:ink}}>Panel feedback: {completedReviews} of {panelCount} recorded{panelCount===0?' (not yet confirmed)':''}.</span>
            <p data-review-next-action="true" style={{fontSize:12,color:ink,margin:0}}><strong>Next action: </strong>{nextWork}</p>
            {['SCHEDULED','CONFIRMED'].includes(sessionStatus) && revisionEvidenceAvailable
              && typeof onContinueOperations === 'function' && <button type="button"
                data-testid="continue-interview-operations"
                style={{...action,justifySelf:'start',background:'#173c70',color:'#fff',
                  WebkitTextFillColor:'#fff',minHeight:44,padding:'10px 16px'}}
                onClick={()=>onContinueOperations(selected.interview_id)}>
                Continue interview operations
              </button>}
          </>}
          <details>
            <summary data-review-session-heading="true" style={{fontSize:12,color:ink,cursor:'pointer'}}>Technical details / Audit evidence</summary>
            <p data-review-technical="true" style={{fontSize:12,color:neutral,overflowWrap:'anywhere'}}>
              Session reference: {selectedId}. Interview status: {sessionStatus}. Interview record loaded: {state==='VERIFIED'?'Yes':'No'}. Panel recommendations: {completedReviews}/{panelCount}.
              Interview candidate revision: {Number.isSafeInteger(selected.candidate_revision)?selected.candidate_revision:'Unavailable'}. Current applicant revision: {Number.isSafeInteger(candidate?.revision)?candidate.revision:'Unavailable'}.
              {revisionMismatch ? ' Historical interview revision mismatch confirmed; existing interview evidence remains unchanged.' : ''}
              Panel recommendations are not a final selection decision.
            </p>
          </details>
        </section>
        <div style={{display:'flex',gap:8,flexWrap:'wrap',alignItems:'center'}}>
          <span style={{fontSize:12,color:ink,fontWeight:700}}>Recorded panel recommendations: {completedReviews}/{panelCount}</span>
          {disagreements&&<span style={{fontSize:12,color:tones.pending.color,background:tones.pending.background,
            borderRadius:7,padding:'4px 7px'}}>Panel disagreement · checker review required</span>}
          {selection&&<span style={{fontSize:12,
            color:selection.decision==='APPROVE'?tones.verified.color:tones.denied.color,
            background:selection.decision==='APPROVE'?tones.verified.background:tones.denied.background,
            borderRadius:7,padding:'4px 7px'}}>
            {selection.decision==='APPROVE'?'Selection approved · verified':'Selection rejected · verified'}
          </span>}
        </div>
        {state==='VERIFIED' && reviews.length>0 &&
          <section aria-label="Interview scores by reviewer" style={{display:'grid',gap:10}}>
            <strong style={{fontSize:13,color:ink}}>Interview scorecards linked to recorded recommendations</strong>
            {reviews.filter(row=>isChecker||currentReviewerRecommendation||
              row.reviewer_principal_id===principalId).map(review=>{
              const card=scorecards.find(x=>x.scorecard_id===review.scorecard_id
                && x.candidate_id===candidateId
                && x.candidate_revision===review.candidate_revision
                && x.reviewer_principal_id===review.reviewer_principal_id
                && x.fingerprint===review.scorecard_fingerprint);
              return <div key={review.recommendation_id} style={{
                background:'#fff',padding:12,border:'1px solid #ccd9e9',borderRadius:9,
                display:'grid',gap:10,
              }}>
                <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
                  <strong style={{fontSize:12,color:ink}}>Reviewer {review.reviewer_principal_id}</strong>
                  <span style={{fontSize:11,color:'#455d75'}}>Interview evidence · {review.recommendation}</span>
                </div>
                {card ? [
                  ['role_competence','Role competence'],
                  ['problem_solving','Problem solving'],
                  ['communication','Communication'],
                  ['professional_conduct','Professional conduct'],
                ].map(([field,label])=>{
                  const n=card.scores?.[field];
                  if (!Number.isInteger(n)||n<1||n>5) return null;
                  return <div key={field} style={{display:'grid',gap:5}}>
                    <div style={{display:'flex',justifyContent:'space-between',fontSize:12,
                      gap:8,color:ink}}>
                      <span>{label}</span><strong>{n} / 5</strong>
                    </div>
                    <div aria-label={label+': '+n+' out of 5'} role="img"
                      style={{display:'flex',gap:4,height:9}}>
                      {[1,2,3,4,5].map(step=><span key={step} style={{flex:1,
                        borderRadius:3,background:step<=n
                          ? n>=4?'#18734a':n===3?'#285990':'#a35a1b'
                          :'#dbe5ef'}}/>)}
                    </div>
                  </div>;
                }):<p style={{fontSize:12,color:'#9b3c2e'}}>
                  Scorecard evidence not available on the current authorized page.
                  No rating is inferred.
                </p>}
              </div>;
            })}
            <p style={{fontSize:11,color:'#52677b'}}>
              Scores are EOS-linked interview evidence, not a hiring percentage or automatic pass.
              A separate authorized HR Director records the selection decision.
            </p>
          </section>}
        <div style={{display:'grid',gap:5}}>
          {reviews.map(row=><div key={row.recommendation_id}
            style={{fontSize:12,color:ink,padding:'7px 9px',background:'#fff',
              border:'1px solid #d6e1ec',borderRadius:7}}>
            Reviewer {row.reviewer_principal_id} · {choices[row.recommendation]} · Scorecard {row.scorecard_id}
          </div>)}
        </div>
        {isReviewer&&!currentReviewerRecommendation&&<section data-review-scorecard-launch="true" aria-label="Actual interview scorecard">
          <div style={{display:'flex',justifyContent:'space-between',gap:14,alignItems:'start',flexWrap:'wrap'}}>
            <div>
              <h4 data-review-heading="true" style={{fontSize:20,fontWeight:850,color:ink,margin:0}}>Actual interview scorecard</h4>
              <p data-review-description="true" style={{fontSize:14,color:neutral,margin:'6px 0 0',maxWidth:780}}>
                Rate the four approved interview criteria using observed evidence. The secure editor verifies the active interview, approved rubric, evidence custody and EOS receipt before anything is marked recorded.
              </p>
            </div>
            <span style={{fontSize:12,fontWeight:800,color:'#854d0e',background:'#fff7d6',padding:'7px 10px',borderRadius:999,whiteSpace:'nowrap'}}>
              Required before recommendation
            </span>
          </div>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(180px,1fr))',gap:10}}>
            {['Role competence','Problem solving','Communication','Professional conduct'].map(label=><div key={label} style={{padding:'12px 14px',background:'#fff',border:'1px solid #b8cce2',borderRadius:9,color:ink,fontWeight:750}}>{label}<small style={{display:'block',marginTop:4,color:neutral,fontWeight:500}}>1–5 evidence rating</small></div>)}
          </div>
          {typeof onRecordScorecard==='function' && <button type="button" onClick={onRecordScorecard}>
            Open actual scorecard editor
          </button>}
          {scored.length>0&&<p role="status" style={{margin:0,fontSize:13,color:'#166534',fontWeight:750}}>Verified scorecard available. You may open the editor to review the recorded assessment, then continue to your recommendation.</p>}
        </section>}
        {isReviewer&&!currentReviewerRecommendation&&scored.length>0&&
          <form data-review-scorecard-panel="true" onSubmit={submitRecommendation}>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline',gap:12,flexWrap:'wrap'}}>
              <div>
                <h4 data-review-heading="true" style={{fontSize:18,fontWeight:850,color:ink,margin:0}}>Complete your scorecard</h4>
                <p data-review-description="true" style={{fontSize:13,color:neutral,margin:'4px 0 0'}}>Use the approved recorded scorecard before giving an independent recommendation.</p>
              </div>
              <span style={{fontSize:12,fontWeight:800,color:scored.length?'#166534':'#854d0e',background:scored.length?'#dcfce7':'#fff7d6',padding:'6px 9px',borderRadius:999}}>
                {scored.length?'Scorecard ready':'Scorecard required'}
              </span>
            </div>
            <div data-review-scorecard-fields="true" style={{display:'grid',gap:12}}>
            <label>My verified scorecard
              <select required value={scorecardId}
                onChange={e=>{setScorecardId(e.target.value);commandKey.current=null;}}>
                <option value="">Select recorded scorecard</option>
                {scored.map(row=><option key={row.scorecard_id} value={row.scorecard_id}>
                  {row.scorecard_id} {row.plan_id?'· Approved plan v'+row.plan_version:''}
                </option>)}
              </select>
            </label>
            {scored.length===0&&<p style={{fontSize:12,color:tones.pending.color}}>
              Record and verify your interview scorecard before recommending.
            </p>}
            <label>Recommendation
              <select value={recommendation}
                onChange={e=>{setRecommendation(e.target.value);commandKey.current=null;}}>
                {Object.entries(choices).map(([value,label])=><option value={value} key={value}>{label}</option>)}
              </select>
            </label>
            <label>Reason basis
              <select value={reviewReason}
                onChange={e=>{setReviewReason(e.target.value);commandKey.current=null;}}>
                <option value="ROLE_COMPETENCIES_ASSESSED">Role competencies assessed</option>
                <option value="TECHNICAL_EVIDENCE_REVIEWED">Technical evidence reviewed</option>
                <option value="FURTHER_ASSESSMENT_NEEDED">Further assessment needed</option>
                <option value="ROLE_REQUIREMENTS_NOT_MET">Role requirements not met</option>
              </select>
            </label>
            </div>
            <button data-review-scorecard-submit="true" type="submit" style={{...action,background:'#123f73',color:'#fff'}} disabled={busy||!scorecardId}>
              {busy?'Recording…':'Record my recommendation'}
            </button>
          </form>}
        {isChecker&&!selection&&<form onSubmit={submitSelection}
          style={{display:'grid',gap:10,borderTop:'1px solid #d6e1ec',paddingTop:12}}>
          <strong style={{fontSize:13,color:ink}}>Independent selection decision</strong>
          <label style={{fontSize:12,color:ink}}>Decision
            <select style={base} value={checkerChoice}
              onChange={e=>{setCheckerChoice(e.target.value);commandKey.current=null;}}>
              <option value="APPROVE">Approve selection</option>
              <option value="REJECT">Reject selection</option>
            </select>
          </label>
          <label style={{fontSize:12,color:ink}}>Decision basis
            <select style={base} value={checkerReason}
              onChange={e=>{setCheckerReason(e.target.value);commandKey.current=null;}}>
              <option value="PANEL_EVIDENCE_REVIEWED">Panel evidence reviewed</option>
              <option value="ROLE_CRITERIA_APPLIED">Role criteria applied</option>
              <option value="REVIEWER_DISAGREEMENT_REVIEWED">Reviewer disagreement reviewed</option>
              <option value="EVIDENCE_INSUFFICIENT">Evidence insufficient</option>
            </select>
          </label>
          <button type="submit" style={{...action,background:'#173c70',color:'#fff',justifySelf:'start'}}
            disabled={busy||reviews.length!==(selected?.booking?.panel_principal_ids?.length||0)}>
            {busy?'Recording…':'Record independent decision'}
          </button>
        </form>}
        {selected?.status==='COMPLETED'&&!selection&&!isChecker&&
          <p style={{fontSize:12,color:tones.pending.color}}>Independent HR Director selection is pending.</p>}
        {selection?.decision==='APPROVE'&&
          <p style={{fontSize:12,color:ink}}>Approval is verified. The existing candidate-stage command must separately confirm reference checks before preparing an offer.</p>}
      </>}
      <button type="button" style={action} disabled={busy}
        onClick={()=>{commandKey.current=null;void load(selectedId);}}>Refresh source evidence</button>
    </>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewDecisionWorkspace.jsx
 * VERSION: v1.13.0-SCORECARD-ACTION-PROP-BINDING
 * AUTHORITY BOUNDARY: Evidence is readback only; EOS owns reviewer/checker IAM.
 * TENANT POSTURE: Every command and read is exact authenticated scope.
 * FAIL-CLOSED POSTURE: No invented panel, consent, selected stage or offer.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
