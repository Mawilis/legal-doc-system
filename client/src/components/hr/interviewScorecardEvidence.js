/**
 * TITLE: WILSY HR19 immutable interview evidence revision correlation
 * VERSION: v1.0.0-COMPLETED-REVISION-EVIDENCE
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Correlate already sealed scorecards and recommendations to the exact immutable interview revisions accepted by EOS completion.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/interviewScorecardEvidence.js
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, HrInterviewPanelRecommendations and HrInterviewSavedScorecard.
 * CERTIFICATION / UPDATE DATE: 2026-12-24
 * CHANGELOG: v1.0.0-COMPLETED-REVISION-EVIDENCE correlates a completed interview's immediately preceding IN_PROGRESS evidence revision and explicit current completed revision without modifying evidence.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Exact-tenant, candidate, interview, reviewer, scorecard ID and fingerprint correlation only.
 * TENANT BOUNDARY: Exact tenant, candidate, interview and assigned reviewer.
 * AUTHORITY BOUNDARY: Read-only client correlation; EOS owns authentication, authorization, evidence and hiring decisions.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution.
 */
const SCORECARD_ID=/^IRS-[A-F0-9]{32}$/;
const HASH=/^[a-f0-9]{128}$/;
export const interviewEvidenceRevisions=interview=>{
  const revision=interview?.revision;
  if(!Number.isSafeInteger(revision)||revision<1)return [];
  return interview.status==='COMPLETED'&&revision>1?[revision-1,revision]:[revision];
};
export const isInterviewEvidenceRevision=(interview,revision)=>
  interviewEvidenceRevisions(interview).includes(revision);
export const findInterviewRecommendation=(rows,{tenantId,candidateId,interview,reviewerPrincipalId}={})=>{
  if(!Array.isArray(rows)||!tenantId||!candidateId||!interview?.interview_id||!reviewerPrincipalId)return null;
  for(const revision of interviewEvidenceRevisions(interview)){
    const matches=rows.filter(row=>row?.tenant_id===tenantId&&row?.candidate_id===candidateId
      &&row?.interview_id===interview.interview_id&&row?.interview_revision===revision
      &&row?.reviewer_principal_id===reviewerPrincipalId
      &&SCORECARD_ID.test(row?.scorecard_id||'')&&HASH.test(row?.scorecard_fingerprint||'')
      &&HASH.test(row?.fingerprint||''));
    if(matches.length===1)return matches[0];
    if(matches.length>1)return null;
  }
  return null;
};
export const findInterviewScorecard=(rows,{
  tenantId,candidateId,interview,reviewerPrincipalId,scorecardId,scorecardFingerprint,
}={})=>{
  if(!Array.isArray(rows)||!tenantId||!candidateId||!interview?.interview_id||!reviewerPrincipalId)return null;
  const candidates=rows.filter(row=>row?.tenant_id===tenantId&&row?.candidate_id===candidateId
    &&row?.interview_id===interview.interview_id&&row?.candidate_revision===interview.candidate_revision
    &&row?.reviewer_principal_id===reviewerPrincipalId
    &&isInterviewEvidenceRevision(interview,row?.interview_revision)
    &&SCORECARD_ID.test(row?.scorecard_id||'')&&HASH.test(row?.fingerprint||''));
  if(scorecardId){
    const exact=candidates.filter(row=>row.scorecard_id===scorecardId
      &&(!scorecardFingerprint||row.fingerprint===scorecardFingerprint));
    return exact.length===1?exact[0]:null;
  }
  for(const revision of interviewEvidenceRevisions(interview)){
    const matches=candidates.filter(row=>row.interview_revision===revision);
    if(matches.length===1)return matches[0];
    if(matches.length>1)return null;
  }
  return null;
};

/* ARTIFACT: client/src/components/hr/interviewScorecardEvidence.js
 * VERSION: v1.0.0-COMPLETED-REVISION-EVIDENCE
 * AUTHORITY BOUNDARY: Read-only correlation; no source writes.
 * TENANT POSTURE: Exact tenant, candidate, interview and assigned reviewer.
 * FAIL-CLOSED POSTURE: Ambiguous or unrelated evidence is not correlated.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
