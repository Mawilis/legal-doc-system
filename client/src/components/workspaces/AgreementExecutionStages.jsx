/**
 * Shared employment agreement stage presentation.
 * Role and tenant neutral: authorities and status arrive from governed EOS
 * commands, never inferred from job title, organization or UI capacity.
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
  return <ol className="hr23Desk__steps" aria-label="Employment agreement lifecycle">
    {AGREEMENT_STAGES.map(stage=>{
      const current=checks?.[stage.key]||'BLOCKED';
      return <li className="hr23Desk__step" key={stage.key}>
        <div className="hr23Desk__stepText">
          <strong>{stage.title}</strong>
          <small>{stage.hint}</small>
        </div>
        <span className="hr23Desk__tag" data-state={current}>
          {current==='VERIFIED'?'Verified':current==='NOT_CONNECTED'?'Integration required':'Action required'}
        </span>
      </li>;
    })}
  </ol>;
}
