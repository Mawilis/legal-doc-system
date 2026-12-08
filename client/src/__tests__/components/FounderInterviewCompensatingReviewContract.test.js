/**
 * TITLE: WILSY OS Founder Interview Decision Browser Contract
 * VERSION: v1.3.2-DECISION-READINESS-EXPLANATION-CERT
 * AUTHORITY: Python EOS canonical Founder-only exceptional decision readback.
 * EPITOME: Source verified Owner interview review cannot silently create approvals.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderInterviewCompensatingReviewContract.test.js
 * COLLABORATION / OWNERSHIP: Owner People governance and interview assessment plan registry.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.3.2-DECISION-READINESS-EXPLANATION-CERT requires live governance-reason shortfall and disabled-action feedback, retaining strict EOS preflight.
 * HISTORICAL CHANGELOG: v1.3.1-APPROVED-ONLY-WORK-HANDOFF-CERT guards Founder interview handoff so only a source-readback APPROVED outcome opens scheduling; REJECTED is never promoted to booking.
 * HISTORICAL CHANGELOG: v1.3.0-FOUNDER-VERIFIED-RUBRIC-REVIEW-CERT requires four exact source-bound interview questions and scoring anchors visible before exceptional Founder approval.
 * HISTORICAL CHANGELOG: v1.2.0-GLOBAL-LIGHT-FORM-CONTRAST-CERT guards the global light workspace label override and forbids pale gold Founder review forms, preserving independently authorized EOS decision logic.
 * HISTORICAL CHANGELOG: v1.1.0-FOUNDER-EXECUTIVE-ROUTE-CERT protects exact capacity,
 * submitted source, consent, reason, idempotency and readback without fallback.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Static contract; no personal data.
 * TENANT BOUNDARY: Canonical Founder company only.
 * AUTHORITY BOUNDARY: A client consent is not a permission grant.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const read=p=>readFileSync(resolve(process.cwd(),p),'utf8');
const desk=read('src/components/workspaces/FounderInterviewCompensatingReview.jsx');
const owner=read('src/components/workspaces/OwnerPeopleGovernanceWorkspace.jsx');
const theme=read('src/styles/tokens/wilsy-theme-authority.css');

describe('Founder exceptional interview authority handoff',()=>{
  it('is mounted only in exact Owner People governance',()=>{
    expect(owner).toContain("operatingCapacity==='tenant_owner'");
    expect(owner).toContain('<FounderInterviewCompensatingReview');
    expect(desk).toContain("operatingCapacity==='tenant_owner'");
    expect(desk).toContain("tenantId===TENANT");
  });
  it('keeps all light Founder form labels legible even under night-mode chrome',()=>{
    expect(owner).toContain('data-wilsy-surface="light"');
    expect(desk).toContain('data-wilsy-surface="light"');
    expect(theme).toContain('[data-wilsy-surface="light"] :is(label, legend');
    expect(theme).toContain('-webkit-text-fill-color: #193854 !important;');
    expect(theme).toContain('text-transform: none !important;');
    expect(desk).toContain('.wilsyFounderInterviewDecisionDesk :is(label,legend)');
    expect(desk).toContain('accent-color:#173c70 !important;');
    expect(desk).not.toContain('#fffaf2');
    expect(desk).not.toContain('#854d0e');
    expect(desk).not.toContain('#d8b77a');
  });
  it('requires source evidence before a write and validates exact post-write custody',()=>{
    expect(desk).toContain("endpoint+'/founder-decision'");
    expect(desk).toContain('const before=await api.get(founderRead');
    expect(desk).toContain('const verification=await api.get(founderRead');
    expect(desk).toContain("api.get('/hr/hiring/founder-interview-plans/pending-decisions'");
    expect(desk).toContain("current?.status!=='SUBMITTED'");
    expect(desk).toContain('current?.created_by_principal_id!==principalId');
    expect(desk).toContain('founder_override_acknowledged:true');
    expect(desk).toContain('source?.decision_basis!==BASIS');
    expect(desk).toContain('result?.revision!==selected.revision+1');
    expect(desk).toContain('Idempotency-Key');
  });
  it('explains exactly why the exceptional decision remains disabled',()=>{
    expect(desk).toContain('const reasonShortfall=Math.max(0,20-reasonLength)');
    expect(desk).toContain('const decisionReady=');
    expect(desk).toContain('reasonValid&&!pending.current');
    expect(desk).toContain('aria-describedby="wilsy-founder-interview-reason-help"');
    expect(desk).toContain('Add '+"'"+'+reasonShortfall+'+"'"+' more characters');
    expect(desk).toContain('Decision disabled: enter a specific governance reason');
    expect(desk).toContain('Decision disabled: acknowledge the exceptional Founder review.');
    expect(desk).toContain('disabled={!decisionReady}');
  });
  it('cannot use Founder exception for independently reviewable plans',()=>{
    expect(desk).toContain('!row.can_request_decision');
    expect(desk).toContain('!plan.can_request_decision?');
    expect(desk).toContain('reason.trim().length<20');
    expect(desk).toContain("reviewEvidence.status!=='VERIFIED'");
    expect(desk).toContain('Review all four competencies before deciding');
    expect(desk).toContain("receipt?.outcome==='APPROVED'");
    expect(desk).toContain('outcome:source.status');
    expect(desk).toContain('Continue to HR interview scheduling');
    expect(desk).toContain("criteria.length!==4");
    expect(desk).toContain('source?.created_by_principal_id!==principalId');
    expect(desk).toContain('current?.rubric_fingerprint!==reviewEvidence.plan?.rubric_fingerprint');
    expect(desk).toContain('EOS denied Founder interview-decision IAM');
  });
});
/*
 * ARTIFACT: Founder Interview Decision Browser Contract
 * VERSION: v1.3.2-DECISION-READINESS-EXPLANATION-CERT
 * AUTHORITY BOUNDARY: Browser presentation is not EOS decision power.
 * TENANT POSTURE: Canonical Wilsy company only.
 * FAIL-CLOSED POSTURE: Unverified source never yields success.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
