/**
 * TITLE: WILSY HR19 completed interview evidence revision correlation tests
 * VERSION: v1.0.0-COMPLETED-REVISION-EVIDENCE
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Prove immutable pre-completion scorecards remain visible after the terminal interview revision increments.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/interviewScorecardEvidence.test.js
 * COLLABORATION / OWNERSHIP: interviewScorecardEvidence.js and completed interview scorecard/panel workspaces.
 * CERTIFICATION / UPDATE DATE: 2026-12-24
 * CHANGELOG: v1.0.0-COMPLETED-REVISION-EVIDENCE covers pre-completion revision preservation, exact recommendation-to-scorecard correlation and cross-scope denial.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic exact tenant/candidate/interview/reviewer fixtures only; no production evidence or PII.
 * TENANT BOUNDARY: Synthetic exact tenant, candidate, interview and reviewer.
 * AUTHORITY BOUNDARY: Pure read-only correlation tests; no EOS writes or lifecycle changes.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {describe,it,expect} from 'vitest';
import {interviewEvidenceRevisions,isInterviewEvidenceRevision,findInterviewScorecard,findInterviewRecommendation} from '../../components/hr/interviewScorecardEvidence.js';
const tenantId='TENANT-A',candidateId='CND-A',reviewerPrincipalId='reviewer-A';
const interviewId='IVS-'+'A'.repeat(32),scorecardId='IRS-'+'B'.repeat(32),fingerprint='a'.repeat(128);
const completed={tenant_id:tenantId,candidate_id:candidateId,interview_id:interviewId,candidate_revision:3,revision:7,status:'COMPLETED'};
const previous={tenant_id:tenantId,candidate_id:candidateId,interview_id:interviewId,candidate_revision:3,interview_revision:6,reviewer_principal_id:reviewerPrincipalId,scorecard_id:scorecardId,fingerprint};
const current={...previous,interview_revision:7,scorecard_id:'IRS-'+'C'.repeat(32)};
const recommendation={tenant_id:tenantId,candidate_id:candidateId,interview_id:interviewId,interview_revision:6,reviewer_principal_id:reviewerPrincipalId,scorecard_id:scorecardId,scorecard_fingerprint:fingerprint,fingerprint:'c'.repeat(128)};
describe('completed interview evidence revision correlation',()=>{
  it('accepts only the immediate pre-completion revision and the explicit late-evidence revision',()=>{
    expect(interviewEvidenceRevisions(completed)).toEqual([6,7]);
    expect(isInterviewEvidenceRevision(completed,6)).toBe(true);
    expect(isInterviewEvidenceRevision(completed,7)).toBe(true);
    expect(isInterviewEvidenceRevision(completed,5)).toBe(false);
  });
  it('prefers the original pre-completion scorecard when both revisions exist',()=>{
    expect(findInterviewScorecard([current,previous],{tenantId,candidateId,interview:completed,reviewerPrincipalId})).toEqual(previous);
  });
  it('uses a recommendation-linked exact scorecard rather than a different revision record',()=>{
    expect(findInterviewScorecard([current,previous],{tenantId,candidateId,interview:completed,reviewerPrincipalId,scorecardId:recommendation.scorecard_id,scorecardFingerprint:recommendation.scorecard_fingerprint})).toEqual(previous);
  });
  it('resolves the original recommendation at the pre-completion revision',()=>{
    expect(findInterviewRecommendation([recommendation],{tenantId,candidateId,interview:completed,reviewerPrincipalId})).toEqual(recommendation);
  });
  it('does not correlate evidence from another interview, tenant or older revision',()=>{
    expect(findInterviewScorecard([{...previous,interview_revision:5}],{tenantId,candidateId,interview:completed,reviewerPrincipalId})).toBeNull();
    expect(findInterviewScorecard([{...previous,tenant_id:'TENANT-B'}],{tenantId,candidateId,interview:completed,reviewerPrincipalId})).toBeNull();
  });
});

/* ARTIFACT: client/src/__tests__/components/interviewScorecardEvidence.test.js
 * VERSION: v1.0.0-COMPLETED-REVISION-EVIDENCE
 * AUTHORITY BOUNDARY: Pure correlation tests; no EOS writes.
 * TENANT POSTURE: Synthetic exact tenant/candidate/interview/reviewer.
 * FAIL-CLOSED POSTURE: Cross-scope and unrelated revision evidence is rejected.
 * FINANCIAL EXECUTION AUTHORITY: None.
 */
// END OF WILSY OS SOVEREIGN ARTIFACT
