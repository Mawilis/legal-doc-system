/* eslint-disable */
/**
 * TITLE: WILSY OS legacy floating My Work removal certificate
 * VERSION: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK
 * AUTHORITY: Wilsy OS Core Governance; static source contract only.
 * EPITOME: Prevent the retired fixed My Work shortcut from returning while
 *   preserving the authorized account, search, Headquarters and /my-work paths.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/sovereignFloatingMyWorkRemoval.test.js
 * COLLABORATION / OWNERSHIP: SovereignDashboardController.jsx, App.jsx and
 *   rendered browser workspace certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK certifies source removal of
 *   the global floating entry without altering My Work routing or AI Dock.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No network, credentials or persisted records.
 * TENANT BOUNDARY: No tenant identity or permission is created by this test.
 * AUTHORITY BOUNDARY: Static presentation assertion; EOS remains authoritative.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const controller = readFileSync(resolve(process.cwd(), 'src/components/sovereign/SovereignDashboardController.jsx'), 'utf8');
const app = readFileSync(resolve(process.cwd(), 'src/App.jsx'), 'utf8');

describe('global My Work navigation retirement', () => {
  it('removes the legacy floating entry at source level', () => {
    expect(controller).not.toContain('my-work-global-entry');
    expect(controller).not.toContain('Open My Work');
    expect(controller).not.toContain('right: 22, bottom: 22, zIndex: 2400');
    expect(controller).not.toContain("navigate('/my-work')");
  });

  it('preserves authorized non-floating navigation surfaces', () => {
    expect(app).toContain("navigate('/my-work')");
    expect(app).toContain('My Work');
    expect(controller).toContain('WilsyGlobalCommandSearch');
    expect(controller).toContain('WilsyHeadquartersWorkspace');
  });
});

/* ARTIFACT: sovereignFloatingMyWorkRemoval.test.js
 * VERSION: v1.0.0-REMOVE-LEGACY-FLOATING-MY-WORK
 * AUTHORITY BOUNDARY: Static source contract; EOS remains authoritative.
 * TENANT POSTURE: No tenant scope or record mutation.
 * FAIL-CLOSED POSTURE: Legacy floating markup fails the test if reintroduced.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
