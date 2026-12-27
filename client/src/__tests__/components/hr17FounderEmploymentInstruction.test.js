/**
 * TITLE: WILSY OS HR17 Source-Bound Founder Employment Instruction UI Contract
 * VERSION: v1.11.6-HR17-DYNAMIC-ROLE-COPY
 * AUTHORITY: Contract assertions for Owner-only EOS instruction, no employee grant.
 * EPITOME: Verify executable instruction POST/readback, source guards, secure date picker.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hr17FounderEmploymentInstruction.test.js
 * COLLABORATION / OWNERSHIP: FounderEmploymentReadiness.jsx and HR17 EOS router.
 * CERTIFICATION / UPDATE DATE: 2026-12-05
 * CHANGELOG: v1.11.6-HR17-DYNAMIC-ROLE-COPY aligns source-copy assertions with the current dynamically selected approved role while preserving Founder approval, admission and evidence boundaries.
 * HISTORICAL CHANGELOG: v1.11.3-INTERVIEW-PRIORITY-FULL-SYNTAX-CERT repairs both repeated invalid literals without weakening the existing interview-source assertions.
 * HISTORICAL CHANGELOG: v1.11.2-INTERVIEW-PRIORITY-SYNTAX-CERT escapes the apostrophe in the existing interview-priority string assertion so Vitest can parse and execute it; expected source text is unchanged.
 * HISTORICAL CHANGELOG: v1.11.1-INTERVIEW-PRIORITY-CONTRACT verifies the uncompleted interview is prioritized over premature contract signing and that authentic receipt/identity gates remain separate.
 * HISTORICAL CHANGELOG: v1.11.0-HR23-VERIFIED-LEGAL-EVIDENCE-CERT verifies actual source template bytes/hash and the dossier's boolean Legal approval rather than assuming independent review always remains false.
 * CHANGELOG: v1.11.5-HR17-CURRENT-ADMISSION-GATE-COPY certifies same-FEI document execution preflight, separate legal/Finance truth and fail-closed identity/signing blockers.
 * HISTORICAL CHANGELOG: v1.9.0-HR23-LEGAL-COUNSEL-DECISION-UX-CERT verifies actual Legal review text source, independent approve/reject command and task readback without signing.\n * HISTORICAL CHANGELOG: v1.8.0-HR23-FUNDING-RESERVE-RELEASE-UX-CERT verifies source-bound Finance funding reserve/release interaction, cancellation evidence and exact persisted readback without employee claims.\n * HISTORICAL CHANGELOG: v1.7.0-HR23-FINANCE-WORKFLOW-CLIENT-CERT certifies exact My Work Finance agreement task handling, no manual allocation reference, source readback and independent review without reservation.\n * HISTORICAL CHANGELOG: v1.6.0-HR23-AGREEMENT-DOSSIER-CASE-CLIENT-CERT verifies source-bound case readback and accessible dossier blocking states without grant or false executed status.\n * HISTORICAL CHANGELOG: v1.5.0-AGREEMENT-MY-WORK-READBACK-CERT certifies exact FEI/revision My Work handoff, EOS prerequisite readback, stale-source attention, and no invented signing/admission.\n * HISTORICAL CHANGELOG: v1.4.0-AGREEMENT-EXECUTION-BOUNDARY-CERT verifies the Founder execution handoff and verifies no signing, acceptance or employee admission is asserted.\n * HISTORICAL CHANGELOG: v1.3.2-ACTION-COLOR-SPECIFICITY-CERT ensures scoped semantic colors override the global navy selector and admission remains a distinct pending action.\n * HISTORICAL CHANGELOG: v1.3.1-SEMANTIC-DATE-NEXT-ACTION-CERT verifies future, overdue and cancelled instruction dates plus action-required coloring without increasing typography or card size.\n * HISTORICAL CHANGELOG: v1.3.0-GOVERNED-LIFECYCLE-CLIENT-CERT verifies revision-checked rescheduling, cancellation, compact date chooser, persisted audit and no automatic duplicate commands.\n * HISTORICAL CHANGELOG: v1.2.3-COMPACT-AUDIT-RECEIPT-CERT verifies source-backed completion tone, expandable FEI/EXEC audit details and removal of duplicated technical banners.\n * HISTORICAL CHANGELOG: v1.2.2-TASK-FIRST-COLLAPSE-CERT verifies collapsed idle task, accessible disclosure and inline status without changing submit semantics.\n * HISTORICAL CHANGELOG: v1.2.1-VALID-DATE-SUBMISSION-CERT executes the real submit regex against YYYY-MM-DD and proves invalid-date feedback instead of silent return.\n * HISTORICAL CHANGELOG: v1.2.0-DECISION-AUDIT-CERT verifies matching decision preflight, 201 receipt, readback, and immutable event correlation before success.\n * HISTORICAL CHANGELOG: v1.1.1-SUBMISSION-ERROR-READBACK-CERT verifies precise EOS error surfacing and read-only reconciliation of ambiguous POST outcomes.\n * HISTORICAL CHANGELOG: v1.1.0-REASON-PROPOSAL-CERT verifies on-demand EOS suggestion, review and optional edit, with no auto-submit.\n * HISTORICAL CHANGELOG: v1.0.1-HR17-EMPLOYMENT-LAYOUT-CERT adds responsive layout, visible reason, checkbox dimensions and submit affordance regression.\n * HISTORICAL CHANGELOG: v1.0.0-HR17-EMPLOYMENT-INSTRUCTION-CLIENT-CERT enforces direct receipt/readback loop.
 * COMPLIANCE: AGENTS.md, POPIA section 19.
 * SECURITY / PRIVACY POSTURE: No real employment terms, PII, or secrets.
 * TENANT BOUNDARY: Existing authenticated canonical Founder context only.
 * AUTHORITY BOUNDARY: No employment admission or forged acceptance.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const source=readFileSync(resolve(process.cwd(),'src/components/workspaces/FounderEmploymentReadiness.jsx'),'utf8');
const myWorkSource=readFileSync(resolve(process.cwd(),'src/components/workspaces/MyWorkWorkspace.jsx'),'utf8');
const financeAgreementSource=readFileSync(resolve(process.cwd(),'src/components/workspaces/FounderAgreementFinanceReview.jsx'),'utf8');
const fundingSource=readFileSync(resolve(process.cwd(),'src/components/workspaces/FounderAgreementFundingAction.jsx'),'utf8');
const counselSource=readFileSync(resolve(process.cwd(),'src/components/workspaces/EmploymentLegalTemplateReview.jsx'),'utf8');
describe('HR17 Founder agreement instruction is source-checked EOS work',()=>{
  it('reads and authenticates an exact persisted instruction list',()=>{
    expect(source).toContain("api.get('/hr/founder/employment-instructions'");
    expect(source).toContain("schema==='WILSY-FOUNDER-EMPLOYMENT-INSTRUCTIONS/V1'");
    expect(source).toContain("data.tenant_id===TENANT && data.employee_admitted===false");
    expect(source).toContain("item.agreement_executed===false");
    expect(source).toContain("item.identity_acceptance_verified===false");
    expect(source).toContain("item.employee_admitted===false && item.identity_granted===false");
    expect(source).toContain("currentInstructions.status==='VERIFIED'");
    expect(source).toContain("item.link_id===verifiedLink.link_id");
  });
  it('posts only explicit source-verified acknowledged instruction',()=>{
    expect(source).toContain("api.post('/hr/founder/employment-instructions'");
    expect(source).toContain('link_id:verifiedLink.link_id,intended_start_date:instructionStart');
    expect(source).toContain('founder_acknowledged:true,reason:instructionReason.trim()');
    expect(source).toContain("'Idempotency-Key':key");
    expect(source).toContain("setInstructionKey(key)");
    expect(source).toContain("status!=='PREPARED_AGREEMENT_REQUIRED'");
    expect(source).toContain("record?.employee_admitted!==false");
    expect(source).toContain("const items=await refreshInstructions()");
    expect(source).toContain('FOUNDER_EMPLOYMENT_INSTRUCTION_READBACK_UNVERIFIED');
  });
  it('renders a readable responsive agreement form with visible reason, aligned consent and action',()=>{
    expect(source).toContain('className="founderEmployment__instructionForm"');
    expect(source).toContain('className="founderEmployment__instructionField"');
    expect(source).toContain('className="founderEmployment__instructionReason"');
    expect(source).toContain('className="founderEmployment__instructionAck"');
    expect(source).toContain('className="founderEmployment__instructionActions"');
    expect(source).toContain('.founderEmployment__instructionReason{box-sizing:border-box;display:block!important;width:100%!important;');
    expect(source).toContain('.founderEmployment__instructionAck{grid-column:1/-1;display:flex!important;');
    expect(source).toContain('input[type="checkbox"]{width:18px!important;height:18px!important;min-height:18px!important;');
    expect(source).toContain('@media(max-width:760px){.founderEmployment__instructionForm{grid-template-columns:minmax(0,1fr)}');
    expect(source).toContain("api.get('/hr/founder/employment-instructions/reason-proposal'");
    expect(source).toContain('Suggest from verified records');
    expect(source).toContain('Edit proposed reason');
    expect(source).toContain("data.generated_by!=='SOURCE_BOUND_RULES'");
    expect(source).toContain("data.requires_human_review!==true");
    expect(source).toContain("reasonProposal.status!=='READY'");
    expect(source).not.toContain('placeholder="Explain the employment agreement preparation request (30 characters minimum)"');
    expect(source).toContain("instructionReason.trim().length<30");
  });
  it('shows actual EOS POST status and performs only read-only reconciliation after failure',()=>{
    expect(source).toContain('const http=error?.response?.status;');
    expect(source).toContain("raw?.detail??raw?.error_code??raw?.code");
    expect(source).toContain("const items=await refreshInstructions()");
    expect(source).toContain("item.link_id===verifiedLink.link_id");
    expect(source).toContain("item.intended_start_date===instructionStart");
    expect(source).toContain("const http=error?.response?.status;");
    expect(source).toContain("stage='PREFLIGHT'");
    expect(source).toContain("stage='POST'");
    expect(source).toContain("stage='READBACK'");
    expect(source).toContain("stage='AUDIT'");
    expect(source).toContain("'HTTP '+http");
    expect(source).toContain('No automatic repeat submission.');
    expect(source).toContain("const items=await refreshInstructions()");
    expect(source).not.toContain("'No confirmed persisted instruction. Retry with the same command key after verifying EOS.'");
  });
  it('checks dual decision authority and current staffing sources before POST',()=>{
    expect(source).toContain("api.get('/hr/founder/employment-instructions/submission-preflight'");
    expect(source).toContain("schema!=='WILSY-FOUNDER-EMPLOYMENT-SUBMISSION-PREFLIGHT/V1'");
    expect(source).toContain("admission.decision_authorizations_admitted!==true");
    expect(source).toContain("admission.instruction_committed!==false");
    expect(source).toContain("stage='POST'");
  });
  it('matches real execution receipt and immutable audit before saved status',()=>{
    expect(source).toContain("response?.status!==201");
    expect(source).toContain("record?.execution_id");
    expect(source).toContain("item.execution_id===record.execution_id");
    expect(source).toContain("api.get(");
    expect(source).toContain("+'/audit'");
    expect(source).toContain("data.event_persisted===true && data.instruction_persisted===true");
    expect(source).toContain("FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED");
    expect(source).toContain("if(await verifyInstructionAudit(existing))");
    expect(source).toContain("No duplicate POST issued.");
  });
  it('accepts a real YYYY-MM-DD date so the governed POST is reachable',()=>{
    // Extract and exercise the EXACT date guard used by submitInstruction.
    const dateGuard=source.match(/if\(!\/(\^.*\$)\/\.test\(instructionStart\)\)/);
    expect(dateGuard).not.toBeNull();
    const pattern=new RegExp(dateGuard[1]);
    expect(pattern.test('2026-11-30')).toBe(true);
    expect(pattern.test('2030-01-09')).toBe(true);
    expect(pattern.test('2026-1-9')).toBe(false);
    expect(pattern.test('\\\\d{4}-\\\\d{2}-\\\\d{2}')).toBe(false);
    expect(source).toContain('className="founderEmployment__instructionProgress"');
    expect(source).toContain('className="founderEmployment__busy"');
    expect(source).toContain("instructionSubmit.status==='PENDING'||instructionSubmit.status==='FAILED'");
    expect(source).toContain('aria-live="polite"');
    expect(source).toContain('Invalid employment start date format. Choose a date using the calendar.');
    expect(source).toContain('The selected start date is invalid or in the past. Choose a valid date.');
    expect(source).toContain("setInstructionSubmit({status:'PENDING',message:'Verifying current EOS submission authority…'});");
  });
  it('keeps HR17 form collapsed until explicitly requested and shows status in compact row',()=>{
    expect(source).toContain("const [instructionExpanded,setInstructionExpanded]=useState(false)");
    expect(source).toContain("setInstructionExpanded(false);setLifecycleMode('NONE')");
    expect(source).toContain("setInstructionStart('')");
    expect(source).toContain('aria-expanded={instructionExpanded}');
    expect(source).toContain('aria-controls="founderEmploymentInstructionDetails"');
    expect(source).toContain("onClick={()=>setInstructionExpanded(open=>!open)}");
    expect(source).toContain("{instructionExpanded&&<div id=\"founderEmploymentInstructionDetails\"");
    expect(source).toContain("instructionSubmit.status==='FAILED'&&!instructionExpanded");
    expect(source).toContain("instructionSubmit.status==='PENDING'&&<p role=\"status\"");
    expect(source).toContain("existingInstruction.status!=='CANCELLED'&&<div className=\"founderEmployment__receiptNext\"");
    expect(source).toContain('Agreement execution is still blocked — preparation is not a signed contract.');
    expect(source).toContain('existingInstruction.instruction_id');
    expect(source).toContain('existingInstruction.revision??1');
    expect(source).toContain('Open authorized HR sources');
    expect(source).toContain('No agreement has been generated, dispatched, signed or accepted by this instruction.');
    expect(source).toContain("existingInstruction.status==='PREPARED_AGREEMENT_REQUIRED'");

  });
  it('shows a concise source-bound receipt and hides technical audit IDs until requested',()=>{
    expect(source).toContain('aria-label="Employment preparation instruction receipt"');
    expect(source).toContain('Preparation instruction recorded');
    expect(source).toContain('className="founderEmployment__receiptSuccess"');
    expect(source).toContain('<details className="founderEmployment__receiptAudit">');
    expect(source).toContain('<summary>View EOS instruction and audit evidence</summary>');
    expect(source).toContain('existingInstruction.instruction_id');
    expect(source).toContain('existingInstruction.execution_id');
    expect(source).toContain("(instructionSubmit.status==='SAVED'||lifecycleResult.status==='SAVED')&&<div>");
    expect(source).toContain('Persisted instruction and immutable audit confirmed');
    expect(source).toContain("instructionSubmit.status==='SAVED'&&!existingInstruction");
    expect(source).not.toContain('EOS HTTP 201 · {');
    expect(source).toContain("The {targetPositionTitle} candidate's interview standard must be approved");
    expect(source).toContain('before employee admission.');
  });
  it('supports compact audited amendment and cancellation of the same FEI record',()=>{
    expect(source).toContain("api.patch(endpoint+'/start-date'");
    expect(source).toContain("api.post(endpoint+'/cancel'");
    expect(source).toContain("expected_revision:revision,new_start_date:lifecycleStart,founder_acknowledged:true");
    expect(source).toContain("expected_revision:revision,founder_acknowledged:true");
    expect(source).toContain("record?.revision!==revision+1");
    expect(source).toContain("record?.execution_id!==existingInstruction.execution_id");
    expect(source).toContain("if(!await verifyInstructionAudit(stored))");
    expect(source).toContain("No automatic repeat command.");
    expect(source).toContain("setLifecycleMode('NONE')");
    expect(source).toContain("existingInstruction.status==='CANCELLED'?'Preparation cancelled'");
    expect(source).toContain("existingInstruction.intended_start_date<instructionTodayIso");
    expect(source).toContain("Change start date");
    expect(source).toContain("Cancel preparation");
    expect(source).toContain("The intended start date has passed.");
    expect(source).toContain("role={lifecycleResult.status==='FAILED'?'alert':'status'}");
    expect(source).toContain("aria-label=\"Revised start date calendar\"");
    expect(source).toContain("['PREPARED_AGREEMENT_REQUIRED','SOURCE_CHANGED','CANCELLED']");
    expect(source).toContain("const [lifecycleHistory,setLifecycleHistory]=useState({status:'IDLE',items:[]})");
    expect(source).toContain("const loadLifecycleHistory=async()=>");
    expect(source).toContain("data.history.length===revision");
    expect(source).toContain("data.history.every((item,index)=>item.revision===index+1");
    expect(source).toContain("Verify change history");
    expect(source).toContain('aria-label="Verified instruction changes"');

  });
  it('shows actionable agreement status and date with separate semantic tones',()=>{
    expect(source).toContain("existingInstruction.intended_start_date<instructionTodayIso?'founderEmployment__statusAttention':'founderEmployment__statusInfo'");
    expect(source).toContain("existingInstruction.status==='CANCELLED'?'founderEmployment__statusNeutral'");
    expect(source).toContain('Date passed');
    expect(source).toContain('Staffing preparation only · Agreement not yet executable');
    expect(source).toContain("The {targetPositionTitle} candidate's interview standard must be approved");
    expect(source).toContain('founderEmployment__statusNeutral');
    expect(source).toContain('.founderEmployment__receiptNext{margin:0!important;font-size:12px');
    expect(source).toContain('.founderEmployment__statusAttention{color:#805200!important');
  });
  it('makes the action and future date visible despite the base navy typography reset',()=>{
    expect(source).toContain('.founderEmployment :is(h2,h3,p,span,strong,dt,dd,label){color:#183450!important');
    expect(source).toContain('.founderEmployment .founderEmployment__receiptNext .founderEmployment__statusAttention,');
    expect(source).toContain('.founderEmployment .founderEmployment__receiptMeta .founderEmployment__statusInfo {');
    expect(source).toContain('.founderEmployment .founderEmployment__statusNeutral,');
    expect(source).toContain('Staffing preparation only · Agreement not yet executable');
    expect(source).toContain("existingInstruction.intended_start_date<instructionTodayIso?'founderEmployment__statusAttention':'founderEmployment__statusInfo'");
    expect(source).toContain('Admission gated · interview and executed agreement pending');
    expect(source).toContain('Admission gated · offer execution, employee acceptance and custody pending');
  });
  it('provides independent Legal counsel approval with source-bound template bytes',()=>{
    expect(myWorkSource).toContain('EmploymentLegalTemplateReview');
    expect(myWorkSource).toContain('HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW');
    expect(counselSource).toContain('WILSY-HR23-LEGAL-TEMPLATE-REVIEW/V1');
    expect(counselSource).toContain('WILSY-HR23-LEGAL-TEMPLATE/V1');
    expect(counselSource).toContain('row.revision!==task.revision');
    expect(counselSource).toContain('record.content_sha3_512!==source.content_sha3_512');
    expect(counselSource).toContain('Record independent Legal decision');
    expect(counselSource).toContain('employment_agreement_executed!==false');
    expect(counselSource).toContain('employee_admitted!==false');
    expect(counselSource).toContain('review.record.body_markdown');
    expect(counselSource).toContain('review.record.content_sha3_512');
    expect(counselSource).toContain('Employment template clauses and statutory tokens');
    expect(counselSource).not.toContain('employee_admitted:true');
  });

  it('keeps Finance funding actions tied to authoritative reservation readback',()=>{
    expect(myWorkSource).toContain("FounderAgreementFundingAction");
    expect(myWorkSource).toContain("HR_FOUNDER_AGREEMENT_FUNDING_RESERVE");
    expect(myWorkSource).toContain("HR_FOUNDER_AGREEMENT_FUNDING_RELEASE");
    expect(fundingSource).toContain("WILSY-HR23-FINANCE-RESERVATION/V1");
    expect(fundingSource).toContain("WILSY-FOUNDER-AGREEMENT-FINANCE-READINESS/V1");
    expect(fundingSource).toContain("expected_dossier_revision:task.revision");
    expect(fundingSource).toContain("expected_reservation_revision:task.revision");
    expect(fundingSource).toContain("expected_cancelled_instruction_revision:state.source.instructionRevision");
    expect(fundingSource).toContain("record.cancelled_instruction_revision");
    expect(fundingSource).toContain("Commit approved funding");
    expect(fundingSource).toContain("Release cancelled funding");
    expect(fundingSource).toContain("confirmed?.reservation_id!==receipt.record.reservation_id");
    expect(fundingSource).toContain("confirmed?.agreement_executed!==false");
    expect(fundingSource).toContain("confirmed?.employee_admitted!==false");
    expect(fundingSource).not.toContain("employee_admitted:true");
  });

  it('provides a source-owned Finance review action with independent verified budget',()=>{
    expect(myWorkSource).toContain('HR_FOUNDER_AGREEMENT_FINANCE_REVIEW');
    expect(myWorkSource).toContain('FounderAgreementFinanceReview');
    expect(financeAgreementSource).toContain('FOUNDER_AGREEMENT_FINANCE:(FAG-[A-F0-9]{32}):REVIEW');
    expect(financeAgreementSource).toContain('/finance-readiness');
    expect(financeAgreementSource).toContain('expected_allocation_revision:state.allocation.allocation_revision');
    expect(financeAgreementSource).toContain('gross_compensation_minor:minor');
    expect(financeAgreementSource).toContain('Record independent Finance review');
    expect(financeAgreementSource).toContain('Finance review persisted and the work queue reconciled.');
    expect(financeAgreementSource).toContain('budget_reserved!==false');
    expect(financeAgreementSource).toContain('agreement_executed!==false');
    expect(financeAgreementSource).toContain('employee_admitted!==false');
    expect(financeAgreementSource).not.toContain('employee_admitted:true');
  });

  it('displays the exact EOS document execution gate without inventing signatures',()=>{
    expect(source).toContain("verifyDocumentExecution(existingInstruction)");
    expect(source).toContain("WILSY-HR23-DOCUMENT-EXECUTION-PREFLIGHT/V1");
    expect(source).toContain("source?.instruction_id!==id");
    expect(source).toContain("source.instruction_revision!==revision");
    expect(source).toContain("independently_verified_employee_identity");
    expect(source).toContain("employer_signing_authority");
    expect(source).toContain("signed_document_immutable_custody");
    expect(source).toContain("source.document_generation_admitted!==false");
    expect(source).toContain("source.agreement_executed!==false");
    expect(source).toContain("source.employee_admitted!==false");
    expect(source).toContain("Document execution remains blocked until independent evidence is connected.");
  });

  it('reconciles exact Founder instruction into the agreement dossier without fake signing',()=>{
    expect(source).toContain("readAgreementCase(existingInstruction)");
    expect(source).toContain("'/hr/founder/employment-agreements/instructions/'");
    expect(source).toContain("WILSY-FOUNDER-AGREEMENT-CASE/V1");
    expect(source).toContain("caseRow?.instruction_id!==id||caseRow.instruction_revision!==revision");
    expect(source).toContain("caseRow.agreement_executed!==false||caseRow.employee_admitted!==false");
    expect(source).toContain("caseRow.dossier?.compensation_authorized!==false");
    expect(source).toContain("typeof caseRow.dossier?.legal_template_approved!=='boolean'");
    expect(source).toContain("agreementCase.dossier.legal_template_approved");
    expect(source).toContain("Independent Legal template approval verified · Agreement not signed.");
    expect(source).toContain("No employment agreement dossier has been prepared");
    expect(source).toContain("Agreement draft recorded · Independent verification required");
    expect(source).toContain("No legal signing or employee action was issued.");
  });

  it('reads only matching EOS agreement readiness and preserves verified case focus',()=>{
    expect(source).toContain('WILSY-FOUNDER-AGREEMENT-READINESS/V1');
    expect(source).toContain("verifyAgreementReadiness(existingInstruction)");
    expect(source).toContain("data.instruction_id!==id||data.instruction_revision!==revision");
    expect(source).toContain("data.link_id!==record.link_id||data.audit_verified!==true");
    expect(source).toContain("data.agreement_execution_admitted!==false");
    expect(source).toContain("Agreement execution remains blocked");
    expect(source).toContain("useLocation");
    expect(source).toContain("params.get('employment_instruction')");
    expect(source).toContain("row.instruction_id===id && item.revision===revision".replace('row.','item.'));
    expect(source).toContain("requestedInstructionRevision!==existingInstruction.revision");
    expect(source).toContain("The selected My Work instruction revision is no longer current.");
    expect(myWorkSource).toContain("HR_FOUNDER_AGREEMENT_EXECUTION");
    expect(myWorkSource).toContain("FOUNDER_AGREEMENT:FEI-[A-F0-9]{32}:EXECUTE");
    expect(myWorkSource).toContain("employment_instruction=");
    expect(myWorkSource).toContain("String(selectedItem.revision)");
  });
  it('has functional explicit calendar and leaves employment unadmitted',()=>{
    expect(source).toContain('aria-label="Choose employment start date"');
    expect(source).toContain('aria-expanded={instructionCalendarOpen}');
    expect(source).toContain('aria-label="Employment start date calendar"');
    expect(source).toContain('aria-label="Previous employment month"');
    expect(source).toContain('aria-label="Next employment month"');
    expect(source).toContain("disabled={date<instructionTodayIso}");
    expect(source).toContain("onClick={()=>{setInstructionStart(date);setInstructionCalendarOpen(false);}}");
    expect(source).toContain("The {targetPositionTitle} candidate's interview standard must be approved");
    expect(source).toContain('before employee admission.');
    expect(source).not.toContain('employee_admitted:true');
  });
});
// ARTIFACT: client/src/__tests__/components/hr17FounderEmploymentInstruction.test.js
// VERSION: v1.11.6-HR17-DYNAMIC-ROLE-COPY
// AUTHORITY BOUNDARY: No client approval or employment creation.
// TENANT POSTURE: Canonical EOS source only.
// FAIL-CLOSED POSTURE: Unverified readback cannot signal saved agreement.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
