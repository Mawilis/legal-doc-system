/**
 * TITLE: WILSY OS Institutional PDF Composition Regression Tests
 * VERSION: v1.0.1-VALID-PNG-FIXTURE
 * AUTHORITY: Frontend document presentation tests
 * EPITOME: Assert a compact named screening record remains on one page and longer reports paginate without inventing source identity.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/services/wilsyBrandedPdfComposer.test.js
 * COLLABORATION / OWNERSHIP: Official brand PDF composer; Vite/Vitest.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.0.1-VALID-PNG-FIXTURE adds compact and expanded document layout checks.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Synthetic names only, no real candidate content.
 * TENANT BOUNDARY: Document fixture is scoped to disposable test company.
 * AUTHORITY BOUNDARY: No PDF output is proof of screening approval.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { composeWilsyBrandedPdf } from '../../services/artifacts/wilsyBrandedPdfComposer';

const tinyPng = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAFklEQVR4nGPkVbBgYGBgYmBgYGBgAAAEuwBphHZtRwAAAABJRU5ErkJggg==';

const context = {
  companyName: 'Synthetic HR Test Company',
  tenantId: 'browser-tenant-unit-test',
  area: 'People | Hiring',
  title: 'Candidate screening assessment',
  documentRef: 'HR SCREENING / Talent Acquisition Specialist',
  recordedAt: '2026-12-09T12:00:00.000Z',
  metadata: [
    { label: 'Candidate', value: 'Sample Applicant' },
    { label: 'Reviewer account', value: 'Sample Reviewer' },
    { label: 'Authorized capacity', value: 'HR_MANAGER' },
    { label: 'Approved role', value: 'Talent Acquisition Specialist' },
    { label: 'Materials assessed', value: 'Candidate CV and application' },
  ],
  sections: [
    { title: 'Approved role and assessment scope', text: 'Approved role requirements remain distinct from applicant assertions.' },
    { title: 'Evidence findings and provisional role fit', text: 'Reviewer evaluated the relevant CV and recorded job-related observations.' },
    { title: 'Gaps and outstanding verification', text: 'Qualifications require independent confirmation.' },
    { title: 'Recommendation and decision control', text: 'Human decision pending. No interview or employment admission is inferred.' },
  ],
  custodyText: 'EOS custody and authorization are required.',
};

describe('WILSY branded screening document composition', () => {
  let originalImage;
  let originalGetContext;
  let originalToDataUrl;
  beforeEach(() => {
    originalImage = globalThis.Image;
    originalGetContext = HTMLCanvasElement.prototype.getContext;
    originalToDataUrl = HTMLCanvasElement.prototype.toDataURL;
    globalThis.Image = class {
      constructor() {
        this.complete = true;
        this.naturalWidth = 900;
        this.naturalHeight = 260;
      }
      set src(value) { this._src = value; }
    };
    HTMLCanvasElement.prototype.getContext = () => ({ drawImage: vi.fn() });
    HTMLCanvasElement.prototype.toDataURL = () => tinyPng;
  });
  afterEach(() => {
    globalThis.Image = originalImage;
    HTMLCanvasElement.prototype.getContext = originalGetContext;
    HTMLCanvasElement.prototype.toDataURL = originalToDataUrl;
    vi.restoreAllMocks();
  });

  it('keeps a short, complete institutional screening record on one page', async () => {
    const pdf = await composeWilsyBrandedPdf(context);
    expect(pdf.getNumberOfPages()).toBe(1);
    expect(pdf.output('blob').size).toBeGreaterThan(1000);
  });

  it('paginates extended reviewer findings instead of overflowing A4', async () => {
    const long = {
      ...context,
      sections: [
        ...context.sections,
        { title: 'Extended supporting findings', text: ('A long, attributable review finding requiring complete lines and page guards. ').repeat(160) },
      ],
    };
    const pdf = await composeWilsyBrandedPdf(long);
    expect(pdf.getNumberOfPages()).toBeGreaterThan(1);
    expect(pdf.internal.pageSize.getHeight()).toBeGreaterThan(800);
  });

  it('rejects missing tenant or source context', async () => {
    await expect(composeWilsyBrandedPdf({ ...context, tenantId: '' }))
      .rejects.toThrow('WILSY_DOCUMENT_CONTEXT_REQUIRED_TENANTID');
  });
});

// ARTIFACT: client/src/__tests__/services/wilsyBrandedPdfComposer.test.js
// VERSION: v1.0.1-VALID-PNG-FIXTURE
// AUTHORITY BOUNDARY: PDF layout tests only.
// TENANT POSTURE: Synthetic fixture only.
// FAIL-CLOSED POSTURE: Absent scope cannot create a document.
// FINANCIAL EXECUTION AUTHORITY: None.
// END OF WILSY OS SOVEREIGN ARTIFACT
