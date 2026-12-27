/**
 * TITLE: WILSY OS Shared Employment Agreement Lifecycle
 * VERSION: v1.2.0-READABLE-GOVERNANCE-GATES
 * AUTHORITY: Source-driven presentation, never an EOS command or permission.
 * EPITOME: Nine consistent agreement stages for Headquarters and all tenants.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/AgreementExecutionStages.jsx
 * COLLABORATION / OWNERSHIP: FounderAgreementExecutionDesk, HrTenantAgreementCase,
 * EOS source projections and client status certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-03
 * CHANGELOG: v1.2.0-READABLE-GOVERNANCE-GATES restores sentence-case dark labels,
 * readable helper text and distinct human-action versus missing-integration states.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No candidate PII, contractual text or tokens.
 * TENANT BOUNDARY: Renders only the caller-provided authorized source checks.
 * AUTHORITY BOUNDARY: No signatures, approvals, employee admission or IAM grant.
 * FINANCIAL AUTHORITY BOUNDARY: Does not authorize or execute funding.
 */
import React from 'react';

export const AGREEMENT_STAGES=Object.freeze([
  {key:'approved_legal_template',title:'Independent legal clauses',hint:'Approved clauses from an independent legal source must be present.'},
  {key:'committed_budget_and_fte',title:'Finance Controller review',hint:'Compensation and held budget/FTE must be reviewed.'},
  {key:'independently_verified_employee_identity',title:'External identity binding',hint:'External identity issuer and protected subject binding are required.'},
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
      const verified=current==='VERIFIED';
      const integration=current==='NOT_CONNECTED';
      const status=verified?'Verified':integration?'Integration required':'Action required';
      const tone=verified
        ?{color:'#166534',background:'#f0fdf4',border:'#86efac',dot:'#15803d'}
        :integration
          ?{color:'#475569',background:'#f1f5f9',border:'#cbd5e1',dot:'#64748b'}
          :{color:'#b45309',background:'#fffbeb',border:'#fcd34d',dot:'#d97706'};
      return <li className="hr23Desk__step flex flex-wrap items-start justify-between gap-3 border-t border-slate-200 py-3" key={stage.key}
        data-gate-state={verified?'verified':integration?'integration-required':'action-required'}>
        <div className="hr23Desk__stepText grid min-w-0 flex-1 gap-1">
          <div className="flex min-w-0 items-center gap-2">
            <span aria-hidden="true" className="h-2 w-2 shrink-0 rounded-full" style={{backgroundColor:tone.dot}}/>
            <strong className="text-[13px] font-semibold normal-case tracking-normal"
              style={{color:'#0f172a',WebkitTextFillColor:'#0f172a',textTransform:'none',fontWeight:600}}>
              {stage.title}
            </strong>
          </div>
          <small data-agreement-gate-helper="true" className="pl-4 text-xs leading-5 normal-case tracking-normal"
            style={{color:'#64748b',WebkitTextFillColor:'#64748b',textTransform:'none',fontWeight:400}}>
            {stage.hint}
          </small>
        </div>
        <span className="hr23Desk__tag shrink-0 rounded-md border px-2 py-1 text-[11px] font-semibold normal-case tracking-normal"
          data-state={current}
          style={{color:tone.color,WebkitTextFillColor:tone.color,backgroundColor:tone.background,borderColor:tone.border,textTransform:'none',fontWeight:600}}>
          {status}
        </span>
      </li>;
    })}
  </ol>;
}
/*
 * ARTIFACT: client/src/components/workspaces/AgreementExecutionStages.jsx
 * VERSION: v1.2.0-READABLE-GOVERNANCE-GATES
 * AUTHORITY BOUNDARY: Projection only; no institutional decision.
 * TENANT POSTURE: No tenant selector or cross-tenant source access.
 * FAIL-CLOSED POSTURE: Missing stage checks display as action required.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
