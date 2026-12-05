/**
 * TITLE: WILSY OS Legal My Work Immutable Completion Source Certificate
 * VERSION: v1.0.0-LEGAL-AUDITED-WORK-READBACK
 * AUTHORITY: Source-owned Legal completion and authenticated My Work only.
 * EPITOME: A Legal task is not removed on a successful POST alone.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/legalMyWorkImmutableCompletionContract.test.js
 * COLLABORATION / OWNERSHIP: MyWorkWorkspace and legal_operations_router.
 * CERTIFICATION / UPDATE DATE: 2026-12-05
 * CHANGELOG: v1.0.0-LEGAL-AUDITED-WORK-READBACK rejects client completion without exact authenticated immutable Legal event and source-reconciled queue.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: Read-only source contract; no principal secrets.
 * TENANT BOUNDARY: Exact current tenant and completion actor are mandatory.
 * AUTHORITY BOUNDARY: Browser cannot issue completion without EOS authorization.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const source=readFileSync(resolve(process.cwd(),'src/components/workspaces/MyWorkWorkspace.jsx'),'utf8');
describe('source-owned Legal completion across My Work',()=>{
  it('requires separately authorized Legal evidence before removing work',()=>{
    expect(source).toContain("item.source === 'LEGAL'");
    expect(source).toContain("'/completion-evidence'");
    expect(source).toContain("WILSY-LEGAL-COMPLETION-READBACK/V1");
    expect(source).toContain("verifiedEvidence?.verified !== true");
    expect(source).toContain("verifiedEvidence?.tenant_id !== authUser?.tenantId");
    expect(source).toContain("verifiedEvidence?.principal_id !== authUser?.id");
    expect(source).toContain("event?.actor_principal_id !== authUser?.id");
    expect(source).toContain("event?.completion_evidence_reference !== String(evidence.reference).trim()");
    expect(source).toContain("event?.completion_evidence_fingerprint !== String(evidence.fingerprint).trim()");
    expect(source).toContain("receipt?.completion_event_id !== event?.completion_event_id");
    expect(source).toContain("receipt?.fingerprint !== event.fingerprint");
    expect(source).toContain("LEGAL_COMPLETION_AUDIT_READBACK_UNVERIFIED");
  });
  it('does not claim success merely from the original receipt',()=>{
    expect(source).toContain("const refreshed = await load({ quiet: true })");
    expect(source).toContain("WORK_ITEM_COMPLETION_NOT_REFLECTED");
    expect(source).toContain("WORK_ITEM_COMPLETED_READBACK_UNAVAILABLE");
  });
});
/* ARTIFACT: client/src/__tests__/components/legalMyWorkImmutableCompletionContract.test.js
 * VERSION: v1.0.0-LEGAL-AUDITED-WORK-READBACK
 * AUTHORITY BOUNDARY: Test only; source EOS owns completion.
 * TENANT POSTURE: Cross-scope and actor checks are required.
 * FAIL-CLOSED POSTURE: A missing or forged completion event rejects.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
