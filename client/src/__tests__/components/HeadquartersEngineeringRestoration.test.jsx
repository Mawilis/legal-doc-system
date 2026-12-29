/**
 * TITLE: Headquarters Engineering Restoration Contract Test
 * VERSION: v1.0.1-HQ-ENGINEERING-RESTORATION-CERT
 * AUTHORITY: Engineering source-contract evidence only; EOS remains authoritative.
 * EPITOME: Protect Owner workforce aggregation and the restored Engineering navigation, including POS practice nested under Practice environments.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/HeadquartersEngineeringRestoration.test.jsx
 * COLLABORATION / OWNERSHIP: Headquarters workspace, Engineering practice components and client regression suite.
 * CERTIFICATION / UPDATE DATE: 2026-12-26
 * CHANGELOG: v1.0.1-HQ-ENGINEERING-RESTORATION-CERT replaces obsolete assertions for the removed top-level POS Engineering tab with the intended Practice environments placement and completes required sovereign metadata.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Static source assertions only; no credentials, employee records or live service access.
 * TENANT BOUNDARY: No tenant is created, selected or accessed by this test.
 * AUTHORITY BOUNDARY: Regression assertions only; no IAM, admission or business-command authority.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution or settlement; Kennel EOS remains exclusive.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const headquarters = readFileSync(
  resolve(process.cwd(), 'src/components/workspaces/WilsyHeadquartersWorkspace.jsx'),
  'utf8',
);

const founderOrganization = readFileSync(
  resolve(process.cwd(), 'src/components/workspaces/FounderOrganizationApprovals.jsx'),
  'utf8',
);
const founderHeadcount = readFileSync(
  resolve(process.cwd(), 'src/components/workspaces/FounderHeadcountApprovals.jsx'),
  'utf8',
);

const engineeringViews = headquarters.slice(
  headquarters.indexOf('const engineeringViews = ['),
  headquarters.indexOf('const requestedEngineeringView'),
);

describe('Headquarters Engineering restoration', () => {
  it('uses the aggregate-only Owner read instead of the HR directory route', () => {
    expect(headquarters).toContain("'/hr/workforce/owner-overview'");
    expect(headquarters).toContain("'/hr/workforce/overview'");
    expect(headquarters).toContain('workforceOverviewMetricValue(currentWorkforceOverview');
    expect(headquarters).toContain('People governance');
    expect(headquarters).toContain('Active departments');
    expect(headquarters).not.toContain("onClick={() => navigateSection('people')}>View directory");
  });

  it('preserves People Governance when returning from embedded Founder headcount decisions', () => {
    expect(headquarters).toContain("<FounderHeadcountApprovals embedded onReturnToHeadquarters={() => navigate('/headquarters?section=hr-workspace')}/>");
    expect(founderHeadcount).toContain('embedded=false,onReturnToHeadquarters');
    expect(founderHeadcount).toContain("onReturnToHeadquarters();return;");
    expect(founderHeadcount).toContain('Back to People Governance');
  });

  it('preserves People Governance return destination from Organization decisions', () => {
    expect(founderOrganization).toContain("get('returnTo')==='people-governance'?'/headquarters?section=hr-workspace':'/headquarters'");
    expect(founderOrganization).toContain('Back to People Governance');
  });

  it('keeps synthetic POS practice inside Practice environments without a duplicate Engineering POS tab', () => {
    expect(engineeringViews).toContain("['practice','Practice environments']");
    expect(engineeringViews).not.toContain("['pos','POS operations']");
    expect(headquarters).not.toContain('id="engineering-area-pos"');
    expect(headquarters).not.toContain("import POSWorkspace from '../pos/POSWorkspace.jsx'");
    expect(headquarters).toContain('<FounderPOSPracticeEnvironment');
    expect(headquarters).toContain('<FounderHrEngineeringTests');
  });
});

/* ARTIFACT: HeadquartersEngineeringRestoration.test.jsx
 * VERSION: v1.0.1-HQ-ENGINEERING-RESTORATION-CERT
 * AUTHORITY BOUNDARY: Source contract only; no runtime authority.
 * TENANT POSTURE: No tenant access.
 * FAIL-CLOSED POSTURE: Obsolete top-level POS tab or missing practice mounts fail certification.
 * FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively owns execution.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
