/**
 * TITLE: WILSY OS HR23 My Work Agreement Execution Client Certification
 * VERSION: v1.0.0-P0-INPLACE-AGREEMENT-READBACK-CERT
 * AUTHORITY: Synthetic client source/command contract verification.
 * EPITOME: Ensure execution from one work item has three EOS proof boundaries.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr23AgreementMyWorkAction.test.js
 * COLLABORATION / OWNERSHIP: HrAgreementMyWorkAction and MyWorkWorkspace.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.0.0-P0-INPLACE-AGREEMENT-READBACK-CERT asserts exact source,
 * revision-bound command, receipt verification and post-command queue removal.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Source inspection only; no candidate information.
 * TENANT BOUNDARY: Exact current tenant and current principal required.
 * AUTHORITY BOUNDARY: Preparation only; no employer or employee signatures.
 * FINANCIAL AUTHORITY BOUNDARY: No Finance execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const read=p=>readFileSync(resolve(process.cwd(),p),'utf8');
const action=read('src/components/workspaces/HrAgreementMyWorkAction.jsx');
const work=read('src/components/workspaces/MyWorkWorkspace.jsx');

describe('P0 source-executable agreement work',()=>{
 it('attaches in-place command only to exact work owner and source identifier',()=>{
   expect(work).toContain("import HrAgreementMyWorkAction from './HrAgreementMyWorkAction.jsx'");
   expect(work).toContain("selectedItem.kind === 'HR_TENANT_AGREEMENT_PREPARE'");
   expect(work).toContain('<HrAgreementMyWorkAction');
   expect(work).toContain('selectedItem.owner_principal_id===authUser?.id');
   expect(action).toContain("item?.owner_principal_id===principalId");
   expect(action).toContain("item.kind==='HR_TENANT_AGREEMENT_PREPARE'");
 });
 it('validates independent source truth before making a command available',()=>{
   for(const required of [
     "row.offer_revision!==revision","row.candidate_stage!=='SELECTED'",
     "row.offer_status!=='APPROVED'",
     "row.checks?.committed_budget_and_fte!=='VERIFIED'",
     "row.checks?.approved_requisition!=='VERIFIED'",
     "row.checks?.candidate_offer_binding!=='VERIFIED'",
     "row.agreement_executed!==false","row.employee_admitted!==false",
     "row.iam_granted!==false",
   ])expect(action).toContain(required);
 });
 it('requires idempotent EOS write, authoritative receipt and missing work item',()=>{
   expect(action).toContain("keyRef.current='hr23-mywork-'+crypto.randomUUID()");
   expect(action).toContain("expected_offer_revision:row.offer_revision");
   expect(action).toContain("expected_candidate_revision:row.candidate_revision");
   expect(action).toContain("expected_requisition_revision:row.requisition_revision");
   expect(action).toContain("preparationReceipt(command?.data,tenantId,row)");
   expect(action).toContain("preparationReceipt(read?.data,tenantId,row)");
   expect(action).toContain("admitted.preparation_id!==confirmed.preparation_id");
   expect(action).toContain("removed!==true");
   expect(work).toContain('const removed=!refreshed.items.some(item=>item.source_key===workKey)');
 });
 it('never creates contract execution or employment success from preparation',()=>{
   expect(action).toContain('No signing or employee admission has been claimed');
   expect(action).toContain('It does not generate a signed contract or admit an employee');
   expect(action).not.toContain('/employment/admission');
   expect(action).not.toContain('Sign on behalf of candidate');
   expect(action).toContain('role="alert"');
   expect(action).toContain('min-h-11');
 });
});
/*
 * ARTIFACT: client/src/__tests__/components/hr23AgreementMyWorkAction.test.js
 * VERSION: v1.0.0-P0-INPLACE-AGREEMENT-READBACK-CERT
 * AUTHORITY BOUNDARY: Tests do not execute real source commands.
 * TENANT POSTURE: Exact tenant and principal source checks are mandatory.
 * FAIL-CLOSED POSTURE: No UI completion absent a verified EOS receipt and missing task.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
