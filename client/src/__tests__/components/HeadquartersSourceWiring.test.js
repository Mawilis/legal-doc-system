/**
 * TITLE: WILSY OS Headquarters EOS Source Wiring Contract
 * CHANGELOG: v1.5.0-CRM-QUICK-ACTION-DESTINATION-CONTRACT checks the CRM quick-action destination against the shared navigation handler instead of a retired hard-coded navigateSection('crm') call.
 * VERSION: v1.5.0-CRM-QUICK-ACTION-DESTINATION-CONTRACT
 * AUTHORITY: Exact-head repository integration test, not authenticated browser proof.
 * EPITOME: Keep actionable Sales, POS and Intelligence modules inside
 *          the existing Headquarters route without granting source IAM.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/HeadquartersSourceWiring.test.js
 * COLLABORATION / OWNERSHIP: Headquarters navigation, Sales CRM, POS and Intelligence.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.4.1-P0-VITEST-PATH-RESOLUTION reads exact repository source files from Vitest's client-root cwd without relying on bundler-rewritten import.meta.url.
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
    const quickActionEntry = {
      sales: "id: 'sales-follow-ups', label: 'Sales follow-ups', icon: BriefcaseBusiness, section: 'sales'",
      pos: "id: 'pos-operations', label: 'POS operations', icon: Wallet, section: 'pos'",
      intelligence: "id: 'intelligence', label: 'Intelligence', icon: Activity, section: 'intelligence'",
    }[section];
    expect(headquarters).toContain(quickActionEntry);
    expect(headquarters).toContain('onClick={() => navigateSection(destination)}');
    expect(headquarters).toContain(component);
  });

  it('CRM activities use source-filtered My Work, never the legacy CRM command center', () => {
    const sourcePath = resolve(process.cwd(), 'src/components/workspaces/MyWorkWorkspace.jsx');
    const source = readFileSync(sourcePath, 'utf8');
    expect(headquarters).toContain("'intelligence', 'crm'");
    expect(headquarters).toContain("section === 'crm'");
    expect(headquarters).toContain('initialSource="CRM"');
    expect(headquarters).toContain("(showMyWork || section === 'crm') ? 'hq-subworkspace hq-my-work-owned'");
    // CRM quick action is routed through the shared destination handler;
    // do not require a removed hard-coded navigation call.
    expect(headquarters).toContain("id: 'crm-activities', label: 'CRM activities', icon: CheckCircle2, section: 'crm'");
    expect(headquarters).toContain('onClick={() => navigateSection(destination)}');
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

  it('keeps independent source mount and rejects fictional access claims', () => {
    expect(headquarters).toContain('TenantModuleWorkspace moduleId="OPERATIONS"');
    expect(headquarters).toContain('IntelligenceExecutionWorkspace');
    expect(headquarters).toContain('SalesExecutionWorkspace');
    expect(headquarters).toContain('POSExecutionWorkspace');
    expect(headquarters).toContain('Source not integrated');
    expect(headquarters).toContain('original EOS module rechecks authorization');
    expect(headquarters).not.toMatch(/<CRMDashboard\b/);
  });

  it('shows only source-derived work counts rather than made-up financial KPIs', () => {
    expect(headquarters).toContain('(currentVerifiedWork?.sources_included || []).map((source) => {');
    expect(headquarters).toContain('currentVerifiedWork.summary.source_counts[source]');
    expect(headquarters).toContain('unifiedMyWorkSourceLabel(source)');
    expect(headquarters).toContain('Workload is not inferred from unavailable sources');
    expect(headquarters).toContain('CRM activity is not mislabelled as Sales revenue');
    expect(headquarters).toContain('Current verified work summary');
    expect(headquarters).toContain('currentSnapshot.summary.overdue_count');
    expect(headquarters).toContain('Company revenue and customer analytics remain unavailable');
    expect(headquarters).toContain('openMyWork()');
  });

  it('never offers stale HQ actions while authenticated EOS work is unverified', () => {
    expect(headquarters).toContain('const currentVerifiedWork = !myWorkLoading && !myWorkError ? currentSnapshot : null;');
    expect(headquarters).toContain('WilsyWorkDeadlineCalendar items={currentVerifiedWork.items}');
    expect(headquarters).toContain('snapshot={hqDisplayWork}');
    expect(headquarters).toContain('hqDisplayWork?.items.find((row) => row.source_key === sourceKey)');
    expect(headquarters).toContain('currentVerifiedWork ? datedWork.length');
    expect(headquarters).toContain('older deadlines are not actionable until refreshed');
    expect(headquarters).toContain('disabled={hqWorkStale}');
    expect(headquarters).toContain('disabled={Boolean(error)}');
    expect(headquarters).toContain("hqWorkStale ? 'Revalidation required'");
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
 * VERSION: v1.5.0-CRM-QUICK-ACTION-DESTINATION-CONTRACT
 * AUTHORITY BOUNDARY: Contract-only; no authentication or production readback claims.
 * TENANT POSTURE: Context-owned, no global or MASTER fallback.
 * FAIL-CLOSED POSTURE: Missing source route or invalid fake performance claim fails.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
