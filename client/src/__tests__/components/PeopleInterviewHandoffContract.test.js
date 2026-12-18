/**
 * TITLE: WILSY OS Interview Approval Handoff and Candidate Context Regression
 * CHANGELOG: v1.7.0-CONFIRMED-SESSION-EXECUTION-HANDOFF-CONTRACT aligns the source contract with scheduled and confirmed session handoff; certifies current-revision CONFIRMED sessions retain a direct handoff to the selected session's start action and keeps the appointment composer collapsed.
 * VERSION: v1.7.0-CONFIRMED-SESSION-EXECUTION-HANDOFF-CONTRACT
 * CHANGELOG: v1.4.0-INTERVIEW-OPERATIONS-RESOLUTION-CERT asserts exact tenant-scope and candidate-ID resolution through the focused operations workspace, not only the navigation callback.
 * CHANGELOG: v1.3.0-INTERVIEW-OPERATIONS-HANDOFF-CERT verifies the exact candidate and tenant handoff from reviewer workspace to focused operations and protects the revision-mismatch recovery affordance.
 * AUTHORITY: WILSY OS source-owned interview workflows
 * EPITOME: Guard a short authorized path from candidate work to the exact
 * requisition interview plan and distinct-principal approval message.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/PeopleInterviewHandoffContract.test.js
 * COLLABORATION / OWNERSHIP: HrDashboard and HrInterviewPlanWorkbench.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.2.0-SCHEDULING-ADMISSION-HANDOFF-CERT follows the current standards deep-link shape and row-scoped approval readback while preserving no manual role reentry,
 * amber blocked reviewer handoff, and no fabricated approval.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Static source inspection; no candidate data.
 * TENANT BOUNDARY: Source verified requisitions and current scope only.
 * AUTHORITY BOUNDARY: No client-side decision or same-principal bypass.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const dashboard=readFileSync(resolve(process.cwd(),'src/components/hr/HrDashboard.jsx'),'utf8');
const standards=readFileSync(resolve(process.cwd(),'src/components/hr/HrInterviewPlanWorkbench.jsx'),'utf8');
const decision=readFileSync(resolve(process.cwd(),'src/components/hr/HrInterviewDecisionWorkspace.jsx'),'utf8');
const operations=readFileSync(resolve(process.cwd(),'src/components/hr/HrInterviewOperationsWorkspace.jsx'),'utf8');

describe('interview work context and owner handoff',()=>{
  it('carries the current candidate requisition to the standards workbench',()=>{
    expect(dashboard).toContain('focusedRequisitionId={hiringSchedulerCandidate?.scopeKey===tenantScopeKey');
    expect(dashboard).toContain('candidate.requisition_id');
    expect(dashboard).toContain("navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(candidate.requisition_id)+'&standards=1')");
    expect(standards).toContain('const requested=focusedRequisitionId||urlRole');
    expect(standards).toContain('approvedRoles.some(option=>option.id===requested)');
    expect(dashboard).toContain('data-testid="interview-actionable-queue"');
    expect(dashboard).not.toContain('{!interviewEditorActive && (!hiringSchedulerCandidate');
  });
  it('hands the exact tenant-scoped INTERVIEW candidate from review into the focused operations workspace',()=>{
    expect(decision).toContain('Continue interview operations');
    expect(decision).toContain("['SCHEDULED','CONFIRMED'].includes(sessionStatus) && revisionEvidenceAvailable");
    expect(decision).toContain("sessionStatus === 'CONFIRMED'");
    expect(operations).toContain("next === 'IN_PROGRESS' ? 'Start interview'");
    expect(decision).toContain('onContinueOperations(selected.interview_id)');
    expect(decision).toContain('selected.candidate_revision !== candidate.revision');
    expect(decision).toContain('A new interview is needed for this applicant');
    expect(decision).toContain('The earlier interview belongs to an older version of the applicant record.');
    expect(decision).toContain("['SCHEDULED','CONFIRMED'].includes(sessionStatus) && revisionEvidenceAvailable");
    expect(dashboard).toContain("onContinueOperations={item.stage==='INTERVIEW' ? interviewId => {");
    expect(dashboard).toContain('setHiringSchedulerCandidate({scopeKey:tenantScopeKey,candidateId:item.candidate_id,interviewId});');
    expect(dashboard).toContain('initialInterviewId={hiringSchedulerCandidate.interviewId}');
    expect(operations).toContain('initialInterviewOpenedRef.current = false');
    expect(operations).toContain('record.tenant_id === tenantId && record.candidate_id === candidateId');
    expect(operations).toContain('setActiveId(target.interview_id);');
    expect(operations).toContain('setExpanded(false);');
    expect(operations).toContain('appointment composer collapsed');
    expect(dashboard).toContain('hiringSchedulerCandidate && hiringSchedulerCandidate.scopeKey===tenantScopeKey');
    expect(dashboard).toContain("row.candidate_id===hiringSchedulerCandidate.candidateId && row.stage==='INTERVIEW'");
    expect(dashboard).toContain('scopeKey={tenantScopeKey} candidate={candidate}');
    expect(dashboard).toContain('data-testid="focused-interview-scheduler"');
    expect(dashboard).toContain("navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(item.requisition_id));");
  });
  it('presents a pending decision as a blocked external handoff, not Manager work',()=>{
    expect(standards).toContain('Waiting for an independent HR Director decision');
    expect(standards).toContain('Manager submission complete. Scheduling is blocked');
    expect(standards).toContain("background:'#fff7ed'");
    expect(standards).toContain('canIndependentlyDecide=plan=>isChecker&&plan.created_by_principal_id!==principalId');
    expect(standards).toContain('Blocked · This Director principal submitted the plan');
    expect(standards).toContain('No decision permitted for this principal.');
  });
  it('does not advance candidate or approve assessment from navigation',()=>{
    expect(standards).toContain("row.status==='SUBMITTED'");
    expect(standards).toContain("actionName==='APPROVE'?'APPROVED':'REJECTED'");
    expect(dashboard).toContain('HrInterviewOperationsWorkspace');
    expect(dashboard).toContain('hrService.listHiringInterviewPanelOptions(candidate.candidate_id,tenantId,principalId');
    expect(dashboard).toContain("if(admission==='VERIFIED')return {label:'Schedule interview'");
    expect(dashboard).toContain('HR Manager: schedule the interview.');
    expect(dashboard).toContain('interviewCandidateKeys');
  });
});
/*
 * ARTIFACT: People Interview Handoff Contract
 * VERSION: v1.4.0-INTERVIEW-OPERATIONS-RESOLUTION-CERT
 * AUTHORITY BOUNDARY: Test only.
 * TENANT POSTURE: No fixture identity or capacity grants.
 * FAIL-CLOSED POSTURE: No inferred interview completion.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
