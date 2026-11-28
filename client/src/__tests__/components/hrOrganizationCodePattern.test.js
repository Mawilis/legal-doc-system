/**
 * TITLE: WILSY OS HR03 Organization Code Input HTML Pattern Contract
 * VERSION: v1.0.3-HR03-STRICT-TRANSPORT-CONTRAST-CERT
 * AUTHORITY: WILSY OS People UX / source-owned identifier schema.
 * EPITOME: Catch Chromium HTML pattern v-mode regressions before browser acceptance.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrOrganizationCodePattern.test.js
 * COLLABORATION / OWNERSHIP: WILSY OS Workforce Organization client and CI.
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.0.3-HR03-STRICT-TRANSPORT-CONTRAST-CERT certifies strict transport and UI contrast alongside the HTML code pattern.
 * CHANGELOG: v1.0.0-M03-HR03-HTML-V-PATTERN-CERT compiles the actual input
 *            pattern under Unicode sets mode and checks identifiers against EOS.
 * CHANGELOG: v1.0.2 checks strict Organization transport and forensic header contract.
 * CHANGELOG: v1.0.1 resolves the source path from the client workspace under Vitest transforms.
 * COMPLIANCE: WCAG 2.2 user input feedback; AGENTS.md repository integrity.
 * SECURITY / PRIVACY POSTURE: Static component pattern; no personal data.
 * TENANT BOUNDARY: Does not read tenant or employee records.
 * AUTHORITY BOUNDARY: Browser validation complements, never replaces EOS validation.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,expect,it} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const source=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.jsx'),'utf8');
const transportSource=readFileSync(resolve(process.cwd(),'src/services/api.js'),'utf8');
const codeField=source.match(/<input id="wilsy-organization-record-code"[^>]*>/);
const pattern=codeField?.[0].match(/pattern="([^"]+)"/)?.[1];

describe('HR03 narrow Founder approval presentation',()=>{
  it('requires own-tenant selected Owner capacity and explicit acknowledgement',()=>{
    const activity=readFileSync(resolve(process.cwd(),'src/components/hr/BusinessActivityContextWorkspace.jsx'),'utf8');
    expect(source).toContain("currentCapacity === 'tenant_owner'");
    expect(source).toContain("tenantId === 'WILSYTENANT-4CD2FZ4O'");
    expect(source).toContain('founder_override_acknowledged: founderDecisionAcknowledged');
    expect(source).toContain('founderDecisionAcknowledged && organizationDecisionReason.trim().length >= 20');
    expect(activity).toContain('founder_override_acknowledged:true');
    expect(activity).toContain('founderAcknowledgements[p.proposal_id]');
  });
});

describe('HR03 submitted state communicates governing action',()=>{
  it('does not expose raw command audit strings as primary UX feedback',()=>{
    expect(source).toContain('Submitted for approval. EOS verified revision');
    expect(source).toContain('Submitted · Reviewer decision pending');
    expect(source).toContain('EOS record verified');
    expect(source).toContain("role=\"status\" aria-live=\"polite\"");
    expect(source).not.toContain("' · revision ' + saved.revision + ' verified after readback.'");
  });
});

describe('HR03 compact Organization work surface',()=>{
  it('keeps secondary governance behind a user-controlled disclosure',()=>{
    expect(source).toContain("aria-label=\"Additional Organization governance\"");
    expect(source).toContain("aria-expanded={organizationGovernanceOpen}");
    expect(source).toContain("organizationGovernanceOpen && <div");
    expect(source).toContain("Governance and supporting evidence");
  });
});

describe('HR03 business activity editor contrast',()=>{
  it('never inherits decorative gold for checkbox labels or justification',()=>{
    const css=readFileSync(resolve(process.cwd(),'src/components/hr/BusinessActivityContextWorkspace.module.css'),'utf8');
    for (const selector of [
      '.context .editor .choices label span',
      '.context .editor > label',
      '.context .editor .choices label:has(input:disabled) span',
    ]) expect(css).toContain(selector);
    expect(css).toContain('-webkit-text-fill-color: #142b49 !important');
    expect(css).toContain('color: #142b49 !important');
    expect(css).toContain('opacity: 1 !important');
  });
});

describe('HR03 source information contrast',()=>{
  it('uses explicit high-contrast source text rather than decorative gold',()=>{
    const root=resolve(process.cwd(),'src/components/hr');
    const context=readFileSync(resolve(root,'BusinessActivityContextWorkspace.jsx'),'utf8');
    const lifecycle=readFileSync(resolve(root,'OrganizationLifecycleWorkspace.jsx'),'utf8');
    const contextCss=readFileSync(resolve(root,'BusinessActivityContextWorkspace.module.css'),'utf8');
    const lifecycleCss=readFileSync(resolve(root,'OrganizationLifecycleWorkspace.module.css'),'utf8');
    expect(context).toContain('className={styles.entityNotice}');
    expect(lifecycle).toContain('className={styles.inspectorLabel}');
    expect(lifecycle).toContain('className={styles.auditExplanation}');
    expect(lifecycle).toContain('className={styles.asOfDateLabel}');
    for (const [css,cls] of [
      [contextCss,'entityNotice'],[lifecycleCss,'inspectorLabel'],
      [lifecycleCss,'auditExplanation'],[lifecycleCss,'asOfDateLabel'],
    ]) {
      expect(css).toContain('.'+cls);
    }
    for (const css of [contextCss,lifecycleCss]) {
      expect(css).toContain('color: #193854 !important');
      expect(css).toContain('-webkit-text-fill-color: #193854 !important');
    }
  });
});

describe('HR03 canonical command transport',()=>{
  it('preserves strict organization JSON bodies while keeping forensic headers',()=>{
    const start=transportSource.indexOf('const preservesCanonicalRequestBody = (');
    const end=transportSource.indexOf('const isMultipartBody',start);
    expect(start).toBeGreaterThan(-1);
    expect(end).toBeGreaterThan(start);
    const rules=transportSource.slice(start,end);
    expect(rules).toContain('(?:structure|assignments)');
    expect(rules).toContain("['POST', 'PATCH', 'PUT'].includes((config.method || '').toUpperCase())");
    expect(transportSource).toContain('!preservesCanonicalRequestBody');
    expect(transportSource).toContain("config.headers['x-forensic-timestamp'] = timestamp");
  });
});

describe('HR03 organization identifier HTML pattern',()=>{
  it('compiles as an HTML v-mode expression and accepts exact EOS identifiers',()=>{
    expect(typeof pattern).toBe('string');
    const expression=new RegExp('^(?:'+pattern+')$','v');
    expect(expression.test('DEP-SOFTWARE-ENGINEERING')).toBe(true);
    expect(expression.test('DEP_OPERATIONS:1.2')).toBe(true);
    expect(expression.test('POS-A')).toBe(true);
    expect(expression.test('DEP HAS SPACES')).toBe(false);
    expect(expression.test('DEP/INVALID')).toBe(false);
  });
});
/**
 * ARTIFACT: client/src/__tests__/components/hrOrganizationCodePattern.test.js
 * VERSION: v1.0.3-HR03-STRICT-TRANSPORT-CONTRAST-CERT
 * AUTHORITY BOUNDARY: Browser regex contract only; EOS remains authoritative.
 * TENANT POSTURE: No tenant or identity fixtures.
 * FAIL-CLOSED POSTURE: Invalid expressions or wrong input acceptance fail CI.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
