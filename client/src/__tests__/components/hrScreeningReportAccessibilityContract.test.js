/**
 * TITLE: WILSY HR Screening Report Accessibility Anti-Regression Contract
 * VERSION: v1.1.1-VITEST-SOURCE-PATH-CORRECTION
 * AUTHORITY: WILSY OS frontend release checks
 * EPITOME: Prevent white-on-light report heading, uppercase help, and manual candidate-name regression.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrScreeningReportAccessibilityContract.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, protected-name EOS reader and shared design system.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.1.1-VITEST-SOURCE-PATH-CORRECTION adds compact header, semantic color and radio-choice size checks, as well as sentence-case reviewer guidance anti-regression.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Source-only checks; no candidate information or live requests.
 * TENANT BOUNDARY: Candidate display names remain authorized EOS projections.
 * AUTHORITY BOUNDARY: Source contract neither grants IAM nor advances screening.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

// Vitest transforms import.meta.url for source tests; use the declared client cwd.
const source = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.jsx'), 'utf8');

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

  it('enforces a compact screening header and source role/stage summary', () => {
    // The final override must win against earlier legacy modal typography.
    expect(source).toContain('.wilsyScreeningDecision>header h2{font-size:18px!important');
    expect(source).toContain('.wilsyScreeningDecision>header>div>span{font-size:11px!important');
    expect(source).toContain('.wilsyScreeningDecision .screeningContext{padding:6px 10px!important');
    expect(source).toContain('.wilsyScreeningDecision .screeningContext span{font-size:12px!important');
    expect(source).toContain("background:#e4ecf7!important");
  });

  it('keeps the three colored outcomes compact without changing source decisions', () => {
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label{display:flex!important;flex-direction:row!important');
    expect(source).toContain('min-height:54px!important;padding:8px 10px!important');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=DECLINED]{background:#fff0f1');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=WITHDRAWN]{background:#fff6e5');
    expect(source).toContain('.wilsyScreeningDecision .screeningChoices label[data-choice=INTERVIEW]');
    expect(source).toContain('min-height:44px!important');
    expect(source).toContain("checked={hiringForm.target_stage===stage}");
  });

  it('renders reviewer custody guidance in ordinary sentence case', () => {
    expect(source).toContain('className="screeningCustodyGuidance"');
    expect(source).toContain('Reviewer-authored record only. EOS verifies document custody, authorization and the stage decision separately.');
    expect(source).toContain('.wilsyScreeningDecision .screeningCustodyGuidance{display:block!important;font-size:12px!important;line-height:1.4!important');
    expect(source).toContain('letter-spacing:normal!important;text-transform:none!important');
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
// VERSION: v1.1.1-VITEST-SOURCE-PATH-CORRECTION
// AUTHORITY BOUNDARY: Static UX contract only; browser contrast acceptance is separate.
// TENANT POSTURE: No synthetic or real PII projected.
// FAIL-CLOSED POSTURE: Heading and identity regressions fail the build gate.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
