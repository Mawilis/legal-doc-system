/**
 * TITLE: WILSY OS HR23 Tenant Agreement People UX Certification
 * VERSION: v1.2.0-P0-EXACT-OFFER-MY-WORK-ENTRY
 * AUTHORITY: Client-only source/authority contract regressions.
 * EPITOME: Prevent tenant, candidate, role and signing drift in People Offers.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr23TenantAgreementCase.test.js
 * COLLABORATION / OWNERSHIP: HrTenantAgreementCase, HrDashboard,
 * AgreementExecutionStages and HR23 exact-head client CI.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.2.0-P0-EXACT-OFFER-MY-WORK-ENTRY certifies the exact My Work offer handoff and continued source revalidation.
 * HISTORICAL CHANGELOG: v1.1.0-TENANT-PREPARATION-UX-CERT checks source-gated
 * preparation with EOS readback and no invented contract or employee state.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No live tenant profiles or credentials.
 * TENANT BOUNDARY: Exact authenticated tenant and offer identities required.
 * AUTHORITY BOUNDARY: No Founder privilege is transferred to customer HR.
 * FINANCIAL AUTHORITY BOUNDARY: No Finance decisions or monetary execution.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const read=(path)=>readFileSync(resolve(process.cwd(),path),'utf8');
const desk=read('src/components/hr/HrTenantAgreementCase.jsx');
const dashboard=read('src/components/hr/HrDashboard.jsx');
const stages=read('src/components/workspaces/AgreementExecutionStages.jsx');
const globalStyles=read('src/index.css');

describe('HR23 tenant agreement case in People Offers',()=>{
  it('mounts on actual offer records, not a Founder-only page',()=>{
    expect(dashboard).toContain("import HrTenantAgreementCase from './HrTenantAgreementCase.jsx'");
    expect(dashboard).toContain('<HrTenantAgreementCase tenantId={tenantId} offer={item} scopeKey={tenantScopeKey}');
    expect(dashboard).toContain("focusOfferId={new URLSearchParams(location.search).get('agreement_offer')}");
    expect(desk).toContain("import AgreementExecutionStages from '../workspaces/AgreementExecutionStages.jsx'");
    expect(desk).not.toContain("WILSYTENANT-4CD2FZ4O");
    expect(desk).not.toContain("Senior Architect");
  });
  it('requires source-owned tenant offer candidate and requisition identities',()=>{
    expect(desk).toContain('row?.tenant_id!==tenantId');
    expect(desk).toContain('row.offer_id!==offerId');
    expect(desk).toContain('row.offer_revision!==offer.revision');
    expect(desk).toContain('row.candidate_id!==offer.candidate_id');
    expect(desk).toContain('row.requisition_id!==offer.requisition_id');
    expect(desk).toContain("row.checks?.approved_requisition!=='VERIFIED'");
    expect(desk).toContain("row.checks?.candidate_offer_binding!=='VERIFIED'");
    expect(desk).toContain('row.agreement_executed!==false');
    expect(desk).toContain('row.employee_admitted!==false');
    expect(desk).toContain('row.iam_granted!==false');
  });
  it('offers tenant-specific preparation only for approved selected source and reconciles receipt',()=>{
    expect(desk).toContain("row.offer_status==='APPROVED'");
    expect(desk).toContain("row.candidate_stage!=='SELECTED'");
    expect(desk).toContain("state.caseRow.candidate_stage==='SELECTED'");
    expect(desk).toContain("preparation.status==='ABSENT'");
    expect(desk).toContain("expected_offer_revision:row.offer_revision");
    expect(desk).toContain("expected_candidate_revision:row.candidate_revision");
    expect(desk).toContain("expected_requisition_revision:row.requisition_revision");
    expect(desk).toContain("'Idempotency-Key':key");
    expect(desk).toContain("verifiedPreparation(confirmed?.data,tenantId,offer)");
    expect(desk).toContain('Start governed agreement preparation');
    expect(desk).toContain('Current HR capacity is not authorized to prepare agreements.');
    expect(desk).toContain('Legal, Finance, identity and signing remain separate approvals.');
  });
  it('keeps agreement gate requirements readable and distinguishes human action from missing integration',()=>{
    expect(stages).toContain("title:'Independent legal clauses'");
    expect(stages).toContain("title:'Finance Controller review'");
    expect(stages).toContain("title:'External identity binding'");
    expect(stages).toContain("color:'#0f172a'");
    expect(stages).toContain("WebkitTextFillColor:'#0f172a'");
    expect(stages).toContain("color:'#64748b'");
    expect(stages).toContain("background:'#fffbeb'");
    expect(stages).toContain("color:'#b45309'");
    expect(stages).toContain("background:'#f1f5f9'");
    expect(stages).toContain("color:'#475569'");
    expect(stages).toContain("integration-required");
    expect(stages).toContain("action-required");
    expect(stages).toContain("textTransform:'none'");
    expect(stages).not.toContain("text-[#805000]");
    expect(stages).toContain("hint:'Approved clauses from an independent legal source must be present.'");
    expect(stages).toContain('data-agreement-gate-helper="true"');
    expect(stages).toContain("hint:'Compensation and held budget/FTE must be reviewed.'");
    expect(stages).toContain("hint:'External identity issuer and protected subject binding are required.'");
    expect(stages).toContain("hint:'An authorized worker must verify the protected S3 PDF and audit receipt.'");
    expect(stages).toContain("hint:'Separate signing mandate and cryptographic proof required.'");
    expect(stages).toContain("hint:'Protected invitation and independently verified delivery receipt required.'");
    expect(stages).toContain("hint:'A verified employee signature is not the acting administrator session.'");
    expect(globalStyles).toContain('[data-agreement-gate-helper="true"]');
    expect(globalStyles).toContain('color: #64748b !important');
    expect(globalStyles).toContain('-webkit-text-fill-color: #64748b !important');
    expect(globalStyles).toContain('text-transform: none !important');
    expect(globalStyles).toContain('font-weight: 400 !important');
  });
  it('keeps absent tenant signing authority visibly blocked',()=>{
    expect(desk).toContain('Founder-only signing permission is not transferable');
    expect(desk).toContain('Your active People role is not authorized');
    expect(desk).toContain('No document or signature has been created');
    expect(desk).not.toContain('Sign agreement now');
    expect(desk).not.toContain('/hr/founder/');
    expect(stages).toContain('employer_signing_authority');
    expect(stages).toContain('separate_employment_admission');
    expect(stages).toContain('WebkitTextFillColor');
  });
});
/*
 * ARTIFACT: client/src/__tests__/components/hr23TenantAgreementCase.test.js
 * VERSION: v1.2.0-P0-EXACT-OFFER-MY-WORK-ENTRY
 * AUTHORITY BOUNDARY: Source assertion, no live employment command.
 * TENANT POSTURE: Non-Founder case and exact tenant reference preservation.
 * FAIL-CLOSED POSTURE: No UI success without source-verified receipt contract.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
