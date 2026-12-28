/**
 * TITLE: WILSY OS Headquarters EOS Source Wiring Contract
 * VERSION: v1.8.0-LOCKED-STATE-STRIP-CERT
 * AUTHORITY: Exact-head repository integration test, not authenticated browser proof.
 * EPITOME: Keep actionable Sales, POS and Intelligence modules inside
 *          the existing Headquarters route without granting source IAM.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/HeadquartersSourceWiring.test.js
 * COLLABORATION / OWNERSHIP: Headquarters navigation, Sales CRM, POS and Intelligence.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.8.0-LOCKED-STATE-STRIP-CERT certifies explicit Engineering route preservation, unambiguous Operations grouping and the locked CRM/HR overdue plus Projects active state-strip source contract.
 * HISTORICAL CHANGELOG: v1.4.0-P0-STALE-EOS-READBACK-FREEZE denies actionable calendar and queue preview from retained stale EOS snapshot during loading, denial or unavailability.
 * HISTORICAL CHANGELOG: v1.3.1-P0-ALL-ADMITTED-WORK-METRICS requires all admitted EOS source counts and verified overdue count, not a hardcoded subset.
 * HISTORICAL CHANGELOG: v1.3.0-P0-MODULE-NESTED-CHROME-REGRESSION certifies that embedded Operations/Intelligence omit duplicate dashboard chrome while direct module navigation preserves it.
 * HISTORICAL CHANGELOG: v1.2.1-P0-CRM-FULL-WIDTH-LAYOUT-CERT requires the CRM source-filtered My Work view to receive the same full application canvas as the ordinary My Work route.
 * HISTORICAL CHANGELOG: v1.2.0-P0-CRM-OWNED-MY-WORK-ENTRY verifies CRM uses existing source-filtered My Work rather than the legacy CRM tenant fallback.
 * HISTORICAL CHANGELOG: v1.1.0-P0-WORKFORCE-EXECUTION-READBACK asserts independent current work reports and overdue actionable handoff without claiming financial analytics.
 * HISTORICAL CHANGELOG: v1.0.0-P0-HEADQUARTERS-EXECUTION-ROUTES establishes deep-link, source-owner and no-fabricated-metrics regression.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Static source test; no browser session, identities or secrets.
 * TENANT BOUNDARY: EOS owns authentication; test only checks component connection.
 * AUTHORITY BOUNDARY: Testing source import/route does not certify tenant IAM.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

const headquartersPath = resolve(process.cwd(), 'src/components/workspaces/WilsyHeadquartersWorkspace.jsx');
const headquarters = readFileSync(headquartersPath, 'utf8');

describe('Headquarters owns navigation but never source commands', () => {
  it.each([
    ['sales', 'SalesExecutionWorkspace', '../sales/SalesDashboard.jsx'],
    ['pos', 'POSExecutionWorkspace', '../pos/POSWorkspace.jsx'],
    ['intelligence', 'IntelligenceExecutionWorkspace', '../intelligence/IntelligenceDashboard.jsx'],
  ])('%s has a live source component and refresh-safe HQ route', (section, component, importPath) => {
    expect(headquarters).toContain(importPath);
    expect(headquarters).toContain(`'${section}'`);
    expect(headquarters).toMatch(new RegExp(`section === '${section}'`));
    expect(headquarters).toContain(`{ id: '${section}'`);
    expect(headquarters).toContain("onClick={() => id === 'engineering' ? navigateSection('engineering') : navigateSection(sectionId)}");
    expect(headquarters).toContain(component);
  });

  it('CRM activities use source-filtered My Work, never the legacy CRM command center', () => {
    const sourcePath = resolve(process.cwd(), 'src/components/workspaces/MyWorkWorkspace.jsx');
    const source = readFileSync(sourcePath, 'utf8');
    expect(headquarters).toContain("'intelligence', 'crm'");
    expect(headquarters).toContain("section === 'crm'");
    expect(headquarters).toContain('initialSource="CRM"');
    expect(headquarters).toContain("(showMyWork || section === 'crm') ? 'hq-subworkspace hq-my-work-owned'");
    expect(headquarters).toContain("{ id: 'crm', label: 'CRM activities'");
    expect(headquarters).toContain("onClick={() => id === 'engineering' ? navigateSection('engineering') : navigateSection(sectionId)}");
    expect(source).toContain("initialSource === 'CRM' ? 'CRM' : 'ALL'");
    expect(headquarters).not.toMatch(/<CRMDashboard\\b/);
  });

  it('embeds module work controls without nesting their standalone chrome', () => {
    const modulePath = resolve(process.cwd(), 'src/components/os/TenantModuleWorkspace.jsx');
    const intelligencePath = resolve(process.cwd(), 'src/components/intelligence/IntelligenceDashboard.jsx');
    const module = readFileSync(modulePath, 'utf8');
    const intelligence = readFileSync(intelligencePath, 'utf8');
    expect(headquarters).toContain('<TenantModuleWorkspace moduleId="OPERATIONS" embedded />');
    expect(headquarters).toContain('IntelligenceExecutionWorkspace key={workScope');
    expect(headquarters).toContain('embedded/>');
    expect(module).toContain('if (embedded) return workspace;');
    expect(module).toContain('<WilsyOSDashboardChrome');
    expect(module).toContain('{workspace}');
    expect(intelligence).toContain('embedded={embedded === true}');
  });

  it('retains exact requested section only from the registered allowlist', () => {
    expect(headquarters).toContain('linkedSections.has(sectionFromUrl)');
    expect(headquarters).toContain('linkedSections.has(requested)');
    expect(headquarters).toContain('linkedSections.has(nextSection)');
    expect(headquarters).toContain('updateWorkspaceUrl(nextSection');
  });

  it('keeps Headquarters overview source-bound and does not restore retired overview surfaces', () => {
    expect(headquarters).toContain('data-hq-layout="five-zone"');
    expect(headquarters).toContain('HeadquartersRightRail snapshot={currentVerifiedWork}');
    expect(headquarters).toContain('snapshot={currentVerifiedWork}');
    expect(headquarters).toContain("MyWorkSnapshot key={workScope || 'UNAUTHENTICATED'}");
    expect(headquarters).not.toMatch(/<CRMDashboard\b/);
    expect(headquarters).not.toContain('Company at a glance');
    expect(headquarters).not.toContain('Organisation overview');
    expect(headquarters).not.toContain('Workforce execution');
    expect(headquarters).not.toContain('Company performance');
  });

  it('uses one verified My Work projection for hero, queue and workspace-state counts', () => {
    expect(headquarters).toContain('const currentVerifiedWork = !myWorkLoading && !myWorkError ? currentSnapshot : null;');
    expect(headquarters).toContain('currentVerifiedWork.summary.overdue_count');
    expect(headquarters).toContain('currentVerifiedWork.summary.active_count');
    expect(headquarters).toContain('fiveZoneWorkspaceStateRows(currentVerifiedWork)');
    expect(headquarters).toContain('summary.source_overdue_counts?.[source]');
    expect(headquarters).toContain('summary.source_counts?.PROJECTS');
    expect(headquarters).toContain('count > 0');
    expect(headquarters).toContain('snapshot={currentVerifiedWork}');
    expect(headquarters).not.toContain('Company at a glance');
    expect(headquarters).not.toContain('Company performance');
  });

  it('withholds actionable rail and queue projections until the current authenticated read verifies', () => {
    expect(headquarters).toContain('const currentVerifiedWork = !myWorkLoading && !myWorkError ? currentSnapshot : null;');
    expect(headquarters).toContain('HeadquartersRightRail snapshot={currentVerifiedWork}');
    expect(headquarters).toContain('if (!snapshot) return null;');
    expect(headquarters).toContain('snapshot={currentVerifiedWork}');
    expect(headquarters).toContain('currentVerifiedWork?.items.find((row) => row.source_key === sourceKey)');
  });

  it('preserves independent Owner People and Founder headcount work', () => {
    expect(headquarters).toContain('OwnerPeopleGovernanceWorkspace');
    expect(headquarters).toContain('FounderHeadcountApprovals');
    expect(headquarters).toContain('readUnifiedMyWork(');
    expect(headquarters).toContain('currentUnifiedMyWorkScope(auth, workTenantId)');
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/HeadquartersSourceWiring.test.js
 * VERSION: v1.8.0-LOCKED-STATE-STRIP-CERT
 * AUTHORITY BOUNDARY: Contract-only; no authentication or production readback claims.
 * TENANT POSTURE: Context-owned, no global or MASTER fallback.
 * FAIL-CLOSED POSTURE: Missing source route or invalid fake performance claim fails.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
