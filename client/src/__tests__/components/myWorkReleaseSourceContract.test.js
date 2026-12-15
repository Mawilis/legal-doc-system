/**
 * TITLE: WILSY OS My Work and release-source regression contract
 * VERSION: v1.0.0-SOURCE-BACKED-RELEASE-DESK
 * AUTHORITY: Wilsy OS Core Governance; static/rendered contract support.
 * EPITOME: Prevent inherited theme regressions and fabricated release metrics
 *          from returning to the authenticated work surfaces.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/myWorkReleaseSourceContract.test.js
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace.jsx, WilsyHeadquartersWorkspace.jsx,
 *                            EngineeringDashboard.jsx and browser certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-SOURCE-BACKED-RELEASE-DESK certifies explicit text-fill
 *            contrast, sentence-case queue labels and source-backed release wiring.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Static source assertions; no credentials or network.
 * TENANT BOUNDARY: No tenant identity or permission is created by this test.
 * AUTHORITY BOUNDARY: Presentation/source wiring only; EOS remains authoritative.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const read = (path) => readFileSync(resolve(process.cwd(), path), 'utf8');
const myWork = read('src/components/workspaces/MyWorkWorkspace.jsx');
const headquarters = read('src/components/workspaces/WilsyHeadquartersWorkspace.jsx');
const engineering = read('src/components/engineering/EngineeringDashboard.jsx');

describe('authenticated work surfaces remain source-backed and readable', () => {
  it('pins verification foreground and text-fill against inherited theme rules', () => {
    expect(myWork).toContain('data-my-work-verification="true"');
    expect(myWork).toContain("WebkitTextFillColor: '#182f51'");
    expect(myWork).toContain('engineeringView');
    expect(myWork).toContain('engineeringDepartment');
    expect(myWork).toContain('item.priority.toLowerCase()');
    expect(myWork).not.toContain('text-[9px] font-semibold uppercase tracking-wide text-rose-200');
  });

  it('mounts the existing Projects source for release preparation and avoids a generic My Work handoff', () => {
    expect(headquarters).toContain('data-engineering-release-desk="true"');
    expect(headquarters).toContain('TenantEngineeringWork key={\'release:\'+workScope}');
    expect(headquarters).toContain('Review release preparation tasks');
    expect(headquarters).toContain('Release evidence requires source readback');
    expect(headquarters).not.toContain('Review assigned decisions');
  });

  it('never presents legacy Engineering metric constants as evidence', () => {
    expect(engineering).toContain('const [metrics, setMetrics] = useState(null);');
    expect(engineering).toContain('Unavailable — source observation required');
    expect(engineering).not.toContain('pipelineSuccessRate: 94');
    expect(engineering).not.toContain('avgDeployTime: 12');
    expect(engineering).not.toContain('testCoverage: 87');
  });
});

/* ARTIFACT: myWorkReleaseSourceContract.test.js
 * VERSION: v1.0.0-SOURCE-BACKED-RELEASE-DESK
 * AUTHORITY BOUNDARY: Static source contract; EOS remains authoritative.
 * TENANT POSTURE: No tenant scope or record mutation.
 * FAIL-CLOSED POSTURE: Theme or fabricated-metric regressions fail the test.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
