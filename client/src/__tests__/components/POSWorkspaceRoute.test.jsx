/**
 * TITLE: WILSY OS POS Protected Application Route Certificate
 * VERSION: v1.0.4-POS-ROUTE-GUARD-ALIGNMENT
 * AUTHORITY: WILSY OS frontend route composition governance.
 * EPITOME: Prove POSWorkspace is reachable only inside the authenticated protected application shell.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/POSWorkspaceRoute.test.jsx
 * COLLABORATION / OWNERSHIP: App router, POS workspace and EOS authorization boundary.
 * CERTIFICATION / UPDATE DATE: 2026-12-19
 * CHANGELOG: v1.0.4-POS-ROUTE-GUARD-ALIGNMENT aligns the route test with the explicit protected /pos route assertion.
 * CHANGELOG: v1.0.3-POS-OPERATOR-FINANCIAL-BOUNDARY aligns the protected-route financial authority assertion with POS operator-facing retail operations language.
 * CHANGELOG: v1.0.2-POS-FINANCIAL-BOUNDARY-ASSERTION aligns the refund authority contract with the current cashier wording: refund intent only; authorization, payout and settlement are unavailable to the cashier. v1.0.1-POS-PROTECTED-ROUTE-CERT verifies the protected /pos route and server-owned location/sale API use.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Source contract assertions only; no session, credential or tenant fixture.
 * TENANT BOUNDARY: Authenticated app shell only; EOS resolves tenant and location authority.
 * AUTHORITY BOUNDARY: Client route adds no IAM grant, role, tenant or permission.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution and settlement.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const read = (path) => readFileSync(resolve(process.cwd(), 'src', path), 'utf8');
const app = read('App.jsx');
const workspace = read('components/pos/POSWorkspace.jsx');

describe('POS protected application route', () => {
  it('mounts POSWorkspace only for an authenticated non-system-services session', () => {
    expect(app).toContain("import POSWorkspace from './components/pos/POSWorkspace.jsx';");
    expect(app).toContain("'/people/workforce/organization'");
    expect(app).toContain('<Route path="/pos" element={');
    expect(app).toContain('<Route path="/pos" element={');
    expect(app).toContain('isAuthenticated && user && !systemServicesSession');
    expect(app).toContain('<ErrorBoundary><POSWorkspace /></ErrorBoundary>');
    expect(app).toContain(': <Navigate to="/" replace />');
  });

  it('keeps tenant, principal and location authority server-owned', () => {
    expect(workspace).toContain("api.get('/pos/locations')");
    expect(workspace).toContain('const base = `/pos/locations/');
    expect(workspace).toContain('Idempotency-Key');
    expect(workspace).not.toContain('tenant_id:');
    expect(workspace).not.toContain('principal_id:');
    expect(workspace).toContain('Each operation revalidates this authority.');
  });

  it('keeps financial execution and settlement with Kennel EOS', () => {
    expect(workspace).toContain('FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.');
    expect(workspace).toContain('POS does not assert financial execution or settlement');
    expect(workspace).toContain('Refund authorization, payout and settlement are not available to the POS operator.');
  });
});

/*
 * ARTIFACT: POSWorkspaceRoute.test.jsx
 * VERSION: v1.0.4-POS-ROUTE-GUARD-ALIGNMENT
 * AUTHORITY BOUNDARY: Presentation route only; EOS retains authentication and command authorization.
 * TENANT POSTURE: No client-selected tenant or principal authority.
 * FAIL-CLOSED POSTURE: Unauthenticated and system-services sessions cannot mount POS.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
