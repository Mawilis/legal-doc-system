/**
 * TITLE: WILSY OS Director Overview Capacity-Aware Decision Readback
 * VERSION: v1.0.0-DIRECTOR-OVERVIEW-AUTHORITY-CERT
 * AUTHORITY: WILSY OS source-bound People workflows
 * EPITOME: Enforces an actionable Director desk rather than confusing a
 * submitted plan with independent same-principal decision authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PeopleDirectorOverviewAuthorityContract.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard and the authenticated EOS submitted-plan queue.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.0-DIRECTOR-OVERVIEW-AUTHORITY-CERT verifies source eligibility
 * labels, principal conflict guidance, compact calendar setup and capacity-owned work.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Static source contract, no personal records.
 * TENANT BOUNDARY: Current authenticated tenant and authorized EOS queue only.
 * AUTHORITY BOUNDARY: Read-only eligibility is not an approval command.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const read=path=>readFileSync(resolve(process.cwd(),path),'utf8');
const dashboard=read('src/components/hr/HrDashboard.jsx');
const css=read('src/components/hr/HrDashboard.module.css');

describe('Director operating desk',()=>{
  it('separates eligible review from maker principal conflict',()=>{
    expect(dashboard).toContain('directorPlanQueue.items.filter(plan=>plan.can_request_decision)');
    expect(dashboard).toContain('directorPlanQueue.items.filter(plan=>!plan.can_request_decision)');
    expect(dashboard).toContain('can_request_decision');
    expect(dashboard).toContain('Switching between HR Manager and HR Director does not establish an independent reviewer.');
    expect(dashboard).toContain('Inspect blocked plan');
    expect(dashboard).toContain('Your independent decision required');
    expect(css).toContain('data-decision-eligible="false"');
  });
  it('does not mistake Manager scheduling preparation for a Director assigned action',()=>{
    expect(dashboard).toContain("item.stage==='INTERVIEW' ? currentCapacity==='tenant_hr_manager'");
  });
  it('moves optional calendar enrollment after the decision source and keeps it collapsed',()=>{
    expect(dashboard).toContain('directorCalendarExpanded,setDirectorCalendarExpanded');
    expect(dashboard).toContain('aria-expanded={directorCalendarExpanded}');
    expect(dashboard.indexOf("aria-label=\"Director interview decision source\"")).toBeLessThan(
      dashboard.indexOf('id="director-interview-calendar-settings"')
    );
    expect(css).toContain('.overviewDirectorCalendarToggle');
  });
});
/*
 * ARTIFACT: People Director Overview Authority Contract
 * VERSION: v1.0.0-DIRECTOR-OVERVIEW-AUTHORITY-CERT
 * AUTHORITY BOUNDARY: Static source regression only.
 * TENANT POSTURE: No tenant cross-read.
 * FAIL-CLOSED POSTURE: Submitted does not mean permitted approval.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
