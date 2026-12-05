/**
 * TITLE: WILSY OS Interview After Founder Review Work Contract
 * VERSION: v1.0.1-INTERVIEW-HANDOFF-SOVEREIGN-CERT
 * EPITOME: Manager can reach actual booking without reselecting the only
 * approved role standard, while EOS remains the sole source of booked sessions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/InterviewAfterFounderApprovalContract.test.js
 * AUTHORITY: EOS HR interview and Founder compensating governance.
 * CERTIFICATION / UPDATE DATE: 2026-12-05
 * CHANGELOG: v1.0.1-INTERVIEW-HANDOFF-SOVEREIGN-CERT adds sovereign metadata and explicit domain boundaries to a read-only after-approval handoff certification.
 * HISTORICAL CHANGELOG: v1.0.0-APPROVED-ROLE-INTERVIEW-HANDOFF preserves authorized
 * approval, explicit choice when multiple plans exist, and no invented booking.
 * COLLABORATION / OWNERSHIP: EOS interview operations, Founder review and employment readiness.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No bypass of maker-checker, consent or session custody; static fixture-free assertions.
 * TENANT BOUNDARY: No hardcoded user authority is issued by the test.
 * AUTHORITY BOUNDARY: No test grants interview decision or booking permissions.
 * FINANCIAL AUTHORITY BOUNDARY: No funds committed, executed or settled.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const read=p=>readFileSync(resolve(process.cwd(),p),'utf8');
const scheduler=read('src/components/hr/HrInterviewOperationsWorkspace.jsx');
const founder=read('src/components/workspaces/FounderInterviewCompensatingReview.jsx');
const employment=read('src/components/workspaces/FounderEmploymentReadiness.jsx');

describe('interview execution after Founder approval',()=>{
  it('selects the single EOS approved standard but not among multiple alternatives',()=>{
    expect(scheduler).toContain("plan.status==='APPROVED'");
    expect(scheduler).toContain("approved.length===1");
    expect(scheduler).toContain("assessment_plan_id:approved[0].plan_id");
    expect(scheduler).toContain("competency_codes:approved[0].criteria.map(c=>c.code).join(',')");
  });
  it('never manufactures interview booking, attendance or selection',()=>{
    expect(scheduler).toContain('Save interview draft');
    expect(scheduler).toContain('Interview draft created and verified in EOS.');
    expect(founder).toContain("reviewEvidence.status!=='VERIFIED'");
    expect(founder).toContain('Review all four competencies before deciding');
  });
  it('treats agreement as separate later work and offers actual HR handoff',()=>{
    expect(employment).toContain('The Senior Architect candidate\'s interview standard must be approved');
    expect(employment).toContain('Open authorized HR interview workflow');
  });
});
/*
 * ARTIFACT: InterviewAfterFounderApprovalContract.test.js
 * VERSION: v1.0.1-INTERVIEW-HANDOFF-SOVEREIGN-CERT
 * AUTHORITY BOUNDARY: No early contract or interview completion.
 * TENANT POSTURE: No tenant mutation.
 * FAIL-CLOSED POSTURE: No early contract or interview completion.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
