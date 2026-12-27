/**
 * TITLE: WILSY OS Interview Reviewer and Independent Selection Workspace
 * VERSION: v1.21.0-FOUNDER-REJECTION-TRUTH
 * CHANGELOG: v1.21.0-FOUNDER-REJECTION-TRUTH presents rejected selection as a terminal no-advance decision instead of describing every source-bound decision as approved.
 * CHANGELOG: v1.14.0-CURRENT-APPROVER-REVALIDATION rechecks the original selector's current tenant HR Director eligibility and authority basis for recorded decisions, and withholds Selected handoff when authority or panel evidence is stale.
 * CHANGELOG: v1.12.0-NAMED-SELECTION-APPROVER reads the exact eligible tenant HR Director office-holder set for both pending and recorded decisions, displays the named next approver, and revalidates the selector's current authority before enabling Selected handoff.
 * CHANGELOG: v1.10.0-EXACT-PANEL-EVIDENCE-GATE exposes stage transitions only after every assigned reviewer has one exact, fingerprint-linked EOS scorecard and recommendation.
 * CHANGELOG: v1.10.0-EXACT-PANEL-EVIDENCE-GATE exposes the verified HR Manager transitions to Reference checks and, after independent Director approval, Selected; EOS continues to authorize each command.
 * CHANGELOG: v1.8.0-HR-MANAGER-SELECTED-STAGE-HANDOFF explicitly directs HR Manager to advance an HR Director-approved candidate from REFERENCE_CHECK to SELECTED before offer creation.
 * CHANGELOG: v1.7.0-HR-SINGLE-OFFICE-HOLDER-SELECTION makes the actual sequence explicit: HR Manager advances a completed interview to reference checks, the authorised HR Director records selection, and HR Manager advances a verified approval to Selected before offer creation. A sole HR Director may decide under the source-verified single-office-holder rule.
 * CHANGELOG: v1.6.0-HR21-SCORECARD-FIRST-REVIEW launches the existing approved-plan scorecard directly from reviewer next action and enforces readable navy controls against inherited gold styling.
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
 * CHANGELOG: v1.5.0-HR19-SEMANTIC-CONTRAST-ENFORCEMENT prevents reviewer from submitting legacy or prior-round scorecards as new recommendations; historic scores remain read-only charts.
 * HISTORICAL CHANGELOG: v1.2.0-HR19-APPROVED-ROUND-SCORING-CANDIDATE-CHARTS joins protected historical and approved-plan per-interview scorecard evidence, displaying source-verified candidate reviewer charts and round-specific selection.
 * HISTORICAL CHANGELOG: v1.1.0-HR19-CANDIDATE-SOURCE-VERIFIED-RATING-BARS renders restrained, accessible 1–5 reviewer-linked source score bars on the real candidate record; no inferred average or hiring decision.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-SCORECARD-SELECTION-OPERATIONS adds compact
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
import { isInterviewEvidenceRevision } from './interviewScorecardEvidence.js';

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
 * @param {Object} props - Current authenticated tenant, principal, candidate and capacity.
 * @returns {React.ReactElement | null} Evidence-backed task-first controls.
 */
export default function HrInterviewDecisionWorkspace({
  tenantId, principalId, scopeKey, candidate, capacity, onOpenScorecard, onOpenStageTransition,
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
  const [selectionAuthority, setSelectionAuthority] = useState(null);
  const [selectionAuthorityStatus, setSelectionAuthorityStatus] = useState('NOT_CHECKED');
  const [state, setState] = useState('NOT_CHECKED');
  const [detail, setDetail] = useState('');
  const [busy, setBusy] = useState(false);
  const [scorecardId, setScorecardId] = useState('');
  const [recommendation, setRecommendation] = useState('ADVANCE');
  const [reviewReason, setReviewReason] = useState('ROLE_COMPETENCIES_ASSESSED');
  const [checkerChoice, setCheckerChoice] = useState('APPROVE');
  const [checkerReason, setCheckerReason] = useState('PANEL_EVIDENCE_REVIEWED');
  const [founderReason, setFounderReason] = useState("Founder reviewed completed interview and panel evidence for the company's first hire.");
  const [founderAck, setFounderAck] = useState(false);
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
    setSelectionAuthority(null);
    setSelectionAuthorityStatus('NOT_CHECKED');
    setState('NOT_CHECKED');
    setDetail('');
    setFounderAck(false);
    setFounderReason("Founder reviewed completed interview and panel evidence for the company's first hire.");
    commandKey.current = null;
    return () => { fence.current += 1; };
  }, [tenantId, principalId, scopeKey, candidateId, candidate?.revision, candidate?.stage, capacity]);

  const selected = sessions.find(row => row.interview_id === selectedId);
  const isReviewer = candidate?.stage === 'INTERVIEW'
    && selected?.status === 'IN_PROGRESS'
    && selected?.booking?.panel_principal_ids?.includes(principalId);
  const eligibleApprover = selectionAuthority?.items?.some(row=>row.principal_id===principalId);
  const isChecker = candidate?.stage === 'REFERENCE_CHECK'
    && capacity === 'tenant_hr_director' && selected?.status === 'COMPLETED'
    && selectionAuthorityStatus === 'VERIFIED' && eligibleApprover;
  const isFounderApprover = candidate?.stage === 'REFERENCE_CHECK'
    && ['tenant_owner','owner','founder'].includes(String(capacity || '').toLowerCase())
    && selected?.status === 'COMPLETED'
    && selectionAuthorityStatus === 'VERIFIED'
    && selectionAuthority?.decision_route === 'FOUNDER_FIRST_HIRE'
    && eligibleApprover;
  const currentReviewerRecommendation = reviews.find(row =>
    row.reviewer_principal_id === principalId);
  const disagreements = new Set(reviews.map(row => row.recommendation)).size > 1;
  const panelPrincipalIds = selected?.booking?.panel_principal_ids || [];
  const panelCount = panelPrincipalIds.length;
  const completedReviews = reviews.length;
  const evidenceComplete = panelCount > 0
    && new Set(panelPrincipalIds).size === panelCount
    && panelPrincipalIds.every(reviewerId => {
      const matchingRecommendations = reviews.filter(row =>
        scoped(row,tenantId,candidateId,selected?.interview_id)
        && row.reviewer_principal_id === reviewerId
        && isInterviewEvidenceRevision(selected,row.interview_revision)
        && /^IRS-[A-F0-9]{32}$/.test(row.scorecard_id || '')
        && /^[a-f0-9]{128}$/.test(row.scorecard_fingerprint || '')
        && /^[a-f0-9]{128}$/.test(row.fingerprint || '')
        && Object.prototype.hasOwnProperty.call(choices,row.recommendation));
      if (matchingRecommendations.length !== 1) return false;
      const recommendation = matchingRecommendations[0];
      const matchingScorecards = scorecards.filter(row =>
        scoped(row,tenantId,candidateId,selected?.interview_id)
        && row.reviewer_principal_id === reviewerId
        && row.candidate_revision === selected.candidate_revision
        && isInterviewEvidenceRevision(selected,row.interview_revision)
        && row.scorecard_id === recommendation.scorecard_id
        && row.fingerprint === recommendation.scorecard_fingerprint);
      return matchingScorecards.length === 1;
    });
  const sessionStatus = selected?.status || 'UNKNOWN';
  const canAdvanceToReferenceChecks = state==='VERIFIED' && !busy
    && capacity==='tenant_hr_manager' && candidate?.stage==='INTERVIEW' && sessionStatus==='COMPLETED'
    && evidenceComplete && typeof onOpenStageTransition==='function';
  const approverNames = (selectionAuthority?.items || [])
    .map(row=>row.display_name).filter(Boolean);
  const currentPanelBasis = reviews
    .filter(row=>scoped(row,tenantId,candidateId,selected?.interview_id))
    .map(row=>[row.reviewer_principal_id,row.fingerprint])
    .sort((a,b)=>a[0].localeCompare(b[0]));
  const selectionEvidenceBound = Boolean(selection?.candidate_revision === candidate?.revision
    && ['SOLE_HR_DIRECTOR','INDEPENDENT_HR_DIRECTOR','CANONICAL_FOUNDER_FIRST_HIRE'].includes(selection?.authority_basis)
    && selectionAuthorityStatus === 'VERIFIED'
    && selection?.authority_basis === selectionAuthority?.authority_basis
    && selectionAuthority?.items?.some(row=>row.principal_id===selection?.selector_principal_id)
    && Array.isArray(selection?.panel_basis)
    && JSON.stringify(selection.panel_basis) === JSON.stringify(currentPanelBasis)
    && evidenceComplete);
  const canAdvanceToSelected = state==='VERIFIED' && !busy
    && (capacity==='tenant_hr_manager' || isFounderApprover) && candidate?.stage==='REFERENCE_CHECK'
    && selection?.decision==='APPROVE' && selectionEvidenceBound
    && typeof onOpenStageTransition==='function';
  const nextWork = selection
    ? selection?.decision === 'REJECT'
      ? 'SELECTION REJECTED · The recorded decision is final for this first-hire route. The candidate cannot advance to Selected or an offer through this decision.'
      : selectionEvidenceBound
      ? candidate?.stage==='REFERENCE_CHECK'
        ? selection?.authority_basis === 'CANONICAL_FOUNDER_FIRST_HIRE' ? 'FOUNDER DECISION APPROVED · Your first-hire Founder decision is complete. The HR Manager is now responsible for the separate “Advance approved candidate to Selected” stage transition. No second selection approval is required.' : 'SELECTION APPROVED · The HR Director decision is complete. The HR Manager is now responsible for the separate “Advance approved candidate to Selected” stage transition. No second selection approval is required.'
        : candidate?.stage==='SELECTED'
          ? 'SELECTION APPROVED · Candidate is already at Selected. The HR Manager may proceed to the separately governed offer workflow; this approval does not create or issue an offer.'
          : candidate?.stage==='OFFER'
            ? 'SELECTION APPROVED · Candidate has progressed to Offer. Continue in the governed offer workflow; selection approval does not authorize signing or employee admission.'
            : 'SELECTION APPROVED · Your decision is current. The next candidate-stage action must be completed by the separately authorized HR operator for the candidate’s current stage.'
      : 'A selection record exists, but its current HR Director authority or panel evidence could not be verified. Candidate advancement remains blocked; refresh the source and resolve the stale approval.'
    : sessionStatus === 'SCHEDULED'
      ? 'This session is booked, but booking alone does not prove attendance. Record the actual arrangement and start the interview through the interview operations actions.'
      : sessionStatus === 'IN_PROGRESS'
        ? isReviewer ? 'Complete your approved scorecard and record your independent recommendation.' : 'The interview is in progress. Assigned panel members must record their approved scorecards and recommendations.'
        : sessionStatus === 'COMPLETED'
          ? candidate?.stage === 'REFERENCE_CHECK'
            ? isFounderApprover ? 'You are the verified canonical Founder for this first-hire decision. Review the exact panel evidence and record an explicit Founder decision.'
              : isChecker ? 'You are the current eligible HR Director. Review the exact panel evidence and record the independent selection decision.'
              : approverNames.length ? `Awaiting independent selection approval from ${approverNames.join(', ')} in active HR Director capacity.`
                : "For WILSY's first hire, switch to the verified Founder/Owner capacity to record the canonical Founder first-hire decision. Other tenants must use their active HR Director office-holder."
            : evidenceComplete ? 'Panel recommendations are present. HR Manager must advance the completed interview to reference checks; the HR Director then records the selection decision.' : 'Interview completed, but panel recommendation evidence is still incomplete. Progression must remain blocked.'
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
        setSelectionAuthority(null);
        setSelectionAuthorityStatus('NOT_REQUIRED');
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
      let authority = null;
      let authorityStatus = 'NOT_REQUIRED';
      const approverCapacity = capacity === 'tenant_hr_director'
        || ['tenant_owner','owner','founder'].includes(String(capacity || '').toLowerCase());
      // A manager reviewing a completed interview before any selection exists
      // is not the selection approver. Do not query the HR Director directory
      // from that capacity: canonical WILSY first-hire decisions are made by
      // the verified Founder/Owner, not by manufacturing an HR Director.
      // Once a decision exists, every operator still re-reads current authority
      // so the separate Selected-stage handoff remains source-bound.
      const shouldReadAuthority = candidate?.stage === 'REFERENCE_CHECK'
        && source.status === 'COMPLETED' && (prior !== null || approverCapacity);
      if (shouldReadAuthority) {
        try {
          authority = await hrService.getHiringInterviewSelectionAuthority(
            candidateId, nextId, tenantId,
          );
          if (authority.candidate_revision !== candidate?.revision) {
            throw new Error('Selection approver projection is not bound to the current candidate revision.');
          }
          authorityStatus = 'VERIFIED';
        } catch (authorityError) {
          authorityStatus = authorityError?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE';
        }
      } else if (candidate?.stage === 'REFERENCE_CHECK' && source.status === 'COMPLETED') {
        authorityStatus = 'NOT_ELIGIBLE';
      }
      if (generation !== fence.current) return;
      setSelection(prior);
      setSelectionAuthority(authority);
      setSelectionAuthorityStatus(authorityStatus);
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
      setSelectionAuthority(null);
      setSelectionAuthorityStatus('UNAVAILABLE');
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
    if ((!isChecker && !isFounderApprover) || busy || state!=='VERIFIED' || selection) return;
    const generation = fence.current;
    setBusy(true);
    setDetail('');
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const receipt = isFounderApprover
        ? await hrService.decideFounderFirstHireInterviewSelection(
            candidateId, selected.interview_id, {
              expected_candidate_revision:candidate.revision,
              decision:checkerChoice, reason_code:founderReason,
              founder_exception_acknowledged:true,
            }, tenantId, commandKey.current,
          )
        : await hrService.decideHiringInterviewSelection(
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
        || stored.candidate_revision !== candidate.revision
        || !Array.isArray(stored.panel_basis)
        || JSON.stringify(stored.panel_basis) !== JSON.stringify(currentPanelBasis))
        throw new Error('Independent selection decision readback did not verify against the current panel evidence.');
      setSelection(stored);
      commandKey.current = null;
      setDetail(isFounderApprover
        ? 'Founder first-hire decision persisted in EOS and verified by immutable readback. Candidate-stage advancement is a separate action.'
        : 'Independent selection persisted in EOS. Candidate-stage advancement is a separate action.');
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
    style={{gridColumn:'1 / -1',display:'grid',gap:10,padding:12,
      background:'#f8fbff',border:'1px solid #cfdded',borderRadius:10}}>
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
      [data-wilsy-interview-review="true"] label,
      [data-wilsy-interview-review="true"] label span,
      [data-wilsy-interview-review="true"] label strong {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        opacity:1 !important;text-transform:none !important;letter-spacing:normal !important;
        font-size:13px !important;font-weight:650 !important;
      }
      [data-wilsy-interview-review="true"] input,
      [data-wilsy-interview-review="true"] select,
      [data-wilsy-interview-review="true"] textarea {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        background:#fff !important;border:1px solid #9eb4cd !important;
        text-transform:none !important;letter-spacing:normal !important;
      }
      [data-wilsy-interview-review="true"] [data-review-session-picker="true"] {
        color:#143654 !important;-webkit-text-fill-color:#143654 !important;
        background:#fff !important;text-transform:none !important;
        letter-spacing:normal !important;
      }
    `}</style>
    <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',
      gap:10,flexWrap:'wrap'}}>
      <div>
        <h3 data-review-heading="true" style={{fontSize:14,fontWeight:800,color:ink}}>Interview review and selection</h3>
        <p data-review-description="true" style={{fontSize:12,color:neutral}}>Independent scorecard recommendations and governed checker decisions.</p>
      </div>
      <button type="button" style={action} disabled={busy}
        onClick={()=>{setExpanded(v=>!v);if(!expanded)void load();}}>
        {expanded?'Close review':'Open review'}
      </button>
    </div>
    {expanded && <>
      <p role={state==='DENIED'||state==='UNAVAILABLE'?'alert':'status'}
        data-review-source-state={state}
        style={{fontSize:12,borderRadius:7,padding:'7px 9px',color:stageColor.color,
          background:stageColor.background}}>
        {state==='PENDING'?'Checking evidence…'
          :state==='VERIFIED'?'EOS source read verified · This does not confirm attendance, a complete scorecard or selection.'
          :state==='DENIED'?'Evidence access denied'
          :state==='UNAVAILABLE'?'Evidence unavailable':'Not yet checked'}
      </p>
      {detail && <p role="status" style={{fontSize:12,color:ink}}>{detail}</p>}
      {state==='VERIFIED'&&sessions.length===0&&
        <p style={{fontSize:12,color:neutral}}>No interview records for this candidate.</p>}
      {state==='VERIFIED'&&sessions.length>0&&<>
        {(isChecker||isFounderApprover)&&!selection&&<form onSubmit={submitSelection}
          style={{display:'grid',gap:10,borderTop:'1px solid #d6e1ec',paddingTop:12}}>
          <strong style={{fontSize:13,color:ink}}>{isFounderApprover?'Founder first-hire selection decision':'Independent selection decision'}</strong>
          <label style={{fontSize:12,color:ink}}>Decision
            <select style={base} value={checkerChoice}
              onChange={e=>{setCheckerChoice(e.target.value);commandKey.current=null;}}>
              <option value="APPROVE">Approve selection</option>
              <option value="REJECT">Reject selection</option>
            </select>
          </label>
          {!isFounderApprover&&<label style={{fontSize:12,color:ink}}>Decision basis
            <select style={base} value={checkerReason}
              onChange={e=>{setCheckerReason(e.target.value);commandKey.current=null;}}>
              <option value="PANEL_EVIDENCE_REVIEWED">Panel evidence reviewed</option>
              <option value="ROLE_CRITERIA_APPLIED">Role criteria applied</option>
              <option value="REVIEWER_DISAGREEMENT_REVIEWED">Reviewer disagreement reviewed</option>
              <option value="EVIDENCE_INSUFFICIENT">Evidence insufficient</option>
            </select>
          </label>}
          {isFounderApprover&&<>
            <label style={{fontSize:12,color:ink}}>Founder decision rationale (20–120 characters)
              <textarea required minLength={20} maxLength={120} rows={3} value={founderReason}
                onChange={e=>{setFounderReason(e.target.value);commandKey.current=null;}}
                style={{...base,width:'100%',minHeight:76}}/>
            </label>
            <label style={{display:'flex',gap:8,alignItems:'flex-start',fontSize:12,color:ink}}>
              <input type="checkbox" checked={founderAck} onChange={e=>setFounderAck(e.target.checked)}/>
              I acknowledge this is the exceptional canonical Founder first-hire decision, not independent maker-checker approval. EOS must reverify my Owner authority and durable Founder designation.
            </label>
          </>}
          <button type="submit" style={{...action,background:'#173c70',color:'#fff',justifySelf:'start'}}
            disabled={busy||!evidenceComplete||reviews.length!==(selected?.booking?.panel_principal_ids?.length||0)||(isFounderApprover&&(founderReason.trim().length<20||!founderAck))}>
            {busy?'Recording…':isFounderApprover?'Record Founder first-hire decision':'Record independent decision'}
          </button>
        </form>}
        <label data-review-session-label="true" style={sessionLabel}>Select interview session
          <select data-review-session-picker="true" style={sessionPicker} value={selectedId}
            aria-describedby="wilsy-interview-session-help"
            onChange={event=>{commandKey.current=null;void load(event.target.value);}}>
            {sessions.map((row,index)=><option key={row.interview_id} value={row.interview_id}>
              {index+1}. {row.booking?.interview_type||'Interview'} · {String(row.status||'Unknown').replaceAll('_',' ')} · {row.booking?.scheduled_start_at||row.booking?.start_at||'Date not verified'}
            </option>)}
          </select>
        </label>
        <p id="wilsy-interview-session-help" data-review-help="true" style={{fontSize:12,color:neutral,margin:0}}>
          Choose the actual interview round to inspect its EOS evidence. Selecting a session only loads records; it does not record attendance, approve a candidate or create an offer.
        </p>
        <section aria-label="Selected interview evidence and next action" style={{display:'grid',gap:7,padding:'11px 12px',border:'1px solid #bdcfe0',background:'#fff',borderRadius:8}}>
          <strong data-review-selection-title="true" data-status={sessionStatus} style={{
             display:'inline-flex',alignItems:'center',gap:7,justifySelf:'start',width:'fit-content',
             fontSize:12,fontWeight:800,letterSpacing:'.015em',padding:'6px 10px',borderRadius:999,
             color:sessionStatus==='COMPLETED'?'#166534':sessionStatus==='IN_PROGRESS'?'#1d4ed8':sessionStatus==='CANCELLED'?'#991b1b':'#854d0e',
             background:sessionStatus==='COMPLETED'?'#dcfce7':sessionStatus==='IN_PROGRESS'?'#dbeafe':sessionStatus==='CANCELLED'?'#fee2e2':'#fef3c7',
             border:'1px solid '+(sessionStatus==='COMPLETED'?'#86efac':sessionStatus==='IN_PROGRESS'?'#93c5fd':sessionStatus==='CANCELLED'?'#fca5a5':'#fcd34d')
           }}>Selected interview · {sessionStatus.replaceAll('_',' ')}</strong>
          <span style={{fontSize:12,color:ink}}>Panel recommendations: {completedReviews} of {panelCount} recorded{panelCount===0?' (panel membership not verified)':''}.</span>
          <p data-review-next-action="true" style={{fontSize:12,color:ink,margin:0}}><strong>Next action: </strong>{nextWork}</p>
          {canAdvanceToReferenceChecks&&<button type="button" data-review-stage-action="reference-checks"
            style={{...action,justifySelf:'start',background:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',borderColor:'#173c70',minHeight:44,padding:'10px 16px'}}
            onClick={()=>onOpenStageTransition(candidate)}>Advance to reference checks</button>}
          {canAdvanceToSelected&&<button type="button" data-review-stage-action="selected"
            style={{...action,justifySelf:'start',background:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',borderColor:'#173c70',minHeight:44,padding:'10px 16px'}}
            onClick={()=>onOpenStageTransition(candidate,{
              selectionApprovalVerified:true,
              interviewId:selected.interview_id,
              decisionId:selection.decision_id,
              decisionFingerprint:selection.fingerprint,
              candidateRevision:selection.candidate_revision,
              panelBasis:selection.panel_basis,
            })}>Advance approved candidate to Selected</button>}
          <details>
            <summary data-review-session-heading="true" style={{fontSize:12,color:ink,cursor:'pointer'}}>Technical evidence and source references</summary>
            <p data-review-technical="true" style={{fontSize:12,color:neutral,overflowWrap:'anywhere'}}>Session reference: {selectedId}. EOS session status: {sessionStatus}. Source read verified: {state==='VERIFIED'?'Yes':'No'}. Panel recommendations are not a final selection decision.</p>
          </details>
        </section>
        <div style={{display:'flex',gap:8,flexWrap:'wrap',alignItems:'center'}}>
          <span style={{fontSize:12,color:ink,fontWeight:700}}>Recorded panel recommendations: {completedReviews}/{panelCount}</span>
          {disagreements&&<span style={{fontSize:12,color:tones.pending.color,background:tones.pending.background,
            borderRadius:7,padding:'4px 7px'}}>Panel disagreement · checker review required</span>}
          {selection&&<span style={{fontSize:12,
            color:selection.decision==='APPROVE'
              ?selectionEvidenceBound?tones.verified.color:tones.pending.color
              :tones.denied.color,
            background:selection.decision==='APPROVE'
              ?selectionEvidenceBound?tones.verified.background:tones.pending.background
              :tones.denied.background,
            borderRadius:7,padding:'4px 7px'}}>
            {selection.decision==='APPROVE'
              ?selectionEvidenceBound?'Selection approved · current':'Selection approval recorded · revalidation required'
              :'Selection rejected · verified'}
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
        {isReviewer&&!currentReviewerRecommendation&&
          <section aria-label="Your interview assessment and recommendation" style={{display:'grid',gap:12,
            padding:14,border:'1px solid #b8cbe0',borderRadius:10,background:'#f8fbff'}}>
            <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:10,flexWrap:'wrap'}}>
              <div style={{display:'grid',gap:3}}>
                <strong style={{fontSize:15,color:ink}}>Your interview scorecard</strong>
                <span style={{fontSize:12,color:'#435b76'}}>Complete the approved competency assessment before recording your recommendation.</span>
              </div>
              {!scored.length&&<button type="button" data-review-open-scorecard="true" style={{...action,
                background:'#173c70',color:'#fff',borderColor:'#173c70',minHeight:44,padding:'10px 16px'}}
                onClick={()=>onOpenScorecard?.(selected)}>Complete interview scorecard</button>}
            </div>
            {scored.length===0&&<p role="status" style={{margin:0,fontSize:12,color:'#435b76'}}>
              No scorecard has been recorded for this interview round. Open the scorecard to rate the approved competencies and record observed evidence. You do not need to upload a document.
            </p>}
            {scored.length>0&&<form data-review-recommendation-form="true" onSubmit={submitRecommendation} style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(220px,1fr))',gap:10,alignItems:'end'}}>
              <label style={{display:'grid',gap:5,fontSize:13,fontWeight:650,color:ink}}>Verified scorecard
                <select required style={base} value={scorecardId}
                  onChange={e=>{setScorecardId(e.target.value);commandKey.current=null;}}>
                  <option value="">Choose your recorded scorecard</option>
                  {scored.map(row=><option key={row.scorecard_id} value={row.scorecard_id}>
                    {row.scorecard_id} {row.plan_id?'· Approved plan v'+row.plan_version:''}
                  </option>)}
                </select>
              </label>
              <label style={{display:'grid',gap:5,fontSize:13,fontWeight:650,color:ink}}>Recommendation
                <select style={base} value={recommendation}
                  onChange={e=>{setRecommendation(e.target.value);commandKey.current=null;}}>
                  {Object.entries(choices).map(([value,label])=><option value={value} key={value}>{label}</option>)}
                </select>
              </label>
              <label style={{display:'grid',gap:5,fontSize:13,fontWeight:650,color:ink}}>Reason basis
                <select style={base} value={reviewReason}
                  onChange={e=>{setReviewReason(e.target.value);commandKey.current=null;}}>
                  <option value="ROLE_COMPETENCIES_ASSESSED">Role competencies assessed</option>
                  <option value="TECHNICAL_EVIDENCE_REVIEWED">Technical evidence reviewed</option>
                  <option value="FURTHER_ASSESSMENT_NEEDED">Further assessment needed</option>
                  <option value="ROLE_REQUIREMENTS_NOT_MET">Role requirements not met</option>
                </select>
              </label>
              <button type="submit" style={{...action,background:'#173c70',color:'#fff',
                justifySelf:'start',minHeight:44}} disabled={busy||!scorecardId}>
                {busy?'Recording…':'Record my recommendation'}
              </button>
            </form>}
          </section>}

        {selected?.status==='COMPLETED'&&!selection&&!isChecker&&!isFounderApprover&&
          <p role={selectionAuthorityStatus==='DENIED'||selectionAuthorityStatus==='UNAVAILABLE'?'alert':'status'}
            style={{fontSize:12,color:selectionAuthorityStatus==='DENIED'||selectionAuthorityStatus==='UNAVAILABLE'
              ?tones.denied.color:tones.pending.color}}>
            {candidate?.stage==='INTERVIEW'
              ? 'HR Manager action required: advance this completed interview to reference checks. The authorized selection decision is a separate step.'
              : selectionAuthorityStatus==='UNAVAILABLE'||selectionAuthorityStatus==='DENIED'
                ? 'Selection approver source could not be verified. Do not retry candidate advancement; refresh the source or resolve the current authority-source failure.'
                : selectionAuthorityStatus==='NOT_ELIGIBLE'
                  ? "For WILSY's first hire, switch to the verified canonical Founder/Owner capacity. An HR Director office-holder is not required for this one-time Founder decision."
                  : approverNames.length
                    ? `Required approver: ${approverNames.join(', ')} — active tenant HR Director capacity. Switch to one of these separately assigned capacities. EOS will still verify selection permission and maker-checker authority when the decision is recorded.`
                    : 'No eligible active tenant HR Director is currently verified for this interview. The tenant must establish an active HR Director office-holder who satisfies the maker-checker rule before selection can be approved.'}
          </p>}
        {selection?.decision==='APPROVE'&&!selectionEvidenceBound&&
          <p role="alert" style={{fontSize:12,color:tones.denied.color}}>
            This approval does not match the current immutable panel evidence or candidate revision. Candidate advancement is blocked; a current independent approval is required.
          </p>}
        {selection?.decision==='APPROVE'&&selectionEvidenceBound&&
          <p style={{fontSize:12,color:ink}}>Selection is approved and current. HR Manager must advance the candidate to Selected using the candidate-stage action before creating the offer.</p>}
      </>}
      <button type="button" style={action} disabled={busy}
        onClick={()=>{commandKey.current=null;void load(selectedId);}}>Refresh source evidence</button>
    </>}
  </section>;
}

/* ARTIFACT: client/src/components/hr/HrInterviewDecisionWorkspace.jsx
 * VERSION: v1.20.0-FOUNDER-DECISION-TRUTHFUL-HANDOFF
 * AUTHORITY BOUNDARY: Evidence is readback only; EOS owns reviewer/checker IAM and every candidate-stage transition.
 * TENANT POSTURE: Every command and read is exact authenticated scope.
 * FAIL-CLOSED POSTURE: No invented panel, consent, selected stage or offer.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
