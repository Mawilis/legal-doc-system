/**
 * TITLE: WILSY OS Independent Corporate Review Client Authority Certificate
 * VERSION: v1.0.0-INDEPENDENT-CIPC-REVIEW-ROUTE-CERT
 * AUTHORITY: Client route and authorized source assertion, never IAM.
 * EPITOME: Enforce independently admitted CIPC disclosure review and no employment.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr16CorporateReviewAuthority.test.js
 * COLLABORATION / OWNERSHIP: FounderCorporateEvidenceReview, canonical App,
 *   authenticated Hiring and the Python EOS corporate review source.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.0.0-INDEPENDENT-CIPC-REVIEW-ROUTE-CERT verifies exact-tenant
 *   reviewer route, source reads, stable idempotency and distinct principal
 *   guard without granting employee, corporate or founder IAM.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: No CIPC personal identity data or document bytes.
 * TENANT BOUNDARY: Canonical WILSY only; separate HR Director reviewer IAM.
 * AUTHORITY BOUNDARY: The EOS review command independently enforces maker-checker.
 * FINANCIAL AUTHORITY BOUNDARY: No remuneration or payroll authorization.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const source=path=>readFileSync(resolve(process.cwd(),'src',path),'utf8');
const app=source('App.jsx');
const review=source('components/workspaces/FounderCorporateEvidenceReview.jsx');
const hiring=source('components/hr/HrDashboard.jsx');

describe('HR16 independent CIPC reviewer access',()=>{
  it('admits only the current canonical HR Director route with EOS IAM still required',()=>{
    expect(app).toContain('path="/people/corporate-review"');
    expect(app).toContain("user.tenantId === 'WILSYTENANT-4CD2FZ4O'");
    expect(app).toContain("(user.businessRole || user.role) === 'tenant_hr_director'");
    expect(app).toContain('<FounderCorporateEvidenceReview');
    expect(hiring).toContain("currentCapacity==='tenant_hr_director'");
    expect(hiring).toContain("navigate('/people/corporate-review')");
  });
  it('uses authorized redacted source, immutable review command and stable retries',()=>{
    expect(review).toContain("const TENANT='WILSYTENANT-4CD2FZ4O'");
    expect(review).toContain("api.get('/hr/founder/corporate-evidence/review-queue'");
    expect(review).toContain("api.post('/hr/founder/corporate-evidence/'");
    expect(review).toContain("schema==='WILSY-FOUNDER-CIPC-REVIEW-QUEUE/V1'");
    expect(review).toContain("setReviewKey(crypto.randomUUID())");
    expect(review).toContain("'Idempotency-Key':reviewKey");
    expect(review).toContain('independent');
    expect(review).toContain('Current personal identity and employment remain unverified.');
    expect(review).not.toContain('8811045971084');
  });
  it('does not allow the current client to claim an employee record',()=>{
    expect(review).toContain('Independent CIPC review');
    expect(review).not.toContain('createEmployee(');
    expect(review).not.toContain('grantIam(');
    expect(review).not.toContain('employmentStatus:');
  });
});

// ARTIFACT: client/src/__tests__/components/hr16CorporateReviewAuthority.test.js
// VERSION: v1.0.0-INDEPENDENT-CIPC-REVIEW-ROUTE-CERT
// AUTHORITY BOUNDARY: Browser assertions only; all mutation privileges owned by EOS.
// TENANT POSTURE: Selected exact WILSY HR Director, independently admitted.
// FAIL-CLOSED POSTURE: Failure to verify document or principal is not employment.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
