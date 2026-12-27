/**
 * TITLE: WILSY OS Founder Employment Agreement Execution Desk Regression
 * VERSION: v1.0.2-CANONICAL-AGREEMENT-STAGE-LABELS
 * AUTHORITY: Synthetic UI assertions only
 * EPITOME: Synthetic client source verification, issuance readiness and signer denial.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr23FounderAgreementExecutionDesk.test.js
 * COLLABORATION / OWNERSHIP: Headquarters, My Work, People, legal/Finance
 * source authority, and exact FEI/offer/candidate readback.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.2-CANONICAL-AGREEMENT-STAGE-LABELS aligns assertions with the shared nine-stage Legal, Finance, identity, custody and admission presentation; source gates remain unchanged.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: No private document bytes or invented signature.
 * TENANT BOUNDARY: Exact authenticated tenant, source and revision.
 * AUTHORITY BOUNDARY: Client never grants employment or employer signature.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const desk=readFileSync(resolve(process.cwd(),'src/components/workspaces/FounderAgreementExecutionDesk.jsx'),'utf8');
const stages=readFileSync(resolve(process.cwd(),'src/components/workspaces/AgreementExecutionStages.jsx'),'utf8');
const headquarters=readFileSync(resolve(process.cwd(),'src/components/workspaces/FounderEmploymentReadiness.jsx'),'utf8');

describe('HR23 source-driven Founder agreement execution desk',()=>{
 it('mounts the primary workspace in Headquarters and preserves audit disclosure',()=>{
   expect(headquarters).toContain("import FounderAgreementExecutionDesk from './FounderAgreementExecutionDesk.jsx';");
   expect(headquarters).toContain('<FounderAgreementExecutionDesk key={existingInstruction.instruction_id');
   expect(headquarters).toContain('Advanced EOS verification and case history');
   expect(headquarters).toContain('scopeKey={scope}');
   expect(headquarters).toContain('onOpenHrSources={onEnterHrCapacity}');
 });
 it('shows all agreement stages with explicit separate authority boundaries',()=>{
   for(const stage of ['Independent legal clauses','Finance Controller review','External identity binding',
     'Generate and verify draft','Employer signature','Deliver to employee',
     'Employee signature and acceptance','Executed agreement custody','Admit employee']){
     expect(stages).toContain(stage);
   }
   expect(desk).toContain('aria-live="polite"');
   expect(desk).toContain('Open authorized People sources');
   expect(desk).toContain('focus-visible');
   expect(desk).toContain('min-height:44px');
   expect(desk).not.toContain('Mark employee admitted');
   expect(desk).not.toContain('Sign on behalf of employee');
 });
 it('requires strict exact FEI, revision, tenant, EOS gates and safe issuance state',()=>{
   expect(desk).toContain("WILSY-HR23-DOCUMENT-EXECUTION-PREFLIGHT/V1");
   expect(desk).toContain("WILSY-HR23-DOCUMENT-ISSUANCE-INTENT/V1");
   expect(desk).toContain('row.instruction_revision!==revision');
   expect(desk).toContain("data?.tenant_id!==TENANT");
   expect(desk).toContain("row.agreement_executed!==false");
   expect(desk).toContain("row.employee_admitted!==false");
   expect(desk).toContain("row.iam_granted!==false");
   expect(desk).toContain("checks.document_issuance_intent==='BLOCKED'");
   expect(desk).toContain("checks.unsigned_draft_custody==='BLOCKED'");
   expect(desk).toContain("PRECONDITIONS.every(key=>checks[key]==='VERIFIED')");
 });
 it('submits governed issuance once and verifies authoritative readback',()=>{
   expect(desk).toContain("idempotency.current||(idempotency.current='hr23-ui-'+crypto.randomUUID())");
   expect(desk).toContain("expected_instruction_revision:revision");
   expect(desk).toContain("expected_dossier_revision:gate.dossier_revision");
   expect(desk).toContain("'Idempotency-Key':key");
   expect(desk).toContain("assertIntent(read?.data,id,revision,gate.dossier_id,gate.dossier_revision)");
   expect(desk).toContain('await refresh()');
   expect(desk).toContain('before retrying; the same request key will be reused');
 });
 it('uses approved position metadata and one shared role-neutral lifecycle',()=>{
   expect(headquarters).toContain('positionTitle={positions[0]?.name}');
   expect(desk).toContain("import AgreementExecutionStages from './AgreementExecutionStages.jsx'");
   expect(desk).toContain('<AgreementExecutionStages checks={checks}/>');
   expect(desk).toContain('positionTitle||"Approved position"');
   expect(stages).not.toContain('Senior Architect');
   expect(stages).not.toContain('WILSYTENANT-');
 });
 it('does not invent PDF downloads, signing, or employee admission',()=>{
   expect(desk).toContain('No downloadable PDF, employer signature, employee acceptance or admission is inferred');
   expect(desk).toContain('document_custody_verified');
   expect(stages).toContain('signed_document_immutable_custody');
   expect(desk).not.toContain("window.open(");
   expect(desk).not.toContain('/employees/admit');
 });
});
/*
 * ARTIFACT: client/src/__tests__/components/hr23FounderAgreementExecutionDesk.test.js
 * VERSION: v1.0.2-CANONICAL-AGREEMENT-STAGE-LABELS
 * AUTHORITY BOUNDARY: Presentation/test only; no issuer or signer authority.
 * TENANT POSTURE: Exact existing institution/client source.
 * FAIL-CLOSED POSTURE: No completed agreement without audited source.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
