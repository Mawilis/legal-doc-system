/**
 * TITLE: WILSY HR Approved Organization Next Action Contract
 * VERSION: v1.0.0-M03-ACTION-FIRST-APPROVED-STRUCTURE
 * AUTHORITY: WILSY OS People authenticated client
 * EPITOME: Approved department and position focus must expose source-governed actionable progression.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrOrganizationApprovedNextAction.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard and EOS Organization/Headcount/Hiring governance.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.0-M03-ACTION-FIRST-APPROVED-STRUCTURE verifies action label, exact approved-record context and existing router ownership, without bypassing admission.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No real candidate data, token, worker identity or privilege changes.
 * TENANT BOUNDARY: UI follows verified structure and independent EOS-tenant reads.
 * AUTHORITY BOUNDARY: No new action or approval endpoint is introduced.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const component = readFileSync(fileURLToPath(new URL('../../components/hr/HrDashboard.jsx', import.meta.url)), 'utf8');

describe('approved organization focus is productive', () => {
  it('shows a task-first position action only for an EOS-approved department', () => {
    expect(component).toContain("item.status === 'APPROVED' && item.kind === 'DEPARTMENT'");
    expect(component).toContain('Create position in department');
    expect(component).toContain('aria-label={`Create a position in ${item.name}`}');
    expect(component).toContain("department_id:item.record_id");
    expect(component).toContain('setOrganizationFormOpen(true)');
  });
  it('connects an approved position to existing guarded headcount and hiring workflows', () => {
    expect(component).toContain("item.status === 'APPROVED' && item.kind === 'POSITION'");
    expect(component).toContain('Open headcount &amp; roles');
    expect(component).toContain("changeTab('jobOpenings')");
    expect(component).toContain("changeTab('candidates')");
    expect(component).toContain('candidate intake requires an approved requisition');
  });
  it('preserves EOS source decision and visible draft/submission paths', () => {
    expect(component).toContain("item.status === 'DRAFT'");
    expect(component).toContain("runOrganizationCommand('submit',item)");
    expect(component).toContain("item.status === 'SUBMITTED'");
    expect(component).toContain("runOrganizationCommand('approve',entry)");
    expect(component).toContain('Verified record · choose the next authorized action below.');
  });
});
// ARTIFACT: client/src/__tests__/components/hrOrganizationApprovedNextAction.test.js
// VERSION: v1.0.0-M03-ACTION-FIRST-APPROVED-STRUCTURE
// AUTHORITY BOUNDARY: Static presentation contract, EOS remains authoritative.
// TENANT POSTURE: No synthetic tenant admission or real identities.
// FAIL-CLOSED POSTURE: Unverified permission is never inferred.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
