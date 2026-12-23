/**
 * TITLE: WILSY OS Interview Contextual Copy Regression Contract
 * VERSION: v1.2.0-REQUIRED-REASON-SEMANTIC-MARKER
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Stop repetitive audit instructions from re-entering the primary interview workflow.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrInterviewContextualCopy.test.js
 * COLLABORATION / OWNERSHIP: HrInterviewOperationsWorkspace, Hiring acceptance and frontend CI.
 * CERTIFICATION / UPDATE DATE: 2026-12-08
 * CHANGELOG: v1.2.0-REQUIRED-REASON-SEMANTIC-MARKER verifies the required asterisk as a separately accessible, explicitly red marker rather than stale concatenated label text.
 * HISTORICAL CHANGELOG: v1.1.1-CURRENT-INTERVIEW-COPY aligns stage guidance and compact-control counts with the current scheduling/next-action interface.
 * HISTORICAL CHANGELOG: v1.1.0-COMPACT-INTERVIEW-CONTROLS guards matching 38px/13px choices and accessible visually hidden guidance to prevent oversized regression.
 * CHANGELOG: v1.0.1-INTERVIEW-COPY-GUARD-PATH asserts contextual stage guidance, compact reason field and collapsed independent evidence guidance without changing EOS authority.
 * CHANGELOG: v1.0.1-INTERVIEW-COPY-GUARD-PATH uses the Vitest project working directory instead of a Vite virtual import URL for source-text checks.
 * COMPLIANCE: AGENTS.md §16E; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Test only; no production data or principal access.
 * TENANT BOUNDARY: No cross-tenant state or data is read by this source-text test.
 * AUTHORITY BOUNDARY: Copy cannot weaken server-side audited reasons, IAM or interview lifecycle gates.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source = readFileSync(
  resolve(process.cwd(), 'src/components/hr/HrInterviewOperationsWorkspace.jsx'),
  'utf8',
);

describe('Interview primary-workflow copy guard', () => {
  it('gives concise stage-aware guidance', () => {
    expect(source).toContain('data-testid="interview-contextual-next-action"');
    expect(source).toContain('Confirm only arrangements independently agreed with the participants. Portal invitation delivery remains a separate requirement.');
    expect(source).toContain('Start only when the interview actually begins.');
    expect(source).toContain('Record assessment evidence and complete the interview when it actually ends.');
  });

  it('keeps the governed reason required but omits repetitive policy instruction', () => {
    expect(source).toContain("Reason for this interview action'");
    expect(source).toContain('data-testid="interview-action-required-marker"');
    expect(source).toContain("style={{color:'#b42318'");
    expect(source).toMatch(/<input ref=\{nextActionRef\} required maxLength=\{120\}/);
    expect(source).not.toContain('Explain why you are making this change.');
    expect(source).not.toContain('Next: record internal confirmation only after');
    expect(source).not.toContain('It is not a meeting link.');
    expect(source).not.toContain('Example: Interview time and participants');
  });

  it('requires equal-height compact interview type and format controls', () => {
    expect(source).toContain('height:38px !important');
    expect(source).toContain('font-size:13px !important');
    expect(source.match(/className="wilsyInterviewCompactChoice"/g)).toHaveLength(3);
    expect(source).toContain('aria-label="Interview type"');
    expect(source).toContain('aria-label="Format"');
    expect(source).toContain('className="wilsyInterviewChoiceHelp"');
    expect(source).toContain('aria-describedby="wilsy-interview-type-guidance"');
    expect(source).not.toContain('minHeight: 48, padding: \'10px 12px\'');
  });

  it('defers background evidence guidance rather than occupying the first screen', () => {
    expect(source).toContain('Interview evidence guidance</summary>');
    expect(source).toContain('Scheduling does not verify invitation delivery.');
    expect(source).toContain('Interview scoring, selection, offer approval and employment require separate governed decisions.');
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrInterviewContextualCopy.test.js
 * VERSION: v1.2.0-REQUIRED-REASON-SEMANTIC-MARKER
 * AUTHORITY BOUNDARY: Production EOS reason and action gates are unchanged.
 * TENANT POSTURE: No tenant material is accessed.
 * FAIL-CLOSED POSTURE: Test fails if verbose hardcoded guidance is restored.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
