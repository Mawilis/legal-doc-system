/**
 * TITLE: WILSY OS Tenant Page Header Theme Runtime Tests
 * VERSION: v1.0.0-TENANT-SURFACE-TOKEN-PROJECTION
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Proves tenant theme packets update the shared page-header surface tokens without changing business or authorization state.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PageHeaderThemeRuntime.test.jsx
 * COLLABORATION / OWNERSHIP: Account theme runtime and shared PageHeader surface contract.
 * CERTIFICATION / UPDATE DATE: 2026-12-27
 * CHANGELOG: v1.0.0-TENANT-SURFACE-TOKEN-PROJECTION verifies tenant inverse/light surface variables reach document and body theme scopes.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Synthetic theme packets only; no tenant records or credentials.
 * TENANT BOUNDARY: One synthetic theme packet per test; no persisted theme state.
 * AUTHORITY BOUNDARY: Test-only; no business or permission authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { afterEach, describe, expect, it } from 'vitest';
import { applyWilsyThemeRuntime } from '../../components/account/wilsyAccountThemeTokens.js';

afterEach(() => {
  document.head.innerHTML = '';
  document.body.innerHTML = '';
  document.documentElement.removeAttribute('data-wilsy-theme-runtime');
  document.documentElement.removeAttribute('data-wilsy-theme-resolved-mode');
  document.documentElement.style.cssText = '';
});

describe('tenant page-header surface token projection', () => {
  it('projects explicit tenant surface colors to both root and body theme scopes', () => {
    const cssVars = {
      '--surface-inverse': '#132E4D',
      '--on-inverse': '#FFFFFF',
      '--on-inverse-muted': '#C4D1E2',
      '--surface-default': '#FFFFFF',
      '--on-surface': '#102A43',
      '--on-surface-muted': '#526787',
      '--accent-gold': '#C9A86A',
      '--wilsy-accent': '#C9A86A',
      '--wilsy-accent-2': '#38BDF8',
      '--wilsy-bg': '#F8FAFC',
      '--wilsy-surface': '#FFFFFF',
    };

    applyWilsyThemeRuntime({
      theme: { id: 'synthetic-page-header-theme' },
      effectiveMode: 'day',
      resolvedMode: 'day',
      tokens: { cssVars },
    });

    for (const [name, value] of Object.entries(cssVars).filter(([key]) => key.startsWith('--surface-') || key.startsWith('--on-') || key === '--accent-gold')) {
      expect(document.documentElement.style.getPropertyValue(name)).toBe(value);
      expect(document.body.style.getPropertyValue(name)).toBe(value);
    }
  });
});

/*
 * ARTIFACT: PageHeaderThemeRuntime.test.jsx
 * VERSION: v1.0.0-TENANT-SURFACE-TOKEN-PROJECTION
 * AUTHORITY BOUNDARY: Test-only; no application or EOS authority.
 * TENANT POSTURE: Synthetic theme fixture only.
 * FAIL-CLOSED POSTURE: Missing tenant surface token projection fails the test.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
