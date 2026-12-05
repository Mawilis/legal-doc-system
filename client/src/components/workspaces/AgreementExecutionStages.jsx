/**
 * TITLE: WILSY OS Shared Employment Agreement Lifecycle
 * VERSION: v1.1.0-TENANT-NEUTRAL-STATUS-UX
 * AUTHORITY: Source-driven presentation, never an EOS command or permission.
 * EPITOME: Nine consistent agreement stages for Headquarters and all tenants.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/AgreementExecutionStages.jsx
 * COLLABORATION / OWNERSHIP: FounderAgreementExecutionDesk, HrTenantAgreementCase,
 * EOS source projections and client status certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.1.0-TENANT-NEUTRAL-STATUS-UX preserves accessible
 * semantic styles across tenant People and Founder rendering contexts.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate PII, contractual text or tokens.
 * TENANT BOUNDARY: Renders only the caller-provided authorized source checks.
 * AUTHORITY BOUNDARY: No signatures, approvals, employee admission or IAM grant.
 * FINANCIAL AUTHORITY BOUNDARY: Does not authorize or execute funding.
 */
import React from 'react';

export const AGREEMENT_STAGES=Object.freeze([
  {key:'approved_legal_template',title:'Contract terms and Legal',hint:'Approved agreement clauses from an independent Legal source.'},
  {key:'committed_budget_and_fte',title:'Finance commitment',hint:'Finance Controller-reviewed compensation and held budget/FTE.'},
  {key:'independently_verified_employee_identity',title:'Employee identity',hint:'External identity issuer and protected subject binding are required.'},
  {key:'unsigned_draft_custody',title:'Generate and verify draft',hint:'An authorized worker must verify the protected S3 PDF and audit receipt.'},
  {key:'employer_signing_authority',title:'Employer signature',hint:'Separate signing mandate and cryptographic proof required.'},
  {key:'candidate_or_employee_protected_document_delivery',title:'Deliver to employee',hint:'Protected invitation and independently verified delivery receipt required.'},
  {key:'employee_cryptographic_acceptance',title:'Employee signature and acceptance',hint:'A verified employee signature is not the acting administrator session.'},
  {key:'signed_document_immutable_custody',title:'Executed agreement custody',hint:'Signed bytes, provider evidence and immutable version readback required.'},
  {key:'separate_employment_admission',title:'Admit employee',hint:'Separate EOS admission; never an automatic IAM grant.'},
]);

export default function AgreementExecutionStages({checks}){
  return <ol className="hr23Desk__steps m-0 grid list-none gap-0 p-0" aria-label="Employment agreement lifecycle">
    {AGREEMENT_STAGES.map(stage=>{
      const current=checks?.[stage.key]||'BLOCKED';
      return <li className="hr23Desk__step flex flex-wrap items-start justify-between gap-3 border-t border-slate-200 py-3" key={stage.key}>
        <div className="hr23Desk__stepText grid min-w-0 flex-1 gap-1">
          <strong className="text-[13px] font-bold text-[#153650]">{stage.title}</strong>
          <small className="text-xs leading-5 text-[#52677f]">{stage.hint}</small>
        </div>
        <span className="hr23Desk__tag rounded-md border px-2 py-1 text-[11px] font-bold" data-state={current}
          style={{color:current==='VERIFIED'?'#085a3d':current==='BLOCKED'?'#805000':'#344b66',
            WebkitTextFillColor:current==='VERIFIED'?'#085a3d':current==='BLOCKED'?'#805000':'#344b66',
            backgroundColor:current==='VERIFIED'?'#e2f6ec':current==='BLOCKED'?'#fff1dc':'#eef2f7',
            borderColor:current==='VERIFIED'?'#7cbea1':current==='BLOCKED'?'#d7b36c':'#afbed0'}}>
          {current==='VERIFIED'?'Verified':current==='NOT_CONNECTED'?'Integration required':'Action required'}
        </span>
      </li>;
    })}
  </ol>;
}
/*
 * ARTIFACT: client/src/components/workspaces/AgreementExecutionStages.jsx
 * VERSION: v1.1.0-TENANT-NEUTRAL-STATUS-UX
 * AUTHORITY BOUNDARY: Projection only; no institutional decision.
 * TENANT POSTURE: No tenant selector or cross-tenant source access.
 * FAIL-CLOSED POSTURE: Missing stage checks display as action required.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
