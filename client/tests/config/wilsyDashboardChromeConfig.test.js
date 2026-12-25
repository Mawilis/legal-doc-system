/**
 * TITLE: WILSY OS Founder-Supplied Brand Asset Certificate
 * VERSION: v1.4.0-ACTUAL-PLATFORM-MARK-OWNERSHIP-CERT
 * AUTHORITY: Founder-selected original bitmap and canonical company identifier.
 * EPITOME: Pin the exact selected logo path and bytes so a letter or alternative
 * emblem cannot silently replace it in shared authenticated company surfaces.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/tests/config/wilsyDashboardChromeConfig.test.js
 * COLLABORATION / OWNERSHIP: App, CompanyOperatingDocumentViewer and chrome identity config.
 * CERTIFICATION / UPDATE DATE: 2026-11-13
 * CHANGELOG: v1.4.0-ACTUAL-PLATFORM-MARK-OWNERSHIP-CERT pins the approved source and presentation bytes, and certifies platform-mark rendering only at the actual Tenant Discovery and Login owners. The authenticated dashboard shell retains its separate server-authorized tenant-branding asset path. Retired master/SVG and App-root ownership assumptions are removed.
 * CHANGELOG: v1.2.0-OFFICIAL-SQUARE-ARTWORK-CERT pins the newly supplied source and
 * framed presentation derivative, preserves prior approved assets and verifies
 * embedded SVG compatibility bytes plus shared authentication/logo consumers.
 * CHANGELOG: v1.1.0-SUPPLIED-LOGO-IDENTITY-CERT retains exact tenant tests and
 * adds the shared logo constant plus original asset SHA3-512 regression.
 * COMPLIANCE: Presentation only; no personal data, logs or network.
 * SECURITY / PRIVACY POSTURE: Static asset bytes only; no authorization inference.
 * TENANT BOUNDARY: Only the exact canonical identifier matches company presentation.
 * AUTHORITY BOUNDARY: No role, entitlement, transaction or business mutation.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { isWilsyPlatformTenant, WILSY_PLATFORM_LOGO_SRC, WILSY_PLATFORM_LOGO_SOURCE_SRC } from '../../src/components/os/wilsyDashboardChromeConfig.js';

describe('WILSY platform tenant mark selection', () => {
  it('uses the canonical platform mark only for the exact WILSY tenant', () => {
    expect(isWilsyPlatformTenant('WILSYTENANT-4CD2FZ4O')).toBe(true);
    expect(isWilsyPlatformTenant('WILSYTENANT-OTHER')).toBe(false);
    expect(isWilsyPlatformTenant('wilsytenant-4cd2fz4o')).toBe(false);
    expect(isWilsyPlatformTenant(null)).toBe(false);
    expect(isWilsyPlatformTenant(undefined)).toBe(false);
  });
});


const asset = path => readFileSync(resolve(process.cwd(), path));
const digest = bytes => createHash('sha3-512').update(bytes).digest('hex');

describe('Founder-provided official WILSY OS artwork', () => {
  it('pins the exact approved source and square presentation artwork', () => {
    expect(WILSY_PLATFORM_LOGO_SOURCE_SRC).toBe('/brand/wilsy-os-official-source.png');
    expect(WILSY_PLATFORM_LOGO_SRC).toBe('/brand/wilsy-os-official.png');

    const source = asset('public' + WILSY_PLATFORM_LOGO_SOURCE_SRC);
    expect(digest(source)).toBe('f2128965e52523e8bb2764e418ccc624040ab31d90e0d9b03158874a0a0f7a556003454315e6cfc308eb085740137f99909facc39b8a1482624a04a2fa55dc73');

    const presentation = asset('public' + WILSY_PLATFORM_LOGO_SRC);
    expect(presentation.readUInt32BE(16)).toBe(512);
    expect(presentation.readUInt32BE(20)).toBe(512);
    expect(digest(presentation)).toBe('6b2b21d4b0d7ccacd94aa7944cacaab921a60cfec8115b3e1a2907139bcf173b07754dfaa355ce3969b142b8cefc5e2a907a4bba12216b33667744651ed3d348');
  });

  it('assigns the platform mark to the public auth surfaces and keeps dashboard tenant branding separately authorized', () => {
    const login = asset('src/components/auth/SovereignLogin.jsx').toString();
    const discovery = asset('src/components/sovereign/TenantDiscovery.jsx').toString();
    const dashboardChrome = asset('src/components/os/WilsyOSDashboardChrome.jsx').toString();
    const app = asset('src/App.jsx').toString();

    for (const source of [login, discovery]) {
      expect(source).toContain("import { WILSY_PLATFORM_LOGO_SRC } from '../os/wilsyDashboardChromeConfig.js';");
      expect(source).toContain('src={WILSY_PLATFORM_LOGO_SRC}');
      expect(source).not.toContain('wilsy.jpeg');
      expect(source).not.toContain('/brand/wilsy-os-master.png');
    }

    expect(app).toContain('SovereignDashboardController');
    expect(app).not.toContain('src={WILSY_PLATFORM_LOGO_SRC}');
    expect(dashboardChrome).toContain('useAuthenticatedTenantBrandingAsset');
    expect(dashboardChrome).toContain('identity.tenant.branding?.logo || null');
    expect(dashboardChrome).toContain('src={tenantLogoObjectUrl}');
    expect(dashboardChrome).not.toContain('WILSY_PLATFORM_LOGO_SRC');
  });
});

// ARTIFACT: wilsyDashboardChromeConfig.test.js
// VERSION: v1.4.0-ACTUAL-PLATFORM-MARK-OWNERSHIP-CERT
// AUTHORITY BOUNDARY: Static brand/identity certificate only.
// TENANT POSTURE: Exact company selector; no new tenant authority.
// FAIL-CLOSED POSTURE: Changed logo path or bytes fails regression.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
