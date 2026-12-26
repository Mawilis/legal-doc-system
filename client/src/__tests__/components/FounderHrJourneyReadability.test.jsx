"""
TITLE: HR Hire-to-Exit Journey Readability Test
VERSION: v1.0.1-HR-JOURNEY-READABILITY-CERT
AUTHORITY: Engineering test evidence only; no HR or employee authority.
EPITOME: Assert all nine HR practice evidence stages remain visibly labelled and preserve existing practice-state safeguards.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderHrJourneyReadability.test.jsx
COLLABORATION / OWNERSHIP: HR Engineering practice workspace and client test suite.
CERTIFICATION / UPDATE DATE: 2026-12-26
CHANGELOG: v1.0.1-HR-JOURNEY-READABILITY-CERT adds the complete sovereign test metadata required by repository integrity; assertions and runtime behaviour are unchanged.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Source-text assertions only; no credentials, applicant records or live service access.
TENANT BOUNDARY: Test-only; no tenant identity or membership is created.
AUTHORITY BOUNDARY: No IAM, candidate, employee, admission or business command authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
FAIL-CLOSED DECLARATION: Missing stage labels or weakened practice-state safeguards fail the test.
"""
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source = readFileSync(
  resolve(process.cwd(), 'src/components/engineering/FounderHrEngineeringTests.jsx'),
  'utf8',
);

describe('HR practice hire-to-exit journey readability', () => {
  it('keeps all nine evidence stages visibly labelled', () => {
    for (const stage of [
      'Organise department & position',
      'Request & approve headcount',
      'Recruit & screen applicants',
      'Interview & decide',
      'Offer & candidate acceptance',
      'Contract execution & admission',
      'Assign work & employee self-service',
      'Leave, performance & changes',
      'Exit, revoke access & close evidence',
    ]) {
      expect(source).toContain(stage);
    }
    expect(source).toContain('WebkitTextFillColor');
    expect(source).toContain('EXPLICIT-HIRE-TO-EXIT-JOURNEY-LABELS');
    expect(source).toContain('Existing practice state is not reset or replaced');
    expect(source).toContain("'FAILED','SOURCE_CHANGED','SOURCE_UNVERIFIED'");
  });
});

/* ARTIFACT: FounderHrJourneyReadability.test.jsx
 * VERSION: v1.0.1-HR-JOURNEY-READABILITY-CERT
 * AUTHORITY BOUNDARY: Regression evidence only; no HR authority.
 * TENANT POSTURE: Static source contract; no tenant access.
 * FAIL-CLOSED POSTURE: Missing journey labels or state safeguards fail certification.
 * FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively owns execution.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
