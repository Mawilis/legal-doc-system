/**
 * TITLE: WILSY HR Screening Report Accessibility Anti-Regression Contract
 * VERSION: v1.0.0-SCREENING-HEADING-IDENTITY-AND-ACCESSIBILITY
 * AUTHORITY: WILSY OS frontend release checks
 * EPITOME: Prevent white-on-light report heading, uppercase help, and manual candidate-name regression.
 * ABSOLUTE CANONICAL PATH: client/src/__tests__/components/hrScreeningReportAccessibilityContract.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, protected-name EOS reader and shared design system.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.0-SCREENING-HEADING-IDENTITY-AND-ACCESSIBILITY pins the source contract until a reusable design-system token replaces inline modal styles.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Source-only checks; no candidate information or live requests.
 * TENANT BOUNDARY: Candidate display names remain authorized EOS projections.
 * AUTHORITY BOUNDARY: Source contract neither grants IAM nor advances screening.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

const source = readFileSync(new URL('../../components/hr/HrDashboard.jsx', import.meta.url), 'utf8');

describe('screening report UX and protected identity anti-regressions', () => {
  it('renders the unique report heading in legible navy despite legacy text-fill overrides', () => {
    expect(source.match(/Create screening report in WILSY/g)).toHaveLength(1);
    expect(source).toContain('strong.screeningReportTitle{color:#173451!important;-webkit-text-fill-color:#173451!important');
    expect(source).toMatch(/className="screeningReportTitle" style=\{\{[^}]*WebkitTextFillColor:'#173451'/);
  });

  it('does not inherit uppercase typography for identity guidance', () => {
    expect(source).toContain('[data-screening-identity-help]{font-size:12px!important;text-transform:none!important;letter-spacing:normal!important');
    expect(source).toMatch(/data-screening-identity-help style=\{\{[^}]*textTransform:'none'/);
    expect(source).toContain('Retry identity check');
  });

  it('requires the authorized EOS candidate identity source rather than typed names', () => {
    expect(source).toContain('hrService.getHiringScreeningIdentity(');
    expect(source).toContain("screeningIdentity.status==='VERIFIED'");
    expect(source).toContain("identity.reviewer_principal_id!==principalId");
    expect(source).not.toContain('screening_candidate_name');
    expect(source).toContain("documentStatus:'HUMAN DECISION PENDING'");
  });

  it('retains source-verified evidence and separate authorization', () => {
    expect(source).toContain('View assessment</button>');
    expect(source).toContain("candidateEvidenceState.status==='VERIFIED'");
    expect(source).toContain('verifyCandidateEvidence(');
  });
});

// ARTIFACT: client/src/__tests__/components/hrScreeningReportAccessibilityContract.test.js
// VERSION: v1.0.0-SCREENING-HEADING-IDENTITY-AND-ACCESSIBILITY
// AUTHORITY BOUNDARY: Static UX contract only; browser contrast acceptance is separate.
// TENANT POSTURE: No synthetic or real PII projected.
// FAIL-CLOSED POSTURE: Heading and identity regressions fail the build gate.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
