/**
 * TITLE: WILSY OS People Viewport and Shared Footer Continuity
 * VERSION: v1.0.0-PEOPLE-VIEWPORT-CONTINUITY-CERT
 * AUTHORITY: WILSY OS source layout regression
 * EPITOME: Protect continuous accessible light People work canvas from header
 * through short content to the global shared footer without adding filler UI.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PeopleViewportContinuity.test.js
 * COLLABORATION / OWNERSHIP: AuthenticatedGlobalChrome, HrDashboard, WilsySystemFooter.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.0-PEOPLE-VIEWPORT-CONTINUITY-CERT checks capacity-scoped
 * scroll canvas and unchanged footer semantics.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Static layout contract, no personal data.
 * TENANT BOUNDARY: Existing authenticated HR capacity scope only.
 * AUTHORITY BOUNDARY: No new EOS role, session or business action.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const app=readFileSync(resolve(process.cwd(),'src/App.jsx'),'utf8');
const peopleCss=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.module.css'),'utf8');

describe('People workspace viewport continuity',()=>{
  it('retains the light HR scroll viewport for short People pages',()=>{
    expect(app).toContain("isHrCapacity ? ' bg-[#f5f7fb]' : ''");
    expect(app).toContain('min-h-0 flex-1 overflow-y-auto overscroll-contain');
    expect(peopleCss).toContain('.peopleSurface .peopleMain');
    expect(peopleCss).toContain('background: #f5f7fb !important');
  });
  it('preserves the one shared footer and separate Owner capacity canvas',()=>{
    expect(app).toContain('<WilsySystemFooter');
    expect(app).toContain("surface={isHrCapacity ? 'People · Hire to Exit'");
    expect(app).toContain("location.pathname === '/headquarters/organization-approvals'");
  });
});
/*
 * ARTIFACT: WILSY OS People Viewport and Shared Footer Continuity
 * VERSION: v1.0.0-PEOPLE-VIEWPORT-CONTINUITY-CERT
 * AUTHORITY BOUNDARY: Static client regression, no server authority.
 * TENANT POSTURE: HR capacity presentation only.
 * FAIL-CLOSED POSTURE: No inferred source or business verification.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
