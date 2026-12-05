/**
 * TITLE: WILSY OS People Interview Overview Action Contract
 * VERSION: v1.0.2-INTERVIEW-CAPACITY-WORK-OWNERSHIP-CERT
 * AUTHORITY: WILSY OS source-readback UX regression
 * EPITOME: Verify the People Overview projects real interview-stage work and never
 * mistakes the candidate pipeline stage for a completed interview or approval.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PeopleInterviewOverviewActionContract.test.js
 * COLLABORATION / OWNERSHIP: People Overview, Hiring and independently governed interview assessment plans.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.2-INTERVIEW-CAPACITY-WORK-OWNERSHIP-CERT scopes interview preparation to HR Manager and preserves exact requisition-linked Director/Founder authority boundaries.
 * HISTORICAL CHANGELOG: v1.0.0-INTERVIEW-ACTION-OVERVIEW-CERT asserts source-gated
 * interview work visibility, exact requisition title provenance, direct operations
 * navigation and honest empty scope without bypassing the maker-checker policy.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Static client contract; no live candidate data.
 * TENANT BOUNDARY: Existing source verification and tenant-scoped candidate read.
 * AUTHORITY BOUNDARY: Navigation alone cannot approve an interview or select an applicant.
 * FINANCIAL AUTHORITY BOUNDARY: No finance execution or offer funding authority.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const dashboard = readFileSync(
  resolve(process.cwd(), 'src/components/hr/HrDashboard.jsx'), 'utf8',
);

describe('People action-first interview overview contract', () => {
  it('includes only authorized source-verified candidates in the action queue', () => {
    expect(dashboard).toContain('isVerifiedReadState(datasetReadStates.candidates)');
    expect(dashboard).toContain("item.stage==='INTERVIEW' ? currentCapacity==='tenant_hr_manager'");
    expect(dashboard).toContain("['REFERENCE_CHECK','SELECTED'].includes(item.stage)");
    expect(dashboard).toContain("key: 'candidate:' + item.candidate_id");
  });

  it('uses approved requisition data to identify interview work', () => {
    expect(dashboard).toContain('isVerifiedReadState(datasetReadStates.jobOpenings)');
    expect(dashboard).toContain('role.id === item.requisition_id');
    expect(dashboard).toContain("item.stage === 'INTERVIEW'");
    expect(dashboard).toContain("'Interview preparation · '");
  });

  it('opens the real interview operations route rather than invoking an approval', () => {
    expect(dashboard).toContain("destination: item.stage === 'INTERVIEW' ? 'interviews' : 'pipeline'");
    expect(dashboard).toContain("if (item.destination === 'interviews') navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(item.requisitionId))");
    expect(dashboard).toContain('Verify the approved role standard before scheduling');
    expect(dashboard).not.toContain("markInterviewApprovedFromOverview");
  });

  it('does not equate current-page zero with no outstanding interview decisions', () => {
    expect(dashboard).toContain('No listed actions in the current pages');
    expect(dashboard).toContain('all interview approval queues');
    expect(dashboard).toContain('Interview standards, scheduled sessions and independent approval queues have separate EOS sources');
  });
});
/*
 * ARTIFACT: WILSY OS People Interview Overview Action Contract
 * VERSION: v1.0.2-INTERVIEW-CAPACITY-WORK-OWNERSHIP-CERT
 * AUTHORITY BOUNDARY: Test only, no approval or employment admission.
 * TENANT POSTURE: No cross-tenant actor or candidate fixtures.
 * FAIL-CLOSED POSTURE: Interview stage is not approval, attendance or selection.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
