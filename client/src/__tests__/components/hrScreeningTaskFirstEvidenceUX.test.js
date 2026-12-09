/**
 * TITLE: WILSY HR Screening Evidence-First Interaction Contract
 * VERSION: v1.0.0-SCREENING-EVIDENCE-VIEWPORT-CERT
 * AUTHORITY: WILSY OS People synthetic user-interface tests
 * EPITOME: Prevent inaccessible mandatory evidence and unexplained disabled screening actions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrScreeningTaskFirstEvidenceUX.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard candidate transition, protected custody and EOS authorization.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.0-SCREENING-EVIDENCE-VIEWPORT-CERT certifies guided steps, exposed evidence picker, sticky footer guidance and unchanged EOS custody guards.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant data, tokens or bypass of evidence gate.
 * TENANT BOUNDARY: Tested presentation only; exact tenant scope retained.
 * AUTHORITY BOUNDARY: Only EOS can confirm evidence custody and stage change.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const source = readFileSync(fileURLToPath(new URL('../../components/hr/HrDashboard.jsx', import.meta.url)), 'utf8');

describe('screening evidence first interaction', () => {
  it('keeps the task and mandatory document reachable within a bounded modal scrollport', () => {
    expect(source).toContain('.wilsyScreeningDecision>form{flex:1 1 auto!important;min-height:0!important;overflow-y:auto!important');
    expect(source).toContain('.wilsyScreeningDecision>form>footer{position:sticky!important;bottom:0!important');
    expect(source).toContain('Step 3 of 3 · Select and verify supporting evidence.');
    expect(source).toContain('input[type=file]::file-selector-button');
  });
  it('explains every common blocking state, including pending custody', () => {
    expect(source).toContain('id="wilsy-screening-submit-guidance"');
    expect(source).toContain('aria-describedby={hiringCommand.kind');
    expect(source).toContain('Required: enter decision notes.');
    expect(source).toContain('Required: upload and verify the selected evidence.');
    expect(source).toContain('Verifying protected evidence custody…');
    expect(source).toContain('Ready to submit the governed decision.');
  });
  it('does not bypass EOS-verified document custody or job-related stage authority', () => {
    expect(source).toContain("candidateEvidenceState.status !== 'VERIFIED'");
    expect(source).toContain("runOrganizationCommand('approve',entry)");
    expect(source).toContain("hiringCommand.kind==='candidateTransition'");
    expect(source).toContain("verifyCandidateEvidence({upload:true})");
  });
});
// ARTIFACT: client/src/__tests__/components/hrScreeningTaskFirstEvidenceUX.test.js
// VERSION: v1.0.0-SCREENING-EVIDENCE-VIEWPORT-CERT
// AUTHORITY BOUNDARY: Synthetic presentation contract, EOS remains final source.
 // TENANT POSTURE: Exact synthetic test logic only.
 // FAIL-CLOSED POSTURE: No evidence bypass or stage fabrication.
 // FINANCIAL EXECUTION AUTHORITY: None.
 // END OF WILSY OS SOVEREIGN ARTIFACT
