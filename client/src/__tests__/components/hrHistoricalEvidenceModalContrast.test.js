/* eslint-disable */
/**
 * TITLE: WILSY OS historical recruitment evidence modal contrast certificate
 * VERSION: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST
 * AUTHORITY: Wilsy OS Core Governance; static source contract only.
 * EPITOME: Protect the rendered historical evidence task against inherited
 *   WebKit text paint, low contrast, oversized controls and missing date
 *   confirmation before authenticated browser certification.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrHistoricalEvidenceModalContrast.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, HrDashboard.module.css and the
 *   rendered historical evidence browser certificate.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST adds source-level guards
 *   for explicit semantic text fill, sentence case, compact controls and date
 *   confirmation without changing EOS authority.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No network, credentials or persisted records.
 * TENANT BOUNDARY: No tenant data is read or invented.
 * AUTHORITY BOUNDARY: UI source assertions do not grant evidence authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const source = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.jsx'), 'utf8');
const css = readFileSync(resolve(process.cwd(), 'src/components/hr/HrDashboard.module.css'), 'utf8');

/** @description Calculates relative luminance for a six-digit CSS hex colour. */
function luminance(hex) {
  const channels = hex.match(/[a-f\d]{2}/gi).map(value => parseInt(value, 16) / 255).map(value =>
    value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4,
  );
  return channels.reduce((sum, value, index) => sum + value * [0.2126, 0.7152, 0.0722][index], 0);
}

describe('historical evidence modal semantic contrast', () => {
  it('pins foreground and WebKit text fill to dark amber on pale amber', () => {
    expect(css).toContain('.wilsyHistoricalEvidence .historicalEvidenceHeading');
    expect(css).toContain('color: #854d0e !important;');
    expect(css).toContain('-webkit-text-fill-color: #854d0e !important;');
    const foreground = luminance('#854d0e');
    const background = luminance('#fff7ed');
    const ratio = (Math.max(foreground, background) + 0.05) / (Math.min(foreground, background) + 0.05);
    expect(ratio).toBeGreaterThanOrEqual(4.5);
  });

  it('keeps the historical task compact, sentence-case and viewport-safe', () => {
    expect(source).toContain('data-testid={hiringCommand.kind === \'historicalEvidence\' ? \'historical-evidence-modal\'');
    expect(source).toContain('Historical evidence supplementation');
    expect(source).toContain('historical_assessment_date_confirmed: false');
    expect(source).toContain('HR_HISTORICAL_ASSESSMENT_DATE_CONFIRMATION_REQUIRED');
    expect(source).toContain("candidateEvidenceState.status==='VERIFIED'?'View evidence':'Preview PDF'");
    expect(css).toContain('max-height: min(88dvh, 760px) !important;');
    expect(css).toContain('min-height: 42px !important;');
    expect(css).toContain('font-weight: 400 !important;');
    expect(css).toContain('position: sticky !important;');
  });

  it('explains unavailable correction and supersession actions', () => {
    expect(source).toContain('Correction and supersession are unavailable until the authorized evidence source is restored');
    expect(source).toContain("disabled={historicalEvidenceReadState==='UNAVAILABLE'}");
  });
});

/* ARTIFACT: hrHistoricalEvidenceModalContrast.test.js
 * VERSION: v1.0.0-HISTORICAL-EVIDENCE-MODAL-CONTRAST
 * AUTHORITY BOUNDARY: Static UI contract; EOS remains authoritative.
 * TENANT POSTURE: No tenant scope or record mutation.
 * FAIL-CLOSED POSTURE: Missing semantic styling or confirmation fails tests.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
